import argparse
import json
import math
from pathlib import Path


def extract_items(doc):
    if isinstance(doc, list):
        return doc
    if isinstance(doc, dict):
        if isinstance(doc.get("items"), list):
            return doc["items"]
        if isinstance(doc.get("batches"), list) and doc["batches"]:
            return doc["batches"][0].get("items") or []
        if isinstance(doc.get("cases"), list):
            return doc["cases"]
        for value in doc.values():
            if isinstance(value, list):
                return value
    return []


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", required=True)
    parser.add_argument("--out", default="prompt_lab/shards")
    parser.add_argument("--prefix", default="batch")
    parser.add_argument("--shard-size", type=int, default=12)
    parser.add_argument("--id-field", default="id")
    args = parser.parse_args()
    source = Path(args.source)
    doc = json.loads(source.read_text(encoding="utf-8"))
    items = extract_items(doc)
    if not items:
        raise SystemExit("没有可切片的条目")
    if args.shard_size < 1:
        raise SystemExit("shard-size 必须 >= 1")
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    total = len(items)
    shard_count = math.ceil(total / args.shard_size)
    shards = []
    for index in range(shard_count):
        chunk = items[index * args.shard_size:(index + 1) * args.shard_size]
        ids = [str(item.get(args.id_field, f"item-{index * args.shard_size + pos}")) if isinstance(item, dict) else str(item) for pos, item in enumerate(chunk)]
        name = f"{args.prefix}_shard_{index + 1:02d}.json"
        payload = {
            "schema": "batch_shard/v1",
            "source": source.as_posix(),
            "shard_index": index + 1,
            "shard_count": shard_count,
            "shard_size": args.shard_size,
            "item_count": len(chunk),
            "item_ids": ids,
            "items": chunk,
        }
        (out_dir / name).write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        shards.append({"file": (out_dir / name).as_posix(), "index": index + 1, "count": len(chunk), "item_ids": ids})
    manifest = {
        "schema": "batch_shard_manifest/v1",
        "source": source.as_posix(),
        "total_items": total,
        "shard_size": args.shard_size,
        "shard_count": shard_count,
        "max_concurrency": shard_count,
        "waves": 1 if shard_count <= 4 else math.ceil(shard_count / 4),
        "shards": shards,
    }
    (out_dir / f"{args.prefix}_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": True, "source": source.as_posix(), "total_items": total, "shard_count": shard_count, "out": out_dir.as_posix()}, ensure_ascii=False))


if __name__ == "__main__":
    main()