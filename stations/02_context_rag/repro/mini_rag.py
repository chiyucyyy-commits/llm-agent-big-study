import argparse
import hashlib
import json
import math
import re
from collections import Counter

TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_\-]*|[\u4e00-\u9fff]{1,2}")
CONCEPTS = ["kubernetes", "container", "degree", "java", "python", "internship", "experience", "certificate", "remote", "salary"]
SYNONYMS = {
    "k8s": "kubernetes", "k8s集群": "kubernetes", "kubernetes": "kubernetes",
    "容器": "container", "docker": "container",
    "学历": "degree", "本科": "degree", "硕士": "degree",
    "java": "java", "java-17": "java", "java17": "java",
    "python": "python", "py": "python",
    "实习": "internship", "实习期": "internship",
    "经验": "experience", "年限": "experience",
    "证书": "certificate", "认证": "certificate",
    "远程": "remote", "居家": "remote",
    "薪资": "salary", "工资": "salary",
}


def tokenize(text):
    low = text.lower()
    raw = TOKEN_RE.findall(low)
    bigrams = []
    for chunk in re.findall(r"[\u4e00-\u9fff]+", low):
        bigrams.extend(chunk[i:i + 2] for i in range(max(0, len(chunk) - 1)))
    return raw + bigrams


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1 = k1
        self.b = b
        self.tokens = [tokenize(d["text"]) for d in docs]
        self.tf = [Counter(t) for t in self.tokens]
        self.lengths = [len(t) for t in self.tokens]
        self.avgdl = sum(self.lengths) / max(1, len(self.lengths))
        self.df = Counter(tok for tf in self.tf for tok in tf)
        self.n = len(docs)

    def idf(self, term):
        df = self.df.get(term, 0)
        return math.log(1 + (self.n - df + 0.5) / (df + 0.5))

    def search(self, query, top_k=3):
        q = tokenize(query)
        scores = []
        for i, tf in enumerate(self.tf):
            score = 0.0
            for term in q:
                f = tf.get(term, 0)
                if not f:
                    continue
                denom = f + self.k1 * (1 - self.b + self.b * self.lengths[i] / self.avgdl)
                score += self.idf(term) * f * (self.k1 + 1) / denom
            scores.append((i, score))
        scores.sort(key=lambda x: (-x[1], x[0]))
        return scores[:top_k]


def concept_vector(text):
    low = text.lower()
    vec = [0.0] * len(CONCEPTS)
    for token in TOKEN_RE.findall(low):
        concept = SYNONYMS.get(token)
        if concept:
            vec[CONCEPTS.index(concept)] += 1.0
    for phrase, concept in SYNONYMS.items():
        if phrase in low and len(phrase) >= 2:
            vec[CONCEPTS.index(concept)] += 1.0
    norm = math.sqrt(sum(v * v for v in vec))
    return [v / norm for v in vec] if norm else vec


def cosine(a, b):
    return round(sum(x * y for x, y in zip(a, b)), 4)


def dense_search(docs, query, top_k=3):
    qv = concept_vector(query)
    scored = [(i, cosine(qv, concept_vector(d["text"]))) for i, d in enumerate(docs)]
    scored.sort(key=lambda x: (-x[1], x[0]))
    return scored[:top_k]


def rrf_fuse(rank_lists, k=60):
    scores = {}
    for ranking in rank_lists:
        for rank, (idx, _) in enumerate(ranking, start=1):
            scores[idx] = scores.get(idx, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda x: (-x[1], x[0]))


def chunk_text(text, size=28, overlap=6):
    step = max(1, size - overlap)
    return [text[i:i + size] for i in range(0, len(text), step) if text[i:i + size]]


DOCS = [
    {"id": "job_101", "source": "job", "level": 2, "as_of": "2026-11-20", "fact": "intern_degree", "text": "岗位要求：本科及以上学历，熟悉 Kubernetes 容器平台，有运维经验优先。"},
    {"id": "job_102", "source": "job", "level": 2, "as_of": "2026-10-02", "fact": "java_version", "text": "后端开发岗位要求 Java-17 与 Spring Boot，了解 Python 加分。"},
    {"id": "job_103", "source": "job", "level": 2, "as_of": "2026-11-11", "fact": "remote", "text": "数据岗位每周可远程两天，需具备 Python 数据处理经验。"},
    {"id": "guide_k8s", "source": "kb", "level": 1, "as_of": "2026-09-01", "fact": "k8s_note", "text": "知识库：K8s 是 Kubernetes 的缩写，常见于容器集群运维招聘要求。"},
    {"id": "policy_2025", "source": "policy", "level": 1, "as_of": "2025-06-01", "fact": "intern_degree", "text": "政策旧版：实习期申请者需硕士学历，且必须线下到岗。"},
    {"id": "policy_2026", "source": "policy", "level": 1, "as_of": "2026-09-01", "fact": "intern_degree", "text": "政策新版：实习期申请者本科及以上即可，远程需导师批准。"},
    {"id": "blog_remote", "source": "guide", "level": 3, "as_of": "2024-03-10", "fact": "remote", "text": "经验帖：远程岗位通常更容易接受有证书的候选人。"},
]


def search_report(docs, query):
    bm25 = BM25(docs)
    sparse = bm25.search(query, top_k=3)
    dense = dense_search(docs, query, top_k=3)
    fused = rrf_fuse([sparse, dense])[:3]
    return {
        "query": query,
        "bm25": [{"id": docs[i]["id"], "score": round(s, 4)} for i, s in sparse],
        "dense": [{"id": docs[i]["id"], "score": s} for i, s in dense],
        "hybrid_rrf": [{"id": docs[i]["id"], "score": round(s, 5)} for i, s in fused],
    }


def conflict_report(docs, fact_key):
    group = [d for d in docs if d["fact"] == fact_key]
    statements = sorted({d["text"].split("：", 1)[-1] for d in group})
    ranked = sorted(group, key=lambda d: (d["level"], -int(d["as_of"].replace("-", ""))))
    return {
        "fact_key": fact_key,
        "conflict": len(statements) > 1,
        "sources": [{"id": d["id"], "level": d["level"], "as_of": d["as_of"]} for d in group],
        "preferred_by_rule": ranked[0]["id"] if ranked else None,
        "rule": "source_level 小者优先；同级取 as_of 新者；分歧保留展示",
        "statements": statements,
    }


def incremental_report(docs, changed_id="policy_2025", new_text="政策旧档：已废止，仅供历史对照。"):
    previous = {d["id"]: (hashlib.sha1(d["text"].encode("utf-8")).hexdigest()[:8], 4) for d in docs}
    updated = []
    for d in docs:
        text = new_text if d["id"] == changed_id else d["text"]
        updated.append((d["id"], hashlib.sha1(text.encode("utf-8")).hexdigest()[:8], 5))
    reembed = [doc_id for doc_id, h, dim in updated if previous[doc_id][0] != h or previous[doc_id][1] != dim]
    return {"changed_id": changed_id, "embed_dim_before": 4, "embed_dim_after": 5, "reembed_count": len(reembed), "reembed_ids": reembed, "total_docs": len(docs)}


def run():
    q1 = "Kubernetes 容器 学历 实习 政策"
    q2 = "Java-17 后端"
    out = {
        "synthetic_note": "BM25 为真实公式；dense 为概念词典合成向量，仅用于复现混合检索与冲突流程，不代表真实 embedding 效果。",
        "queries": [search_report(DOCS, q1), search_report(DOCS, q2)],
        "conflict": conflict_report(DOCS, "intern_degree"),
        "chunk_demo": {"chunks": len(chunk_text(DOCS[0]["text"] * 3, size=28, overlap=6)), "size": 28, "overlap": 6},
        "incremental": incremental_report(DOCS),
        "ranking_check": {
            "q1_bm25_top": search_report(DOCS, q1)["bm25"][0]["id"],
            "q1_dense_top": search_report(DOCS, q1)["dense"][0]["id"],
            "q2_bm25_top": search_report(DOCS, q2)["bm25"][0]["id"],
            "q2_dense_top": search_report(DOCS, q2)["dense"][0]["id"],
        },
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        r1 = search_report(DOCS, "K8s 容器 运维")
        assert r1["dense"][0]["id"] == "guide_k8s" or r1["dense"][0]["id"] == "job_101"
        r2 = search_report(DOCS, "Java-17 后端")
        assert r2["bm25"][0]["id"] == "job_102"
        assert conflict_report(DOCS, "intern_degree")["conflict"] is True
        assert incremental_report(DOCS)["reembed_count"] == len(DOCS)
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()