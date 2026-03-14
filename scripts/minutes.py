#!/usr/bin/env python3
"""
meeting-minutes — 会议纪要自动整理脚本
用法: python3 minutes.py --input <file> [options]
"""

import argparse
import re
import sys
import json
from datetime import date
from pathlib import Path


TEMPLATES = {
    "standard": "标准会议纪要",
    "executive": "高管简报",
    "agile": "敏捷站会纪要",
    "project": "项目会议纪要",
}

PRIORITY_KEYWORDS = {
    "高": ["紧急", "ASAP", "今天", "明天", "马上", "立刻", "尽快"],
    "中": ["本周", "这周", "周内", "近期", "尽快"],
    "低": [],
}


def detect_priority(text: str) -> str:
    for level, kws in PRIORITY_KEYWORDS.items():
        if any(kw in text for kw in kws):
            return level
    return "低"


def extract_action_items(text: str, attendees: list) -> list:
    """从文本中提取 Action Items"""
    actions = []
    patterns = [
        r"([\u4e00-\u9fff]{2,4})[负责|要|需要|将|来].{0,30}[，,。]?.*?(\d{1,2}[月/]\d{1,2}[日号]?|下周[一二三四五]|本周[一二三四五]|明天|后天)?",
        r"action[:\s]+(.+?)(?:\n|$)",
        r"待办[:\s：]+(.+?)(?:\n|$)",
    ]

    lines = text.split("\n")
    for line in lines:
        line = line.strip()
        if not line:
            continue
        for att in attendees:
            if att in line and ("负责" in line or "要" in line or "需要" in line or "完成" in line):
                deadline_match = re.search(r"(\d{1,2}[月/]\d{1,2}[日号]?|下周[一二三四五]|本周[一二三四五]|月底|周[一二三四五])", line)
                deadline = deadline_match.group(1) if deadline_match else "待确认"
                # 提取事项（去掉人名）
                item = line.replace(att, "").strip("，。, ").strip()
                actions.append({
                    "事项": item[:50],
                    "责任人": att,
                    "截止日期": deadline,
                    "优先级": detect_priority(line),
                })
                break

    return actions


def extract_attendees_from_text(text: str) -> list:
    """从文本中自动识别参与人"""
    # 匹配"参加的有X、X、X"或"参会人：X X X"格式
    patterns = [
        r"参[加会](?:的有|人员?[：:])\s*([\u4e00-\u9fff、，,\s]+?)(?:[。\n]|参加)",
        r"出席[：:]\s*([\u4e00-\u9fff、，,\s]+?)(?:[。\n])",
        r"(?:与会|参会)人[员]?[：:]\s*([\u4e00-\u9fff、，,\s]+?)(?:[。\n])",
    ]
    for p in patterns:
        m = re.search(p, text)
        if m:
            names = re.split(r"[、，,\s]+", m.group(1).strip())
            return [n.strip() for n in names if n.strip() and len(n) <= 4]
    return []


def format_action_table(actions: list) -> str:
    if not actions:
        return "  （暂无明确待办事项）\n"

    header = f"  {'#':<3} {'事项':<25} {'责任人':<8} {'截止日期':<10} {'优先级'}"
    sep = "  " + "─" * 60
    rows = [header, sep]
    for i, a in enumerate(actions, 1):
        rows.append(f"  {i:<3} {a['事项']:<25} {a['责任人']:<8} {a['截止日期']:<10} {a['优先级']}")
    rows.append(sep)
    return "\n".join(rows) + "\n"


def generate_minutes(text: str, attendees: list, template: str = "standard", meeting_name: str = "") -> str:
    today = date.today().strftime("%Y年%m月%d日")

    # 自动识别参与人
    auto_att = extract_attendees_from_text(text)
    all_att = list(dict.fromkeys(attendees + auto_att))  # 去重保序

    # 提取 Action Items
    actions = extract_action_items(text, all_att if all_att else ["待确认"])

    # 提取核心内容（简单段落分割）
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    discussion = "\n".join(f"  · {p}" for p in paragraphs[:15])

    output = []
    output.append("=" * 60)
    output.append(f"{'会议纪要':^56}")
    output.append("=" * 60)
    output.append("")
    output.append("【基本信息】")
    output.append(f"  会议名称：{meeting_name or '工作会议'}")
    output.append(f"  日期时间：{today}")
    output.append(f"  参与人员：{'、'.join(all_att) if all_att else '待补充'}")
    output.append(f"  记录人员：（请填写）")
    output.append("")
    output.append("【讨论内容】")
    output.append(discussion)
    output.append("")
    output.append("【Action Items（待办事项）】")
    output.append(format_action_table(actions))
    output.append("【下次会议】")
    output.append("  时间：待定")
    output.append("  待确认议题：")
    output.append("")
    output.append("─" * 60)
    output.append(f"本纪要由 meeting-minutes skill 自动生成 | {today}")

    return "\n".join(output)


def save_markdown(content: str, output_dir: str, name: str = None) -> str:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    fname = name or f"minutes_{date.today().isoformat()}.md"
    fpath = out / fname
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(content)
    return str(fpath)


def save_docx(content: str, output_dir: str, name: str = None) -> str:
    try:
        from docx import Document
        from docx.shared import Pt, RGBColor
        from docx.enum.text import WD_ALIGN_PARAGRAPH
    except ImportError:
        print("⚠️  生成 Word 文档需要：pip3 install python-docx", file=sys.stderr)
        return save_markdown(content, output_dir, (name or "minutes") + ".md")

    doc = Document()
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    fname = (name or f"minutes_{date.today().isoformat()}") + ".docx"
    fpath = out / fname

    for line in content.split("\n"):
        if line.startswith("=") or line.startswith("─"):
            continue
        elif "会议纪要" in line and "【" not in line:
            p = doc.add_heading(line.strip(), level=1)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        elif line.startswith("【") and line.endswith("】"):
            doc.add_heading(line.strip("【】"), level=2)
        else:
            doc.add_paragraph(line)

    doc.save(str(fpath))
    return str(fpath)


def main():
    parser = argparse.ArgumentParser(description="会议纪要自动整理工具")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--input", "-i", help="输入文件路径")
    group.add_argument("--stdin", action="store_true", help="从标准输入读取")
    group.add_argument("--chat", help="聊天记录文件")

    parser.add_argument("--attendees", default="", help="参会人列表，逗号分隔")
    parser.add_argument("--name", default="", help="会议名称")
    parser.add_argument("--format", choices=["markdown", "docx", "email", "json"], default="markdown")
    parser.add_argument("--output", default="/tmp", help="输出目录")
    parser.add_argument("--template", choices=list(TEMPLATES.keys()), default="standard")
    parser.add_argument("--list-templates", action="store_true")
    parser.add_argument("--actions-only", action="store_true")
    parser.add_argument("--filter-noise", action="store_true")

    args = parser.parse_args()

    if args.list_templates:
        print("可用模板：")
        for k, v in TEMPLATES.items():
            print(f"  {k:<12} {v}")
        return

    # 读取输入
    text = ""
    if args.stdin:
        text = sys.stdin.read()
    elif args.input:
        text = Path(args.input).read_text(encoding="utf-8")
    elif args.chat:
        text = Path(args.chat).read_text(encoding="utf-8")
        if args.filter_noise:
            # 过滤表情、短闲聊等
            lines = [l for l in text.split("\n") if len(l.strip()) > 5 and not re.match(r"^\[.+\]\s*$", l)]
            text = "\n".join(lines)
    else:
        parser.print_help()
        return

    attendees = [a.strip() for a in args.attendees.split(",") if a.strip()]

    if args.actions_only:
        all_att = attendees or extract_attendees_from_text(text)
        actions = extract_action_items(text, all_att)
        if args.format == "json":
            print(json.dumps(actions, ensure_ascii=False, indent=2))
        elif args.format == "csv":
            import csv as csv_mod
            w = csv_mod.DictWriter(sys.stdout, fieldnames=["事项", "责任人", "截止日期", "优先级"])
            w.writeheader()
            w.writerows(actions)
        else:
            print(format_action_table(actions))
        return

    # 生成完整纪要
    minutes = generate_minutes(text, attendees, args.template, args.name)

    if args.format == "markdown":
        path = save_markdown(minutes, args.output)
        print(minutes)
        print(f"\n✅ 已保存：{path}")
    elif args.format == "docx":
        path = save_docx(minutes, args.output)
        print(minutes)
        print(f"\n✅ 已保存：{path}")
    elif args.format == "email":
        print("--- 邮件正文（可直接复制）---")
        print(minutes)
    else:
        print(minutes)


if __name__ == "__main__":
    main()
