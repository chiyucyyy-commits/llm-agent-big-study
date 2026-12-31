import copy
import hashlib
import json
import re

LAYERS = ("runtime", "sandbox", "spec", "governance")
REF_PREFIXES = ("cred://", "env:")
PLAINTEXT_KEYS = {"api_key", "apiKey", "password", "secret", "access_token"}
SECRET_RE = re.compile(r"sk-[A-Za-z0-9]{20,}")


def canonical_hash(cfg):
    blob = json.dumps(cfg, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def base_config():
    return {
        "runtime": {"harness": "dsh"},
        "sandbox": {"cpu": 2, "memory": "4Gi", "network": "restricted", "timeout_s": 300, "enforcer": "session-sandbox"},
        "spec": {
            "model": "deepseek-v4",
            "system_prompt": "./prompts/reviewer.md",
            "tools": ["read", "grep", "bash"],
            "skills": ["code-review"],
            "mcp": ["context7"],
            "credentialRef": "cred://llm/reviewer",
        },
        "governance": {
            "budget_tokens": 120000,
            "max_budget_tokens": 200000,
            "hooks": ["audit-log"],
            "allow_override": ["spec.model", "governance.budget_tokens"],
        },
    }


def validate_config(cfg):
    issues = []
    for layer in LAYERS:
        if not isinstance(cfg.get(layer), dict):
            issues.append(f"missing_layer:{layer}")
    if issues:
        return issues
    sandbox = cfg["sandbox"]
    spec = cfg["spec"]
    gov = cfg["governance"]
    if sandbox.get("network") not in ("restricted", "isolated", "open"):
        issues.append("invalid_network_policy")
    if sandbox.get("network") != "isolated" and not sandbox.get("enforcer"):
        issues.append("network_policy_without_external_sandbox")
    ref = spec.get("credentialRef", "")
    if not isinstance(ref, str) or not ref.startswith(REF_PREFIXES):
        issues.append("credential_must_be_reference")
    blob = json.dumps(cfg, ensure_ascii=False)
    if SECRET_RE.search(blob) or any(k in blob_obj_keys(cfg) for k in PLAINTEXT_KEYS):
        issues.append("plaintext_credential_in_config")
    tools = spec.get("tools")
    if not isinstance(tools, list) or not all(isinstance(t, str) for t in tools):
        issues.append("tools_whitelist_invalid")
    if not isinstance(gov.get("allow_override"), list) or gov.get("budget_tokens", 0) <= 0:
        issues.append("governance_invalid")
    return issues


def blob_obj_keys(obj):
    keys = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            keys.append(k)
            keys.extend(blob_obj_keys(v))
    elif isinstance(obj, list):
        for v in obj:
            keys.extend(blob_obj_keys(v))
    return keys


def set_dotted(cfg, dotted, value):
    parts = dotted.split(".")
    cur = cfg
    for p in parts[:-1]:
        cur = cur[p]
    cur[parts[-1]] = value


def apply_overrides(cfg, overrides):
    out = copy.deepcopy(cfg)
    allowed = set(out["governance"]["allow_override"])
    cap = out["governance"]["max_budget_tokens"]
    rejected = {}
    for key, value in overrides.items():
        if key not in allowed:
            rejected[key] = "not_in_override_allowlist"
        elif key == "governance.budget_tokens" and (not isinstance(value, int) or value <= 0 or value > cap):
            rejected[key] = "budget_exceeds_cap"
        else:
            set_dotted(out, key, value)
    return out, rejected


class ConfigStore:
    def __init__(self, initial):
        issues = validate_config(initial)
        if issues:
            raise ValueError(issues)
        self.active = copy.deepcopy(initial)
        self.version = 1
        self.audit = [{"version": 1, "decision": "initial_load", "hash": canonical_hash(self.active)}]

    @property
    def active_hash(self):
        return canonical_hash(self.active)

    def propose(self, candidate, overrides=None):
        previous_hash = self.active_hash
        assembled = copy.deepcopy(candidate)
        rejected = {}
        if overrides:
            assembled, rejected = apply_overrides(assembled, overrides)
        issues = validate_config(assembled)
        if issues or rejected:
            self.audit.append({
                "version": self.version,
                "decision": "rejected_keep_previous",
                "candidate_hash": canonical_hash(assembled),
                "active_hash": previous_hash,
                "issues": issues,
                "rejected_overrides": rejected,
            })
            return {"applied": False, "active_hash": self.active_hash, "issues": issues, "rejected_overrides": rejected}
        self.active = assembled
        self.version += 1
        new_hash = self.active_hash
        self.audit.append({
            "version": self.version,
            "decision": "validated_and_assembled",
            "hash": new_hash,
            "previous_hash": previous_hash,
            "rejected_overrides": rejected,
        })
        return {"applied": True, "version": self.version, "active_hash": new_hash, "previous_hash": previous_hash}


def run():
    store = ConfigStore(base_config())
    good = store.propose(store.active, {"spec.model": "deepseek-v4-pro", "governance.budget_tokens": 150000})
    bad_override = store.propose(
        store.active,
        {"spec.tools": ["read", "bash", "network_admin"], "sandbox.network": "open", "governance.budget_tokens": 999999},
    )
    leaky = base_config()
    leaky["spec"]["api_key"] = "inline-plaintext-value"
    leaky["sandbox"].pop("enforcer")
    leaky_result = store.propose(leaky)
    return {
        "layers": list(LAYERS),
        "dsh_default_sandbox_note": "workspace-write 只限写范围；读与网络默认不受限，需外置 Sandbox 层兜底",
        "good_switch": good,
        "bad_overrides": bad_override,
        "bad_config_rollback": {
            **leaky_result,
            "rolled_back_to": store.active_hash,
            "previous_hash": good["active_hash"],
        },
        "audit_decisions": [e["decision"] for e in store.audit],
    }


def main():
    import sys
    if "--selftest" in sys.argv[1:]:
        store = ConfigStore(base_config())
        assert len(store.active) == 4
        good = store.propose(store.active, {"spec.model": "deepseek-v4-pro", "governance.budget_tokens": 150000})
        assert good["applied"] and store.version == 2
        before = store.active_hash
        bad = store.propose(store.active, {"spec.tools": ["network_admin"], "sandbox.network": "open", "governance.budget_tokens": 999999})
        assert not bad["applied"] and store.active_hash == before
        leaky = base_config()
        leaky["spec"]["api_key"] = "inline-plaintext-value"
        leaky["sandbox"].pop("enforcer")
        res = store.propose(leaky)
        assert not res["applied"] and store.active_hash == before and len(res["issues"]) == 2
        print("selftest ok")
        return
    print(json.dumps(run(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
