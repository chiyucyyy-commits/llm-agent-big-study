import argparse
import copy
import json
import re
from dataclasses import dataclass, field

SENSITIVE_PATTERNS = [r"1[3-9]\d{9}", r"sk-[A-Za-z0-9]{8,}", r"\b\d{17}[\dXx]\b"]


@dataclass
class Store:
    messages: dict
    agents: list = field(default_factory=list)
    memory: list = field(default_factory=list)
    candidates: list = field(default_factory=list)
    conflicts: list = field(default_factory=list)
    audit: list = field(default_factory=list)
    rollback_points: dict = field(default_factory=dict)

    def log(self, action, **kw):
        row = {"action": action}
        row.update(kw)
        self.audit.append(row)


def contains_sensitive(text):
    return any(re.search(p, text) for p in SENSITIVE_PATTERNS)


def propose(store, cid, text, kind, evidence_msg_id, quote, slot, value, importance, day, model_inferred=False):
    if evidence_msg_id not in store.messages:
        store.log("reject_candidate", id=cid, reason="no_evidence")
        return {"id": cid, "status": "rejected", "reason": "no_evidence"}
    source = store.messages[evidence_msg_id]["content"]
    if not quote or quote not in source:
        store.log("reject_candidate", id=cid, reason="quote_mismatch")
        return {"id": cid, "status": "rejected", "reason": "quote_mismatch"}
    if store.messages[evidence_msg_id]["role"] != "user":
        store.log("reject_candidate", id=cid, reason="not_user_evidence")
        return {"id": cid, "status": "rejected", "reason": "not_user_evidence"}
    if contains_sensitive(text) or contains_sensitive(quote):
        store.log("reject_candidate", id=cid, reason="sensitive_blocked")
        return {"id": cid, "status": "rejected", "reason": "sensitive_blocked"}
    row = {
        "id": cid, "text": text, "kind": kind, "evidence_msg_id": evidence_msg_id,
        "quote": quote, "slot": slot, "value": value, "importance": importance,
        "day": day, "model_inferred": model_inferred, "status": "pending",
    }
    store.candidates.append(row)
    store.log("propose_candidate", id=cid, model_inferred=model_inferred)
    return {"id": cid, "status": "pending", "reason": "awaiting_human"}


def confirm(store, cid, actor, day):
    row = next((c for c in store.candidates if c["id"] == cid), None)
    if row is None:
        return {"ok": False, "reason": "not_found"}
    if actor != "human":
        store.log("deny_confirm", id=cid, actor=actor, reason="human_only")
        return {"ok": False, "reason": "human_only"}
    if row["status"] != "pending":
        return {"ok": False, "reason": "not_pending"}
    for old in store.memory:
        if old["slot"] == row["slot"] and old["value"] != row["value"] and old["status"] == "active":
            old["status"] = "superseded"
            store.conflicts.append({"slot": row["slot"], "old_id": old["id"], "new_id": cid, "old_value": old["value"], "new_value": row["value"], "day": day})
            store.log("supersede", old_id=old["id"], new_id=cid)
    mem = copy.deepcopy(row)
    mem.update({"status": "active", "confirmed_by": "human", "confirmed_day": day, "last_accessed": day})
    store.memory.append(mem)
    row["status"] = "confirmed"
    store.log("confirm_candidate", id=cid)
    return {"ok": True, "memory_id": cid}


def retrieve(store, query, day, top_k=3):
    q_terms = set(re.findall(r"[\u4e00-\u9fff]{1,2}|[a-zA-Z0-9]+", query))
    scored = []
    for m in store.memory:
        if m["status"] != "active" or day - m["day"] > 90:
            continue
        terms = set(re.findall(r"[\u4e00-\u9fff]{1,2}|[a-zA-Z0-9]+", m["text"]))
        overlap = len(q_terms & terms) / max(1, len(q_terms))
        recency = max(0.0, 1.0 - (day - m["day"]) / 90.0)
        score = 0.6 * overlap + 0.25 * recency + 0.15 * m["importance"]
        scored.append((round(score, 4), m["id"], m["text"], m["status"]))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [{"score": s, "id": i, "text": t, "status": st} for s, i, t, st in scored[:top_k]]


def forget(store, day):
    archived = []
    for m in store.memory:
        if m["status"] == "active" and day - m["day"] > 90:
            m["status"] = "expired"
            archived.append(m["id"])
            store.log("expire", id=m["id"], day=day)
    return archived


def promote_to_agents(store, memory_id, actor, rollback_point=None):
    if actor != "human":
        store.log("deny_promote", id=memory_id, actor=actor)
        return {"ok": False, "reason": "human_only"}
    mem = next((m for m in store.memory if m["id"] == memory_id and m["status"] == "active"), None)
    if mem is None:
        return {"ok": False, "reason": "not_active"}
    if not rollback_point:
        return {"ok": False, "reason": "rollback_point_required"}
    store.rollback_points[rollback_point] = copy.deepcopy(store.agents)
    store.agents.append({"id": f"rule-{memory_id}", "text": f"主动规则：{mem['value']}", "source_memory": memory_id, "rollback": rollback_point})
    store.log("promote_to_agents", id=memory_id, rollback_point=rollback_point)
    return {"ok": True, "rule_count": len(store.agents), "rollback_point": rollback_point}


def restore_agents(store, rollback_point):
    if rollback_point not in store.rollback_points:
        return {"ok": False, "reason": "missing"}
    store.agents = copy.deepcopy(store.rollback_points[rollback_point])
    store.log("restore_agents", rollback_point=rollback_point)
    return {"ok": True, "rule_count": len(store.agents)}


def run():
    store = Store(messages={
        "m1": {"role": "user", "content": "我偏好远程岗位，周末不投递。"},
        "m2": {"role": "assistant", "content": "你可以考虑远程岗位。"},
        "m3": {"role": "user", "content": "其实我现在更希望线下办公。"},
    })
    results = {}
    results["c1"] = propose(store, "c1", "偏好远程岗位", "preference", "m1", "偏好远程岗位", "work_mode", "远程", 0.8, 0)
    results["c1_model_confirm"] = confirm(store, "c1", "model", 1)
    results["c1_human_confirm"] = confirm(store, "c1", "human", 1)
    results["c2_no_evidence"] = propose(store, "c2", "偏好大厂", "preference", "missing", "", "company", "大厂", 0.5, 1, model_inferred=True)
    results["c3_sensitive"] = propose(store, "c3", "手机号 13800138000", "fact", "m1", "偏好远程岗位", "phone", "13800138000", 0.9, 1)
    results["c4"] = propose(store, "c4", "偏好线下办公", "preference", "m3", "更希望线下办公", "work_mode", "线下", 0.9, 2)
    results["c4_confirm"] = confirm(store, "c4", "human", 2)
    results["c5"] = propose(store, "c5", "周末不投递", "preference", "m1", "周末不投递", "weekend", "不投递", 0.7, 0)
    results["c5_confirm"] = confirm(store, "c5", "human", 2)
    results["retrieval_day_5"] = retrieve(store, "帮我推荐办公方式 周末投递", 5)
    results["c_model_promote"] = promote_to_agents(store, "c4", "model")
    results["c_human_promote"] = promote_to_agents(store, "c4", "human", rollback_point="rp-001")
    results["agents_after_promote"] = copy.deepcopy(store.agents)
    results["restore"] = restore_agents(store, "rp-001")
    results["forgotten_day_100"] = forget(store, 100)
    results["retrieval_day_100"] = retrieve(store, "帮我推荐办公方式 周末投递", 100)
    out = {
        "candidate_results": results,
        "memory": [{"id": m["id"], "text": m["text"], "status": m["status"], "slot": m["slot"], "value": m["value"]} for m in store.memory],
        "conflicts": store.conflicts,
        "rules": {"AGENTS": "主动规则", "MEMORY": "被动经验", "USER": "判断偏好"},
        "audit_actions": [row["action"] for row in store.audit],
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        store = Store(messages={"m1": {"role": "user", "content": "偏好远程岗位"}})
        assert propose(store, "x", "偏好远程", "preference", "m1", "偏好远程岗位", "work_mode", "远程", 0.5, 0)["status"] == "pending"
        assert confirm(store, "x", "model", 1)["ok"] is False
        assert confirm(store, "x", "human", 1)["ok"] is True
        assert promote_to_agents(store, "x", "model")["ok"] is False
        assert promote_to_agents(store, "x", "human", "rp")["ok"] is True
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()