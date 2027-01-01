import json
import sys

d = json.load(open(sys.argv[1], encoding="utf-8"))
top = d.get("properties", {})


def describe(node, depth=0, limit=3):
    if depth > limit:
        return "..."
    if not isinstance(node, dict):
        return str(type(node))
    if "enum" in node:
        return "enum" + json.dumps(node["enum"], ensure_ascii=False)
    t = node.get("type")
    out = {"type": t}
    if "properties" in node:
        out["props"] = list(node["properties"])
        out["required"] = node.get("required")
    if "items" in node:
        out["items"] = describe(node["items"], depth + 1, limit)
    if "$ref" in node:
        out["$ref"] = node["$ref"]
    if "anyOf" in node:
        out["anyOf"] = [describe(x, depth + 1, limit) for x in node["anyOf"]][:4]
    return out


for name in sys.argv[2:]:
    print("=====", name)
    print(json.dumps(describe(top.get(name, {})), ensure_ascii=False, indent=1)[:3000])
