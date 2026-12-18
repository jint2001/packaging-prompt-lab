#!/usr/bin/env python3
"""汇总经人工或视觉评审的包装图 CSV，输出 Markdown。"""
import argparse
import csv
import re
from collections import defaultdict
from statistics import mean

DIMS = ("品牌辨识", "主题落地", "结构材质", "缩图可读", "画面氛围")
WEIGHTS = (5, 5, 4, 4, 2)


def clean(text):
    return " ".join(text.split()).replace("|", "｜").replace("<", "＜").replace(">", "＞")


def read(path):
    groups = defaultdict(lambda: defaultdict(dict))
    labels = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        must = {"主题编号", "主题输入", "版本", "评审依据", *DIMS}
        missing = must.difference(reader.fieldnames or [])
        if missing:
            raise ValueError("缺少列 " + "、".join(sorted(missing)))
        for row in reader:
            line = f"第 {reader.line_num} 行"
            if None in row or any(not (row[k] or "").strip() for k in must):
                raise ValueError(line + " 存在空值或多出的列")
            row = {k: (v or "").strip() for k, v in row.items()}
            match = re.fullmatch(r"(?:(.+?)\s+)?[Vv]([1-9]\d*)", row["版本"])
            if not match:
                raise ValueError(line + " 版本请写 V1 或 APIMart V1 等")
            prefix, number = match.groups()
            group = row.get("组别") or prefix or "设计图"
            if prefix and prefix != group:
                raise ValueError(line + " 版本前缀与组别不一致")
            code, title, v = row["主题编号"], row["主题输入"], int(number)
            if labels.setdefault((group, code), title) != title:
                raise ValueError(line + " 同组编号对应的输入已变化，请换用新编号")
            versions = groups[group][code]
            if v in versions:
                raise ValueError(line + " 重复记录，请按独立试验分组")
            if not all(row[d] in ("1", "2", "3", "4", "5") for d in DIMS):
                raise ValueError(line + " 每项需为 1 到 5 的整数")
            values = [int(row[d]) for d in DIMS]
            score = sum(w*x for w, x in zip(WEIGHTS, values))
            if row.get("加权总分") and row["加权总分"] != str(score):
                raise ValueError(f"{line} 加权总分与量表不符，应为 {score}")
            versions[v] = (score, values, row.get("硬伤", ""), row["评审依据"])
    if not groups:
        raise ValueError("没有评分记录")
    return groups, labels, "硬伤" in reader.fieldnames


def report(groups, labels, screened):
    out = ["# 包装推广图评审汇总", "", "按已有五项评分核算。均分包含返工图，选图排除低于 80 分或标注硬伤的图。"]
    if not screened:
        out.append("原表未记录硬伤，以下推荐仍需复核原图。")
    for group, items in groups.items():
        versions = sorted({v for records in items.values() for v in records})
        common = [records for records in items.values() if len(records) == len(versions)]
        n = sum(map(len, items.values()))
        out.extend(["", f"## {clean(group)}（{n} 张）", ""])
        if common:
            stats = [f"V{v} 均分 {mean(r[v][0] for r in common):.1f}" for v in versions]
            out.append(f"各版共同覆盖 {len(common)} 个主题。" + "，".join(stats) + "。")
        else:
            out.append("没有贯穿所有版本的共同主题，略过跨版均分。")
        out.extend(["", "|主题输入|各版得分|按分数推荐|", "|---|---|---|"])
        bad, drops = [], []
        for code, records in items.items():
            name = clean(labels[group, code])
            best = max((s for s, _, flaw, _ in records.values() if not flaw and s >= 80), default=0)
            picks, scores = [], []
            prior = None
            for v in sorted(records):
                score, vals, flaw, note = records[v]
                scores.append(f"V{v} {score}")
                if score == best and not flaw:
                    picks.append(f"V{v}")
                if score < 80 or flaw:
                    cause = clean(flaw) if flaw else "低于 80 分"
                    bad.append(f"- **{name}** V{v}，{score} 分，{cause}。{clean(note)}")
                if prior is not None and score < records[prior][0]:
                    old, before = records[prior][:2]
                    changes = [f"{d} {(x-y)*w:+d}" for d,x,y,w in zip(DIMS, vals, before, WEIGHTS) if x != y]
                    drops.append(f"- **{name}** V{prior} → V{v}，{old} → {score} 分（{score-old}）。"
                                 + "、".join(changes) + "。"+clean(note))
                prior = v
            choice = "、".join(picks) + (" 候选" if best >= 90 else " 备选") if picks else "无合格版本"
            out.append(f"|{name}|{'，'.join(scores)}|{choice}|")
        for title, rows in (("低分或硬伤", bad), ("与上次记录相比降分的图片及加权分差", drops)):
            out.extend(["", f"### {title}（{len(rows)} 张）", "", *(rows or ["未发现。"])])
    return "\n".join(out)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv")
    args = parser.parse_args()
    try:
        print(report(*read(args.csv)))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
