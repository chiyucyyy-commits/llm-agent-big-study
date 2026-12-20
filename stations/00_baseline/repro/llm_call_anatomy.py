import argparse
import json
import math
import random
import re
from dataclasses import asdict, dataclass


@dataclass(frozen=True)
class ModelProfile:
    name: str
    context_window: int
    max_output: int
    input_per_mtok: float
    output_per_mtok: float
    cached_input_per_mtok: float


PROFILE = ModelProfile(
    name="demo-model-2026-12",
    context_window=32000,
    max_output=4096,
    input_per_mtok=2.0,
    output_per_mtok=8.0,
    cached_input_per_mtok=0.5,
)


def estimate_tokens(text):
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    ascii_words = len(re.findall(r"[A-Za-z0-9_]+", text))
    punctuation = len(re.findall(r"[^\w\s\u4e00-\u9fff]", text))
    return cjk + ascii_words + math.ceil(punctuation / 2)


def message_tokens(messages):
    return sum(4 + estimate_tokens(m.get("content", "")) for m in messages)


def plan_call(messages, max_output, profile=PROFILE, cached_tokens=0):
    prompt_tokens = message_tokens(messages)
    available = profile.context_window - prompt_tokens
    effective_output = min(max_output, profile.max_output, max(0, available))
    cached = min(cached_tokens, prompt_tokens)
    fresh = prompt_tokens - cached
    input_cost = (fresh * profile.input_per_mtok + cached * profile.cached_input_per_mtok) / 1_000_000
    output_cost = effective_output * profile.output_per_mtok / 1_000_000
    return {
        "prompt_tokens": prompt_tokens,
        "cached_tokens": cached,
        "available_for_output": available,
        "effective_max_output": effective_output,
        "fits_window": available >= max_output,
        "cost_input_usd": round(input_cost, 8),
        "cost_output_upper_usd": round(output_cost, 8),
        "cost_upper_usd": round(input_cost + output_cost, 8),
    }


def softmax(scores, temperature):
    if temperature <= 0:
        best = max(scores)
        return [1.0 if s == best else 0.0 for s in scores]
    scaled = [s / temperature for s in scores]
    top = max(scaled)
    exps = [math.exp(x - top) for x in scaled]
    total = sum(exps)
    return [x / total for x in exps]


def sample_token(labels, scores, temperature, seed):
    probs = softmax(scores, temperature)
    rng = random.Random(seed)
    point = rng.random()
    acc = 0.0
    for label, prob in zip(labels, probs):
        acc += prob
        if point <= acc:
            return label, [round(p, 4) for p in probs]
    return labels[-1], [round(p, 4) for p in probs]


def simulate_stream(answer, chunk_size=3):
    chunks = [answer[i:i + chunk_size] for i in range(0, len(answer), chunk_size)]
    return {
        "chunks": len(chunks),
        "first_chunk": chunks[0] if chunks else "",
        "order_preserved": "".join(chunks) == answer,
        "billing_effect": "same_total_tokens",
    }


def run():
    system = "你是岗位分析助手。只根据给定材料回答；没有证据时输出“材料不足”。"
    user = "请概括这份岗位的三个硬性要求，并标明证据字段。"
    messages = [
        {"role": "system", "content": system},
        {"role": "user", "content": user},
    ]
    plan = plan_call(messages, max_output=500, cached_tokens=32)
    long_messages = messages + [{"role": "user", "content": "背景材料：" + "岗位职责与要求 " * 9000}]
    over = plan_call(long_messages, max_output=500)
    labels = ["材料不足", "必须硕士", "三年经验"]
    scores = [0.6, 2.1, 1.8]
    greedy = sample_token(labels, scores, temperature=0.0, seed=7)
    warm_seed_1 = sample_token(labels, scores, temperature=1.2, seed=1)
    warm_seed_2 = sample_token(labels, scores, temperature=1.2, seed=2)
    result = {
        "profile": asdict(PROFILE),
        "normal_call": plan,
        "over_window_call": {
            "prompt_tokens": over["prompt_tokens"],
            "fits_window": over["fits_window"],
            "available_for_output": over["available_for_output"],
            "effective_max_output": over["effective_max_output"],
        },
        "sampling_demo": {
            "temperature_0": {"token": greedy[0], "probs": greedy[1]},
            "temperature_1.2_seed_1": {"token": warm_seed_1[0], "probs": warm_seed_1[1]},
            "temperature_1.2_seed_2": {"token": warm_seed_2[0], "probs": warm_seed_2[1]},
        },
        "stream_demo": simulate_stream("材料不足：未找到学历要求字段。"),
        "takeaway": "采样参数只影响一部分随机性；窗口、输入快照与模型版本同样决定结果。",
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        plan = plan_call([{"role": "user", "content": "测试"}], max_output=100)
        assert plan["fits_window"] is True
        assert sample_token(["a", "b"], [1.0, 2.0], 0.0, 1)[0] == "b"
        assert simulate_stream("abcdef")["order_preserved"] is True
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()