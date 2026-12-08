# Proxy Isolation and Cloud Shell Risk-Downgrade

Use this playbook when a Google account triggers an unroutable SMS shortcode verification challenge (such as US or JP shortcodes) or needs a clean risk-downgrade login path before hardening security factors.

## Official Tools

- **Clash Party**: Install via `brew install --cask clash-party` on macOS or download official releases from `https://github.com/mihomo-party-org/clash-party/releases`.
- **Browser**: Chromium or Ego Lite using a fresh Incognito window (`Cmd + Shift + N` on macOS, `Ctrl + Shift + N` on Windows/Linux).

## Proxy Isolation Contract

Adjust **only** the general Google web proxy group in Clash Party to a clean **Hong Kong (HK)** residential or low-risk node. If HK is unavailable or degraded, fall back to **Taiwan (TW)** or **Singapore (SG)**.

Never touch, rebind, or disable dedicated fail-closed AI or Claude proxy groups, separate local listeners, or host firewall rules.

### Why Japan (JP) and United States (US) Nodes Must Be Avoided

- **United States (US)**: Frequently triggers US domestic SMS shortcodes (`244444` or `96831`) that international SIM cards cannot send or route reliably.
- **Japan (JP)**: Must also be avoided because JP egress triggers Japanese domestic shortcodes (`0005` or `00590104`) that likewise fail on non-JP SIM cards.

## Read-Only Reachability Check

Before opening the login flow, run a read-only HTTPS reachability probe to `https://accounts.google.com`. This probe only checks HTTPS reachability; the user must confirm the active general Google proxy group region (HK/TW/SG) and verify that any dedicated fail-closed AI/Claude proxy group remains untouched directly in Clash Party's read-only status/UI:

```sh
curl -sS -o /dev/null -w "HTTP %{http_code} (%{time_total}s)\n" --max-time 10 https://accounts.google.com
```

## Incognito + Cloud Shell Risk-Downgrade Flow

1. Close all stale browser tabs that previously hit a US or JP verification challenge.
2. Open a fresh Incognito window (`Cmd + Shift + N` on macOS / `Ctrl + Shift + N` on Windows/Linux).
3. Navigate to `https://shell.cloud.google.com` (or use the official mobile `Google Cloud` app on a trusted phone connected through the same clean HK/TW/SG node).
4. **Pause for human-only authentication**: Hand control to the user to enter their email, password, 2FA/SMS prompt, and any CAPTCHA or "verify you are human" challenge. Never automate or bypass these steps.

## Branching Outcome

- **Branch A — Account Active (Downgraded into Cloud Shell)**:
  1. Immediately open `https://myaccount.google.com/security` in the same authenticated session.
  2. Have the user enroll **Passkey**, **Authenticator (TOTP)**, and generate **10 Backup Codes** stored offline.
  3. Have the user sign back into the official Google App or YouTube on a trusted mobile device over the same clean HK/TW/SG node to rebuild device trust.
- **Branch B — Account Disabled (3-Step Appeal Flow)**:
  1. Do not retry login repeatedly.
  2. Proceed directly to [differentiated-appeal-playbook.md](differentiated-appeal-playbook.md).
