#!/usr/bin/env python3
"""汽车参数对比工具

读取 2 个或更多车型的参数 JSON 文件，生成一份 Markdown 对比表：
- 数值项自动计算差值
- 按每项的 better 方向（higher / lower / none）判定优胜方并加 ★ 标记
- 自动生成「差异要点」小结，列出差距最大的几项

用法:
    python3 car_compare.py data/a.json data/b.json [--output out.md]

JSON 格式:
    {
      "name": "车型名",
      "source": "数据来源说明",
      "specs": [
        {"key": "range", "label": "CLTC 续航", "value": 700, "unit": "km", "better": "higher"}
      ]
    }
    better 取值: higher = 数值越大越好, lower = 数值越小越好,
                 none = 只列数值、不判优胜（如长宽高）
"""

import argparse
import json
import sys
from pathlib import Path


def fmt_num(x):
    """格式化数字：整数不带小数点，其余最多保留 2 位小数并去掉末尾 0。"""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return str(x)
    if float(x).is_integer():
        return str(int(x))
    return f"{x:.2f}".rstrip("0").rstrip(".")


def load_car(path):
    """读取并校验一个车型 JSON 文件，返回标准化的 dict。"""
    p = Path(path)
    if not p.exists():
        raise ValueError(f"文件不存在：{path}")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise ValueError(f"{path} 不是合法的 JSON 文件：{e}") from e
    if not isinstance(data, dict) or "name" not in data or "specs" not in data:
        raise ValueError(f"{path} 格式不对：需要包含 name 和 specs 两个字段")
    specs = {}
    order = []
    for item in data["specs"]:
        for field in ("key", "label", "value"):
            if field not in item:
                raise ValueError(f"{path} 中有参数缺少 {field} 字段：{item}")
        key = item["key"]
        specs[key] = {
            "key": key,
            "label": item["label"],
            "value": item["value"],
            "unit": item.get("unit", ""),
            "better": item.get("better", "none"),
        }
        order.append(key)
    return {
        "name": data["name"],
        "source": data.get("source", ""),
        "specs": specs,
        "order": order,
    }


def determine_winner(values, better):
    """根据 better 方向判定优胜方下标；不判优胜或平局时返回 None。

    values: 各车型的数值列表（元素可为 None，表示缺数据）。
    """
    if better not in ("higher", "lower"):
        return None
    pairs = [(i, v) for i, v in enumerate(values)
             if isinstance(v, (int, float)) and not isinstance(v, bool)]
    if len(pairs) < 2:
        return None
    if better == "higher":
        best = max(v for _, v in pairs)
    else:
        best = min(v for _, v in pairs)
    winners = [i for i, v in pairs if v == best]
    if len(winners) != 1:
        return None  # 平局，不判优胜
    return winners[0]


def collect_keys(cars):
    """按各文件出现顺序合并全部参数 key。"""
    keys, seen = [], set()
    for car in cars:
        for key in car["order"]:
            if key not in seen:
                seen.add(key)
                keys.append(key)
    return keys


def top_differences(cars, keys, limit=5):
    """挑出差距最大的若干项，返回小结条目列表。

    差距按相对差（差值 / 较小值）排序，避免大数值项天然占优。
    """
    diff_words = {"price": "便宜", "accel": "快"}
    entries = []
    for key in keys:
        ref = next((c["specs"][key] for c in cars if key in c["specs"]), None)
        if ref is None or ref["better"] not in ("higher", "lower"):
            continue
        values = [c["specs"].get(key, {}).get("value") for c in cars]
        winner = determine_winner(values, ref["better"])
        if winner is None:
            continue
        nums = [v for v in values
                if isinstance(v, (int, float)) and not isinstance(v, bool)]
        diff = max(nums) - min(nums)
        base = min(abs(v) for v in nums) or 1
        if key in diff_words:
            word = diff_words[key]
        else:
            word = "多" if ref["better"] == "higher" else "少"
        unit = ref["unit"]
        text = (f"{cars[winner]['name']}：{ref['label']}{word} "
                f"{fmt_num(diff)}{(' ' + unit) if unit else ''}")
        entries.append((diff / base, text))
    entries.sort(key=lambda e: e[0], reverse=True)
    return [text for _, text in entries[:limit]]


def render_markdown(cars):
    keys = collect_keys(cars)
    lines = []
    title = " vs ".join(c["name"] for c in cars)
    lines.append(f"# 车型参数对比：{title}")
    lines.append("")
    header = "| 参数 | " + " | ".join(c["name"] for c in cars) + " |"
    sep = "| --- | " + " | ".join("---" for _ in cars) + " |"
    lines.append(header)
    lines.append(sep)
    for key in keys:
        ref = next((c["specs"][key] for c in cars if key in c["specs"]), None)
        values = [c["specs"].get(key, {}).get("value") for c in cars]
        winner = determine_winner(values, ref["better"])
        cells = []
        for i, car in enumerate(cars):
            spec = car["specs"].get(key)
            if spec is None:
                cells.append("—")
                continue
            cell = fmt_num(spec["value"])
            if spec["unit"]:
                cell += f" {spec['unit']}"
            if winner is not None and i == winner:
                cell += " ★"
            cells.append(cell)
        lines.append(f"| {ref['label']} | " + " | ".join(cells) + " |")
    lines.append("")
    lines.append("## 差异要点")
    lines.append("")
    diffs = top_differences(cars, keys, limit=6)
    if diffs:
        lines.extend(f"- {d}" for d in diffs)
    else:
        lines.append("- 无可判定的差异项")
    lines.append("")
    lines.append("## 数据来源")
    lines.append("")
    for car in cars:
        if car["source"]:
            lines.append(f"- {car['name']}：{car['source']}")
    lines.append("")
    lines.append("> 参数为公开资料整理，购车请以官方最新配置表为准。")
    lines.append("")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="汽车参数对比工具：输入 2 个以上车型参数 JSON，输出 Markdown 对比表")
    parser.add_argument("files", nargs="+", metavar="JSON",
                        help="车型参数 JSON 文件（至少 2 个）")
    parser.add_argument("--output", "-o", metavar="FILE",
                        help="把结果写入该文件；不指定则打印到终端")
    args = parser.parse_args(argv)

    if len(args.files) < 2:
        parser.error("至少需要 2 个车型 JSON 文件才能对比")

    try:
        cars = [load_car(f) for f in args.files]
    except ValueError as e:
        print(f"出错了：{e}", file=sys.stderr)
        return 1

    result = render_markdown(cars)
    if args.output:
        out = Path(args.output)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(result, encoding="utf-8")
        print(f"已写入 {args.output}")
    else:
        print(result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
