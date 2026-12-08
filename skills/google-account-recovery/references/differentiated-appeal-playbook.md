# Differentiated Disabled-Account Appeal Playbook

Use this playbook when Google displays a disabled-account notice with the official 3-step appeal workflow (disable notice, appeal explanation box up to 1,000 characters, and Step-3 contact email).

## Operating Modes

- **Authorized browser-assisted mode**: The user first navigates to the disabled-account appeal page in Ego Lite and explicitly authorizes the agent to inspect the tab (for example via `ego-browser` `claimTaskSpace`). The agent may read the displayed disable notice and help prepare the form, while pausing for the user on every login, 2FA, CAPTCHA, and final submission step.
- **Manual copy-paste mode**: When no browser automation is available or desired, the user pastes the displayed disable reason and date into chat, and manually copies the approved appeal text and Step-3 contact email into Google's form.

## Step 1 — Capture Exact Notice Facts

Record the exact disable reason headline and disable date shown on Google's page (for example, `Disabled on <DATE>` for suspected automated creation or policy violation). Do not guess or fabricate dates.

## Step 2 — Draft a Restrained, Factual English Appeal

Write a calm, concise English appeal of **750–900 characters** (strictly `<= 1000` characters, targeting `600–920` characters):

- Directly address the automated anti-bot or multi-account false-positive detection shown on the page.
- Cite the exact displayed disable date.
- Confirm manual creation on a personal device for legitimate learning, email, or standard Google services.
- Explicitly rule out scripts, bots, bulk registration tools, or spam activity.
- Offer identity or phone verification and post-recovery 2-Step Verification (2SV) and Passkey enrollment.
- Close with the account owner's real name (`<YOUR_NAME>` replaced before submission; never submit a literal placeholder).

## Three Non-Negotiable Drafting and Anti-Correlation Rules

Use `scripts/check_appeal_text.py` (resolved relative to the installed `SKILL.md` directory) to automatically enforce English appeal length, forbidden network/proxy vocabulary, COPPA age-risk wording, placeholder removal, and cross-appeal text similarity across saved appeals; verify Step-3 contact email distinctness during the human review step (not parsed by the script):

1. **Zero network or proxy vocabulary**: Never mention `VPN`, `proxy`, `proxies`, `node`, `nodes`, `clash`, `clash party`, `mihomo`, `shadowrocket`, `v2ray`, `xray`, `trojan`, `bypass`, `tunnel`, `fq`, `ladder`, or Chinese equivalents (`翻墙`, `代理`, `节点`), nor discuss network switching.
2. **Avoid COPPA age-compliance traps on adult accounts**: Unless the account was genuinely created through Google Family Link (in which case pass `--family-link` to the linter), never write `for my child`, `my child`, `underage`, `my kid`, `for my kid`, `my son`, `my daughter`, or `minor child`. That wording frequently triggers a secondary COPPA age-verification rejection; state personal use or `family member` instead.
3. **Zero template reuse or shared contact emails across multiple appeals**: When recovering more than one account, rewrite every appeal independently with distinct phrasing and structure, compare each new draft against all prior appeals via `--compare`, and supply a distinct Step-3 contact email per account (for example `<EMAIL_1>` at `example.com` for Account 1, `<EMAIL_2>` at `example.org` for Account 2). Never paste the contact email inside the appeal body—place it only in Google's Step-3 field.

## Step 3 — Mandatory Linter Check and Human Final-Review Gate

1. Run the local read-only linter (resolved relative to the installed `SKILL.md` directory, `<skill-dir>`) against the draft and any prior appeal files if appealing multiple accounts:
   ```sh
   python3 <skill-dir>/scripts/check_appeal_text.py --file draft.txt --compare prior-appeal-1.txt --json
   ```
2. Resolve every `FAIL` finding (and review any `WARN` findings) until the linter exits `0`.
3. Present the **paragraph-by-paragraph English and Chinese translation** of the appeal text together with the **Step-3 contact email** to the user, and confirm the Step-3 contact email is distinct from any prior appeal.
4. Wait for explicit human approval, then hand control back to the user so the user personally completes any CAPTCHA or human-verification prompt and clicks the final "Submit appeal" button.
5. Only *after* the user finishes submitting, inspect Google's official confirmation receipt on screen and continue to [post-submit-and-pitfalls.md](post-submit-and-pitfalls.md).
