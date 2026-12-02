"""CLI：import / add / list / search / fetch / stats。"""

from __future__ import annotations

import argparse
import json
import sys

from .schema import MemoryItem
from .store import Store


def cmd_add(store: Store, args) -> None:
    item = MemoryItem.create(
        kind=args.kind,
        content=args.content,
        summary=args.summary,
        source="cli",
        tags=args.tag or [],
    )
    store.add(item)
    print(item.id)


def cmd_import(store: Store, args) -> None:
    """导入 JSONL：每行 {kind, content, summary?, tags?, source?}。"""
    n = 0
    with open(args.file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            d = json.loads(line)
            store.add(MemoryItem.create(
                kind=d["kind"],
                content=d["content"],
                summary=d.get("summary"),
                source=d.get("source", "import"),
                tags=d.get("tags"),
            ))
            n += 1
    print(f"imported {n}")


def cmd_list(store: Store, args) -> None:
    for it in store.all_items():
        stale = " [stale]" if it.summary_stale else ""
        print(f"{it.id}  {it.kind.value:<11} {it.content[:60].splitlines()[0]}{stale}")


def cmd_search(store: Store, args) -> None:
    for hit in store.search(args.query, k=args.k):
        print(f"{hit['id']}  {hit['kind']:<11} {hit['score']:.3f}  {hit['snippet']}")


def cmd_fetch(store: Store, args) -> None:
    r = store.fetch(args.id)
    if r is None:
        print("not found", file=sys.stderr)
        sys.exit(1)
    print(r["content"])


def cmd_stats(store: Store, args) -> None:
    items = store.all_items()
    by_kind: dict[str, int] = {}
    for it in items:
        by_kind[it.kind.value] = by_kind.get(it.kind.value, 0) + 1
    print(f"total: {len(items)}")
    for k, v in sorted(by_kind.items()):
        print(f"  {k:<11} {v}")
    stale = sum(1 for it in items if it.summary_stale)
    if stale:
        print(f"stale summaries: {stale}")


def main(argv=None) -> None:
    p = argparse.ArgumentParser(prog="memory-packer")
    p.add_argument("--db", default="memory.db")
    sub = p.add_subparsers(dest="cmd", required=True)

    sp = sub.add_parser("add")
    sp.add_argument("kind")
    sp.add_argument("content")
    sp.add_argument("--summary")
    sp.add_argument("--tag", action="append")
    sp.set_defaults(fn=cmd_add)

    sp = sub.add_parser("import")
    sp.add_argument("file")
    sp.set_defaults(fn=cmd_import)

    sp = sub.add_parser("list")
    sp.set_defaults(fn=cmd_list)

    sp = sub.add_parser("search")
    sp.add_argument("query")
    sp.add_argument("-k", type=int, default=5)
    sp.set_defaults(fn=cmd_search)

    sp = sub.add_parser("fetch")
    sp.add_argument("id")
    sp.set_defaults(fn=cmd_fetch)

    sp = sub.add_parser("stats")
    sp.set_defaults(fn=cmd_stats)

    args = p.parse_args(argv)
    with Store(args.db) as store:
        args.fn(store, args)


if __name__ == "__main__":
    main()
