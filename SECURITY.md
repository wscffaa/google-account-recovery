# Security policy

Use this policy for flaws in the skill, appeal checker or workflows, including unintended disclosure of draft text. For safe operation see [SAFETY.md](SAFETY.md). For harassment or other conduct concerns see [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Reporting a vulnerability

1. Open the [repository security page](https://github.com/wscffaa/google-account-recovery/security). If **Report a vulnerability** is available, follow [GitHub’s private reporting instructions](https://docs.github.com/en/code-security/how-tos/report-and-fix-vulnerabilities/report-privately).
2. If the option is missing, keep the details private. Ask the maintainer only for a private reporting channel. Wait for a confirmed channel before sending any details.
3. In private, include the affected version or commit, file path, impact, expected behavior and minimal steps using synthetic text. Omit real account information, credentials, personal data, screenshots and raw logs.

Never post vulnerability details in public issues, pull requests or discussions. No response time or fix date is guaranteed.

## Scope

The supported release is the latest `1.x` version. If you can reproduce the problem offline with synthetic input, indicate whether it affects that release or a revision of `main`. Never test against a live account.

The linter should leave files unchanged and keep addresses and appeal text out of reports. Authentication, verification challenges and final submission must remain under the account owner's control.
