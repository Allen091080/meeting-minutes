# meeting-minutes 📝

> 会议纪要自动整理技能 — 把录音转写、口述或聊天记录整理成专业会议纪要，自动提取 Action Items、责任人、截止日期。

[![Version](https://img.shields.io/badge/version-1.0.0-blue.svg)](https://github.com/Allen091080/meeting-minutes/releases/tag/v1.0.0)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-macOS%20%7C%20Linux%20%7C%20Windows-lightgrey)](.)
[![OpenClaw Skill](https://img.shields.io/badge/OpenClaw-Skill-green)](https://skills.sh)

---

## ✨ 功能特性

- 📋 **多种输入** — 文本文件、命令行口述、微信/钉钉聊天记录
- ✅ **自动提取 Action Items** — 识别责任人、事项、截止日期
- 🔴 **优先级判断** — 含"紧急/今天"→高，"本周"→中
- 📄 **多种输出** — Markdown、Word (.docx)、邮件格式
- 🎯 **4种模板** — 标准纪要/高管简报/敏捷站会/项目会议
- 🤖 **自动识别参会人** — 从文本中自动提取人名

## 📋 需求

| 依赖 | 用途 | 安装 |
|------|------|------|
| Python 3.10+ | 运行环境 | 内置 |
| python-docx | 导出 Word | `pip3 install python-docx`（可选）|

## 🚀 安装

```bash
npx skills add https://github.com/Allen091080/meeting-minutes -g -y
```

## 📖 使用示例

### 整理会议记录

```bash
python3 scripts/minutes.py --input meeting_notes.txt --attendees "张三,李四,王五"
```

### 直接口述（管道输入）

```bash
echo "今天下午3点开了产品评审会，参加的有产品经理小张、开发负责人老李。
讨论了新功能的上线时间，决定3月20日发布。小张需要在3月18日之前完成需求文档，
老李负责技术方案，3月19日给出评估。" | python3 scripts/minutes.py --stdin
```

输出示例：

```
============================================================
                          会议纪要
============================================================

【基本信息】
  会议名称：工作会议
  日期时间：2026年03月14日
  参与人员：小张、老李
  记录人员：（请填写）

【讨论内容】
  · 今天下午3点开了产品评审会...
  · 讨论了新功能的上线时间，决定3月20日发布
  · 小张需要在3月18日之前完成需求文档
  · 老李负责技术方案，3月19日给出评估

【Action Items（待办事项）】
  #   事项                       责任人   截止日期   优先级
  ────────────────────────────────────────────────────────
  1   完成需求文档                小张     3月18日    高
  2   给出技术方案评估            老李     3月19日    高
  ────────────────────────────────────────────────────────

【下次会议】
  时间：待定
  待确认议题：

────────────────────────────────────────────────────────────
本纪要由 meeting-minutes skill 自动生成 | 2026年03月14日
```

### 导出为 Word 文档

```bash
pip3 install python-docx
python3 scripts/minutes.py --input notes.txt --format docx --output ~/minutes/
# ✅ 已保存：~/minutes/minutes_2026-03-14.docx
```

### 处理微信群聊记录

```bash
python3 scripts/minutes.py --chat ~/Downloads/wechat_export.txt --filter-noise --format markdown
```

### 只提取 Action Items

```bash
# 导出为 CSV（可导入 Notion/飞书/Jira）
python3 scripts/minutes.py --input notes.txt --actions-only --format csv

# 导出为 JSON
python3 scripts/minutes.py --input notes.txt --actions-only --format json
```

### 使用模板

```bash
# 查看可用模板
python3 scripts/minutes.py --list-templates
# standard  标准会议纪要
# executive 高管简报
# agile     敏捷站会纪要
# project   项目会议纪要

# 使用高管简报模板（精简版）
python3 scripts/minutes.py --input notes.txt --template executive
```

## 💬 与 AI Agent 对话

```
帮我整理一下这段会议记录：
"今天和王总、小李开了个会，讨论了Q2目标...
小李下周五前给出各区域指标分解..."
→ 输出标准会议纪要 + Action Items 表格

帮我把这个导出成 Word 文档
→ 生成 .docx 文件

只给我待办事项，导出 CSV
→ 提取 Action Items，导出可导入项目管理工具的 CSV
```

## 📁 项目结构

```
meeting-minutes/
├── SKILL.md              # Agent 技能定义
├── scripts/
│   └── minutes.py        # 核心脚本
├── README.md
├── LICENSE               # MIT
└── .github/
    └── workflows/
        └── test.yml
```

## 📄 License

MIT © 2026 [Allen091080](https://github.com/Allen091080)
