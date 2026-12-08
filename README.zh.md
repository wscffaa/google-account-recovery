<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/hero-light.svg">
  <img alt="google-account-recovery — 跨宿主 Agent Skill" src=".github/assets/hero-light.svg" width="760">
</picture>

<p><strong>Google 账号风险降级与差异化申诉标准作业程序（SOP）</strong></p>

<p>
  <a href="https://github.com/wscffaa/google-account-recovery/actions/workflows/test-skill.yml"><img src="https://img.shields.io/github/actions/workflow/status/wscffaa/google-account-recovery/test-skill.yml?style=flat-square&label=tests" alt="CI Tests"></a>
  <a href="https://github.com/wscffaa/google-account-recovery/releases"><img src="https://img.shields.io/github/v/release/wscffaa/google-account-recovery?style=flat-square&label=release" alt="Release"></a>
  <a href="https://skills.sh"><img src="https://img.shields.io/badge/skills.sh-compatible-059669?style=flat-square" alt="skills.sh compatible"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2563EB?style=flat-square" alt="MIT License"></a>
</p>

<p><a href="#快速开始">快速开始</a> · <a href="#申诉文本检查演示">检查演示</a> · <a href="#恢复与申诉决策流程">决策流程</a> · <a href="#官方工具与常见陷阱">工具与陷阱</a> · <a href="#常见问题与安全边界">常见问题</a></p>

</div>

# google-account-recovery

[English](README.md) | 中文

`google-account-recovery` 是一个跨宿主 Agent Skill（支持 `Claude Code`、`Codex`、`Antigravity`、`Cursor`、`OpenCode`），并配套零第三方依赖的 Python 3 只读申诉文本检查器（`check_appeal_text.py`），用于指导 Google 账号风险降级恢复与停用账号差异化申诉。

> [!IMPORTANT]
>
> **人工安全边界与代理隔离红线**：密码输入、Passkey 注册、两步验证/短信验证、备用恢复码、**所有 CAPTCHA / “验证您是真人”挑战**以及最终点击“提交申诉”按钮均必须由人类操作者本人完成。Agent 绝不解题、点击或绕过 CAPTCHA，在逐段展示中英文申诉文本与第 3 步联系邮箱并获用户批准后将控制权交还给用户本人点击提交，仅在提交完成后查看官方回执。调整 Clash Party 路由时，**仅**将通用 Google 网页代理组切换至干净的**香港（HK）**节点（备选 **TW** / **SG**，严禁使用 **JP** 或 **US**），绝不触碰专用 fail-closed AI/Claude 代理组。

## 快速开始

### 方式 1 — 作为跨宿主 Agent Skill 安装（`skills.sh`）

```sh
npx skills add wscffaa/google-account-recovery
```

### 方式 2 — 在 Claude Code 中安装（`.claude-plugin/`）

```sh
/plugin marketplace add wscffaa/google-account-recovery
/plugin install google-account-recovery@google-account-recovery
```

### 方式 3 — 本地运行只读申诉文本检查器

```sh
python3 skills/google-account-recovery/scripts/check_appeal_text.py --file draft.txt
python3 skills/google-account-recovery/scripts/check_appeal_text.py --file draft-2.txt --compare draft-1.txt --json
```

## 申诉文本检查演示

<div align="center">
  <img src=".github/assets/linter-demo.gif" alt="check_appeal_text.py 终端演示：先拦截代理词汇与模板复用，随后通过独立重写的 812 字符草稿" width="820">
</div>

<details>
<summary>示例 <code>--json</code> 输出（<code>schemaVersion: 1</code>，已脱敏）</summary>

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

## 恢复与申诉决策流程

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/workflow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/workflow-light.svg">
  <img alt="恢复与申诉决策流程" src=".github/assets/workflow-light.svg" width="900">
</picture>
</div>

| 阶段 | 目标 | 核心规则 | 参考文档 |
|---|---|---|---|
| 1. 代理隔离 | 避开无法路由的美国（`244444`/`96831`）与日本（`0005`/`00590104`）短信短码 | 仅将通用 Google 网页代理组切换为 HK（备选 TW/SG），严禁改动专用 AI/Claude 代理组 | [proxy-isolation-and-cloud-shell.md](skills/google-account-recovery/references/proxy-isolation-and-cloud-shell.md) |
| 2. 无痕窗口 + Cloud Shell | 在干净浏览器上下文中触发风控降级登录 | 新建无痕窗口（`Cmd + Shift + N` / `Ctrl + Shift + N`）打开 `https://shell.cloud.google.com`；由人工完成登录、两步验证与 CAPTCHA | [proxy-isolation-and-cloud-shell.md](skills/google-account-recovery/references/proxy-isolation-and-cloud-shell.md) |
| 3. 分支 A（正常）/ 分支 B（停用） | 加固已恢复账号或提交差异化申诉 | 分支 A：绑定 Passkey + TOTP + 10 组备用码；分支 B：起草 750–900 字符英文申诉、通过 `check_appeal_text.py` 检查并经人工终审批准 | [differentiated-appeal-playbook.md](skills/google-account-recovery/references/differentiated-appeal-playbook.md) |
| 4. 提交后冷静期 | 避免重置审核队列并保底抢救数据 | 恢复日常节点，在 12 小时至 2 个工作日审核期内切勿反复重试；若仍有临时会话可用，通过 Google Takeout 导出数据 | [post-submit-and-pitfalls.md](skills/google-account-recovery/references/post-submit-and-pitfalls.md) |

## 官方工具与常见陷阱

| 工具 / 网址 | 在流程中的作用 | 官方来源 / 命令 |
|---|---|---|
| Clash Party | 仅切换通用网页代理组（HK / TW / SG） | `brew install --cask clash-party` · `https://github.com/mihomo-party-org/clash-party/releases` |
| Chromium / Ego Lite | 打开干净的无痕会话（`Cmd + Shift + N` / `Ctrl + Shift + N`） | 浏览器标准无痕模式 |
| Google Cloud Shell | 风控降级登录入口 | `https://shell.cloud.google.com` |
| Google 账号安全中心 | 绑定 Passkey、身份验证器（TOTP）与 10 组离线备用码 | `https://myaccount.google.com/security` |
| Google Takeout | 申诉被拒但临时会话仍有效时的数据抢救导出 | `https://takeout.google.com` |

> [!WARNING]
>
> **切勿使用虚拟接码平台与已失效的旧版扩展**：一次性虚拟接码号码极易触发二次封锁并永久绑定到无法再找回的废弃号码；`google-qr-sms-helper` 等停止维护的旧扩展不仅失效，还会带来凭据泄露风险。

## 常见问题与安全边界

<details>
<summary>为什么必须避开日本（JP）与美国（US）节点？</summary>

美国节点容易触发 `244444` 或 `96831` 本土短信短码，日本节点则会触发 `0005` 或 `00590104` 日本本土短码，非当地 SIM 卡均无法可靠收发。选择香港（HK）、台湾（TW）或新加坡（SG）节点可避开此类本土短码陷阱。

</details>

<details>
<summary>本 Skill 是否会自动填写密码、两步验证、CAPTCHA 或自动提交申诉？</summary>

不会。密码、Passkey 注册、两步验证/短信验证、所有 CAPTCHA 人机挑战以及最终点击“提交申诉”按钮均为严格的人工专属步骤。Skill 会在每个验证边界暂停，先通过 `check_appeal_text.py` 本地检查、逐段展示中英文申诉文本与第 3 步联系邮箱，待用户明确批准后将控制权交还给用户本人点击提交。

</details>

<details>
<summary>为什么 <code>check_appeal_text.py</code> 默认拦截 <code>for my child</code> 等表述？</summary>

在成人 Google 账号申诉中出现儿童相关措辞，极易触发 COPPA 年龄合规二次拒审。除非账号确实通过 Google Family Link 创建（可显式传入 `--family-link`），否则应改写为个人使用或 `family member`。

</details>

<details>
<summary>检查器在扫描申诉草稿时如何保护隐私？</summary>

`check_appeal_text.py` 为 100% 只读脚本，绝不在 stdout、stderr 或 `--json` 输出中回显原始邮箱地址、文件路径或历史申诉正文；相似度对比结果仅输出匿名序号标签（`compare#1`、`compare#2` 等）与数值分数。

</details>

## 社区、安全与许可证

- [SECURITY.md](SECURITY.md) — 通过 GitHub Security Advisories 私密上报安全漏洞
- [CHANGELOG.md](CHANGELOG.md) — 版本变更记录（`1.0.0`）
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — 社区行为准则与举报渠道
- [CONTRIBUTING.md](https://github.com/wscffaa/google-account-recovery/blob/main/CONTRIBUTING.md) — 贡献指南与本地验证说明
- [LICENSE](LICENSE) — MIT 许可证（`Copyright (c) 2026 wscffaa`）
