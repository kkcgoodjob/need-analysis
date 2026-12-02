#!/usr/bin/env python3
"""由打分后的需求原子表生成 markdown 报告骨架。

输入：score_needs.py 输出的 CSV（需含 S / level / no_go 列）
可选：--kill 伪需求清单 CSV（列：claim, reason, revival）

用法：
    python build_report.py scored.csv --title "校招季需求分析" --out report.md
"""

import argparse
import csv
import sys
from pathlib import Path


def die(msg):
    sys.stderr.write(f"[build_report] {msg}\n")
    sys.exit(1)


def load(path, required):
    p = Path(path)
    if not p.exists():
        die(f"找不到文件：{path}")
    with p.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in required if c not in (reader.fieldnames or [])]
        if missing:
            die(f"{path} 缺少列：{', '.join(missing)}")
        return [r for r in reader if any((v or "").strip() for v in r.values())]


def cell(v, limit=None):
    v = (v or "").replace("|", "／").replace("\n", " ").strip()
    if limit and len(v) > limit:
        v = v[: limit - 1] + "…"
    return v


def build(args):
    rows = load(args.csv, ["need_id", "subject", "statement", "S", "level", "no_go"])
    kills = load(args.kill, ["claim", "reason"]) if args.kill else []

    for r in rows:
        r["_s"] = float(r["S"])
    active = [
        r
        for r in rows
        if r["no_go"].strip().upper() != "Y" and (r.get("level") or "").strip() in ("优先", "观察")
    ]
    active.sort(key=lambda r: -r["_s"])
    dropped = [r for r in rows if r not in active]

    out = []
    out.append(f"# {args.title}")
    out.append("")
    if args.scope:
        out.append(f"**素材范围**：{args.scope}")
        out.append("")
    out.append("## 结论")
    out.append("")
    if args.verdict:
        out.append(args.verdict)
        out.append("")
    if not active:
        out.append("本次无需求通过门槛，全部进入判定清单。")
    for i, r in enumerate(active[:3], 1):
        out.append(f"{i}. **{cell(r['statement'], 60)}** —— {cell(r.get('blocker'))}卡点，S={r['_s']:g}")
    out.append("")

    out.append("## 需求清单")
    out.append("")
    out.append("| 编号 | 主体 | 需求陈述 | 卡点 | 强度 | S | 判定 |")
    out.append("|---|---|---|---|---|---|---|")
    for r in active:
        out.append(
            "| {} | {} | {} | {} | {} | {} | {} |".format(
                cell(r["need_id"]),
                cell(r["subject"], 24),
                cell(r["statement"], 60),
                cell(r.get("blocker"), 12),
                cell(r.get("strength")),
                f"{r['_s']:g}",
                cell(r["level"]),
            )
        )
    out.append("")

    warns = [r for r in active if (r.get("flags") or "").strip()]
    if warns:
        out.append("## 提示")
        out.append("")
        for r in warns:
            out.append(f"- {cell(r['need_id'])}：{cell(r.get('flags'))}")
        out.append("")

    out.append("## 判定清单")
    out.append("")
    out.append("| 编号 | 被排除的说法 | 排除理由 | 复活条件 |")
    out.append("|---|---|---|---|")
    for k in kills:
        out.append(
            "| {} | {} | {} | {} |".format(
                cell(k.get("id") or "-"),
                cell(k.get("claim")),
                cell(k.get("reason")),
                cell(k.get("revival") or "未给出"),
            )
        )
    for r in dropped:
        if r["no_go"].strip().upper() == "Y":
            why, revive = "价值四项中有一项触底（1 分），一票否决", "补齐触底的那一维并重新取证后再评"
        else:
            why, revive = "得分低于 50，投入产出不成立", "降低实现成本或提高可触达性后重算"
        out.append(
            "| {} | {} | {}（S={}） | {} |".format(
                cell(r["need_id"]),
                cell(r["statement"], 60),
                why,
                f"{r['_s']:g}",
                revive,
            )
        )
    if not kills and not dropped:
        out.append("| - | （未填写） | 判定清单不可省，需人工补齐 | - |")
    out.append("")

    assumptions = [
        r for r in active if (r.get("claim_type") or "").strip() in ("假设", "推断")
    ]
    if assumptions:
        out.append("## 确认区（L3–L5 推断与假设）")
        out.append("")
        out.append("| 编号 | 需求 | 证据等级 | 验证方式 | 成功标准 | 失败标准 |")
        out.append("|---|---|---|---|---|---|")
        for r in assumptions:
            out.append(
                "| {} | {} | {} | {} | {} | {} |".format(
                    cell(r["need_id"]),
                    cell(r["statement"], 60),
                    cell(r.get("evidence_level") or "待补"),
                    cell(r.get("verify_method") or "待补"),
                    cell(r.get("verify_rule") or "待补"),
                    cell(r.get("kill_rule") or "待补"),
                )
            )
        out.append("")

    return "\n".join(out).rstrip() + "\n"


def main():
    ap = argparse.ArgumentParser(description="生成需求分析报告骨架")
    ap.add_argument("csv")
    ap.add_argument("--kill", help="伪需求清单 CSV")
    ap.add_argument("--title", default="需求分析")
    ap.add_argument("--scope", help="素材范围一句话")
    ap.add_argument("--verdict", help="一句话总判断")
    ap.add_argument("--out", help="输出 md 路径；不给则打印")
    args = ap.parse_args()

    text = build(args)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print(f"已写出 {args.out}")
    else:
        print(text)


if __name__ == "__main__":
    main()
