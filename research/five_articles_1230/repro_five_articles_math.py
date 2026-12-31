#!/usr/bin/env python3
"""五篇文章关键算式与阈值的最小离线复算（纯标准库）。

用法：
  python -X utf8 repro_five_articles_math.py            # 打印复算结果 JSON
  python -X utf8 repro_five_articles_math.py --selftest # 断言关键数值，通过打印 {"selftest": "ok"}
"""
import json
import sys


def cache_effective(hit_rate, read=0.1, write=1.25):
    """命中率 hit_rate 下，输入 token 的折后单价（占基准价比例）。"""
    return hit_rate * read + (1 - hit_rate) * write


def kv_bytes_per_token(layers, kv_heads, head_dim, dtype_bytes=2):
    return 2 * layers * kv_heads * head_dim * dtype_bytes


def ridge_point(flops_tflops, bw_tbs):
    """Roofline 脊点：FLOPs per byte。"""
    return flops_tflops / bw_tbs


def mla_kv_bytes(dim_latent=512, dim_rope=64, dtype_bytes=2):
    return (dim_latent + dim_rope) * dtype_bytes


def main():
    out = {}
    out["anthropic_cache_90pct"] = round(cache_effective(0.9), 4)
    out["anthropic_cache_0pct"] = round(cache_effective(0.0), 4)
    out["write_breakeven"] = {
        "write_premium": 0.25,
        "read_saving_per_reuse": 0.9,
        "reuse_needed": 1,
    }
    out["deepseek_hit_share"] = round(3420 / 6080, 4)
    out["output_cut_ceiling"] = {
        "output_share": 0.003,
        "cut_ratio": 0.441,
        "max_cost_effect": round(0.003 * 0.441, 5),
    }
    out["kv_llama7b_bytes_per_token"] = kv_bytes_per_token(32, 8, 128)
    out["kv_16x4096_gib"] = round(kv_bytes_per_token(32, 8, 128) * 4096 * 16 / (1024 ** 3), 2)
    out["mla_bytes_per_token"] = mla_kv_bytes()
    out["dsa_bytes_per_token"] = mla_kv_bytes() + 128 * 2
    out["ridge"] = {
        "H800_989TF_3.35TB": round(ridge_point(989, 3.35), 1),
        "H20_148TF_4.0TB": round(ridge_point(148, 4.0), 1),
        "L40S_362.05TF_864GB": round(ridge_point(362.05, 0.864), 1),
        "L40S_typo_366TF_864GB": round(ridge_point(366, 0.864), 1),
    }
    out["mflashkv_cost_cut"] = {
        "cny": round(1 - 8.38 / 1475.6, 5),
        "usd": round(1 - 1.25 / 220, 5),
    }
    out["traceparent"] = {"bytes": 16 + 8 + 1, "chars": 2 + 1 + 32 + 1 + 16 + 1 + 2}
    out["hybrid_kv_ratio_3to1"] = 1 / 4

    if "--selftest" in sys.argv:
        assert abs(out["anthropic_cache_90pct"] - 0.215) < 1e-9
        assert abs(out["anthropic_cache_0pct"] - 1.25) < 1e-9
        assert abs(out["deepseek_hit_share"] - 0.5625) < 1e-9
        assert abs(out["output_cut_ceiling"]["max_cost_effect"] - 0.00132) < 1e-9
        assert out["kv_llama7b_bytes_per_token"] == 131072
        assert out["kv_16x4096_gib"] == 8.0
        assert out["mla_bytes_per_token"] == 1152
        assert out["dsa_bytes_per_token"] == 1408
        assert out["ridge"]["H800_989TF_3.35TB"] == 295.2
        assert out["ridge"]["H20_148TF_4.0TB"] == 37.0
        assert out["ridge"]["L40S_362.05TF_864GB"] == 419.0
        assert abs(out["mflashkv_cost_cut"]["cny"] - 0.99432) < 1e-5
        assert out["traceparent"] == {"bytes": 25, "chars": 55}
        print(json.dumps({"selftest": "ok"}))
        return 0

    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
