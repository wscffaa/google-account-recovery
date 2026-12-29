<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/hero-light.svg">
  <img alt="google-account-recovery" src=".github/assets/hero-light.svg" width="560">
</picture>

<p><strong>在本地检查自己的 Google 账号申诉草稿，核实后由你决定是否提交。</strong></p>

<p>
  <a href="https://github.com/wscffaa/google-account-recovery/actions/workflows/test-skill.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/wscffaa/google-account-recovery/test-skill.yml?branch=main&amp;style=flat-square&amp;label=tests%20%28main%29" alt="main 分支的 Test Skill 状态"></a>
  <a href="https://github.com/wscffaa/google-account-recovery/releases"><img src="https://img.shields.io/github/v/release/wscffaa/google-account-recovery?style=flat-square&amp;label=release" alt="最新发布版本"></a>
  <a href="https://www.skills.sh/"><img src="https://img.shields.io/badge/skills.sh-compatible-059669?style=flat-square" alt="兼容 skills.sh"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2563EB?style=flat-square" alt="MIT 许可证"></a>
</p>

<p><a href="#快速开始">快速开始</a> · <a href="#copy-to-agent">复制给 Agent</a> · <a href="#本地复核流程">本地复核流程</a> · <a href="#申诉文本检查演示">检查演示</a> · <a href="SAFETY.md">安全边界</a></p>

</div>

# google-account-recovery

[English](README.md) | 中文

[这项技能](skills/google-account-recovery/SKILL.md) 自带一个可独立运行的 Python 3 检查器，能找出草稿中遗留的占位符、邮箱地址等问题。无需安装插件即可离线运行。

> [!IMPORTANT]
>
> 仅用于本人的账号。密码、通行密钥、恢复码、两步验证和 CAPTCHA 均由本人处理。申诉只能由本人提交。本地结果无法预测 Google 的决定。使用 Agent 前请先阅读[安全边界](SAFETY.md)。

## 快速开始

### 方式 1 — 运行本地检查器

在可信仓库副本的根目录运行以下命令。示例为虚构的短文本，预期因长度不足得到 `WARN`，退出码为 `0`。

```sh
printf '%s' 'This is a fictional draft for a local check.' |
  python3 -I -S -B skills/google-account-recovery/scripts/check_appeal_text.py --file - --json
```

### 方式 2 — 作为跨宿主 Agent Skill 安装（`skills.sh`）

```sh
npx skills add wscffaa/google-account-recovery
```

### 方式 3 — 在 Claude Code 中安装（`.claude-plugin/`）

```sh
/plugin marketplace add wscffaa/google-account-recovery
/plugin install google-account-recovery@google-account-recovery
```

## Copy-to-Agent

在已打开可信仓库副本的 Agent 中粘贴以下内容。

```text
先读 SAFETY.md，不启动完整技能，仅用下面的虚构文本做离线检查。
禁止安装、联网、打开浏览器、登录、恢复账号、读取个人资料或凭据、
修改设置、绕过验证或提交任何内容。找不到本地脚本就停止。
仅在仓库根目录运行下列命令。
printf '%s' 'This is a fictional draft for a local check.' |
  python3 -I -S -B skills/google-account-recovery/scripts/check_appeal_text.py --file - --json
仅报告 overall、charCount 和产生警告的检查项，然后停止。
```

## 本地复核流程

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/workflow-zh-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/workflow-zh-light.svg">
  <img alt="本人的申诉草稿交给本地检查器，逐项核实提示后由本人决定是否提交。" src=".github/assets/workflow-zh-light.svg" width="540">
</picture>
</div>

检查自己的草稿时，请在仓库外准备脱敏副本，由本人在本地运行脚本。`--file` 指定草稿，`--compare` 可选，用于和本人写的早期版本比较。逐项核对提示，保留重要事实，即使某个词会触发警告。

## 申诉文本检查演示

<div align="center">
  <img src=".github/assets/linter-demo.gif" alt="check_appeal_text.py 终端演示：先拦截代理词汇与模板复用，随后通过独立重写的 812 字符草稿" width="820">
</div>

<details>
<summary>另一份 812 字符草稿的 <code>--compare</code> 与 <code>--json</code> 结果示例</summary>

```json
{
  "schemaVersion": 1,
  "overall": "PASS",
  "charCount": 812,
  "checks": [
    {
      "id": "length",
      "status": "PASS",
      "message": "Appeal length 812 is within recommended range (600-920, hard limit 1000)."
    },
    {
      "id": "network_proxy_vocab",
      "status": "PASS",
      "matched": [],
      "message": "No forbidden network or proxy vocabulary detected."
    },
    {
      "id": "coppa_age_risk",
      "status": "PASS",
      "matched": [],
      "message": "No COPPA age-risk wording detected."
    },
    {
      "id": "unreplaced_placeholder",
      "status": "PASS",
      "matched": [],
      "message": "No unreplaced template placeholders detected."
    },
    {
      "id": "embedded_email",
      "status": "PASS",
      "count": 0,
      "message": "No embedded email addresses detected in the appeal body."
    },
    {
      "id": "cross_appeal_similarity",
      "status": "PASS",
      "message": "All 1 compared prior appeal(s) are below similarity threshold 0.55."
    }
  ],
  "similarities": [
    {
      "file": "compare#1",
      "sequenceRatio": 0.2314,
      "trigramJaccard": 0.0412,
      "maxSimilarity": 0.2314,
      "threshold": 0.55,
      "status": "PASS"
    }
  ]
}
```

</details>

## 常见问题与安全边界

<details>
<summary>通过检查意味着什么？</summary>

草稿通过了本地文本规则。检查器无法判断账号归属、内容是否属实或申诉资格。请逐段核对原文和译文，私下确认联系邮箱，再自行决定是否提交。

</details>

<details>
<summary>检查报告包含哪些信息？</summary>

报告可能包含命中的词语、字符数、邮箱数量和相似度分数。历史草稿以 `compare#1` 等序号标识。请妥善保管报告和命令历史。Agent 宿主可能保留输入和输出。

</details>

## 社区、安全与许可证

- [SAFETY.md](SAFETY.md) — 运行边界与停止方法
- [SECURITY.md](SECURITY.md) — 如何私下报告软件漏洞
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — 社区行为准则与举报渠道
- [CONTRIBUTING.md](CONTRIBUTING.md) — 贡献指南与本地验证
- [CHANGELOG.md](CHANGELOG.md) — 版本变更记录
- [LICENSE](LICENSE) — MIT 许可证 · [第三方及素材声明](THIRD_PARTY_NOTICES.md)
