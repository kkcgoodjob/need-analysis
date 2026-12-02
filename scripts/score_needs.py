#!/usr/bin/env python3
"""需求原子表批量打分与排序。

输入 CSV 必需列：need_id, subject, statement, I, U, R, W, C
评分为 1/3/5，拒收其他值。价值四项任一为 1 即判 no-go。

用法：
    python score_needs.py needs.csv --out scored.csv --md scored.md
"""

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["need_id", "subject", "statement", "I", "U", "R", "W", "C"]
VALUE_KEYS = ["I", "U", "R", "W"]
ALLOWED = {1, 3, 5}

VAGUE_WORDS = ["更好", "提升体验", "优化体验", "体验不好", "更方便", "更高效", "简单易用"]


def die(msg):
    sys.stderr.write(f"[score_needs] {msg}\n")
    sys.exit(1)


def read_rows(path):
    p = Path(path)
    if not p.exists():
        die(f"找不到文件：{path}")
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            die("CSV 没有表头")
        missing = [c for c in REQUIRED if c not in reader.fieldnames]
        if missing:
            die(f"缺少必需列：{', '.join(missing)}")
        rows = [r for r in reader if any((v or "").strip() for v in r.values())]
    if not rows:
        die("没有有效数据行")
    return rows, reader.fieldnames


def to_score(raw, key, rid):
    try:
        val = int(float(str(raw).strip()))
    except (TypeError, ValueError):
        die(f"{rid} 的 {key} 不是数字：{raw!r}")
    if val not in ALLOWED:
        die(f"{rid} 的 {key} 必须是 1/3/5，实际是 {val}")
    return val


def score_row(row):
    rid = (row.get("need_id") or "?").strip()
    vals = {k: to_score(row.get(k), k, rid) for k in VALUE_KEYS + ["C"]}
    s = 6 * vals["I"] + 6 * vals["U"] + 4 * vals["R"] + 4 * vals["W"] - 3 * vals["C"]

    no_go = any(vals[k] == 1 for k in VALUE_KEYS)
    flags = []
    if vals["C"] == 5:
        flags.append("重投入")
    if not no_go and s >= 70 and vals["I"] <= 3:
        flags.append("易做但价值有限")

    if no_go:
        level = "no-go"
    elif s >= 70:
        level = "优先"
    elif s >= 50:
        level = "观察"
    else:
        level = "放弃"
    return s, level, no_go, flags


def lint(row):
    stmt = (row.get("statement") or "").strip()
    warns = []
    if len(stmt) < 10:
        warns.append("陈述过短，可能不可执行")
    for w in VAGUE_WORDS:
        if w in stmt:
            warns.append(f"含空泛表述：{w}")
    if not (row.get("evidence") or "").strip() and "evidence" in row:
        warns.append("无证据")
    return warns


def sort_key(item):
    s, no_go = item["S"], item["no_go"]
    return (1 if no_go else 0, -s)


def md_cell(v):
    return (v or "").replace("|", "／").replace("\n", " ").strip()


def main():
    ap = argparse.ArgumentParser(description="需求原子批量打分")
    ap.add_argument("csv", help="需求原子表 CSV")
    ap.add_argument("--out", help="输出打分后 CSV")
    ap.add_argument("--md", help="输出 markdown 表格")
    ap.add_argument("--no-lint", action="store_true", help="关闭陈述质量检查")
    args = ap.parse_args()

    rows, fieldnames = read_rows(args.csv)
    scored = []
    for r in rows:
        s, level, no_go, flags = score_row(r)
        r = dict(r)
        r["S"] = s
        r["level"] = level
        r["no_go"] = "Y" if no_go else "N"
        r["flags"] = "／".join(flags)
        r["lint"] = "" if args.no_lint else "／".join(lint(r))
        scored.append({"row": r, "S": s, "no_go": no_go})

    scored.sort(key=sort_key)
    ordered = [x["row"] for x in scored]

    counts = {}
    for r in ordered:
        counts[r["level"]] = counts.get(r["level"], 0) + 1

    lines = []
    lines.append("| 编号 | 主体 | 需求陈述 | 卡点 | 强度 | S | 判定 |")
    lines.append("|---|---|---|---|---|---|---|")
    for r in ordered:
        lines.append(
            "| {id} | {sub} | {stmt} | {blk} | {stg} | {s} | {lv} |".format(
                id=md_cell(r.get("need_id")),
                sub=md_cell(r.get("subject")),
                stmt=md_cell(r.get("statement")),
                blk=md_cell(r.get("blocker")),
                stg=md_cell(r.get("strength")),
                s=r["S"],
                lv=r["level"],
            )
        )
    table = "\n".join(lines)

    summary = (
        f"优先 {counts.get('优先', 0)} 条 / "
        f"观察 {counts.get('观察', 0)} 条 / "
        f"放弃 {counts.get('放弃', 0)} 条 / "
        f"no-go {counts.get('no-go', 0)} 条"
    )

    lint_hits = [r for r in ordered if r.get("lint")]
    print(summary)
    print()
    print(table)
    if lint_hits:
        print()
        print("陈述质量提示：")
        for r in lint_hits:
            print(f"- {r.get('need_id')}: {r['lint']}")

    if args.out:
        out_fieldnames = list(fieldnames)
        for extra in ("S", "level", "no_go", "flags", "lint"):
            if extra not in out_fieldnames:
                out_fieldnames.append(extra)
        with Path(args.out).open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=out_fieldnames, extrasaction="ignore")
            writer.writeheader()
            for r in ordered:
                writer.writerow(r)
        print(f"\n已写出 {args.out}")

    if args.md:
        Path(args.md).write_text(f"{summary}\n\n{table}\n", encoding="utf-8")
        print(f"已写出 {args.md}")


if __name__ == "__main__":
    main()
