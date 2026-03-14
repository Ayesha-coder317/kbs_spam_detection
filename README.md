---
title: SMS Spam Expert System
emoji: 📱
colorFrom: red
colorTo: blue
sdk: gradio
sdk_version: 4.0.0
app_file: app.py
pinned: false
---

# 📱 SMS Spam Detection Expert System

A **rule-based, forward-chaining expert system** for detecting SMS spam — no machine learning involved.

## How It Works

The system processes each SMS through a 3-step pipeline:

| Step | Stage | Description |
|------|-------|-------------|
| 1 | Preprocessing | Lowercases and strips punctuation from the raw SMS |
| 2 | Fact Extraction | Detects 6 Boolean signals: urgency, prize, money, action, personal info, and links |
| 3 | Rule Evaluation | Forward-chains through 6 IF-THEN production rules; returns first match or HAM |

## Knowledge Base — Production Rules

| Rule | Condition | Verdict |
|------|-----------|---------|
| RULE_01 | Urgency + Suspicious Link | 🚨 SPAM |
| RULE_02 | Prize Claim + Action Word | 🚨 SPAM |
| RULE_03 | Money Terms + Action Word | 🚨 SPAM |
| RULE_04 | Personal Info Request | 🚨 SPAM |
| RULE_05 | Link + Prize Claim | 🚨 SPAM |
| RULE_06 | Urgency + Money + Action | 🚨 SPAM (high confidence) |
| NONE | No rules fired | ✅ HAM |

## Mistral Second Opinion

When the rule system returns **HAM** but 2 or more spam signals are detected, the app optionally calls `mistral-small-latest` for a second opinion. Set your `MISTRAL_API_KEY` in the Space secrets to enable this feature.

## Tech Stack

- **Python 3** — no ML libraries
- **Gradio** — interactive web UI
- **Mistral AI** — optional LLM second opinion
- **python-dotenv** — environment variable management

## Files

```
├── expert_system.py   # Core rule engine
├── app.py             # Gradio UI
├── test_cases.py      # 12 labelled test cases (12/12 pass)
├── requirements.txt   # Dependencies
├── .env               # API key (not committed)
└── .gitignore
```
