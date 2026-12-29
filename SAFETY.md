# Safe use

Use this project only for your own account. Start with the synthetic example in the [English](README.md#copy-to-agent) or [Chinese](README.zh.md#copy-to-agent) guide. No account access is needed.

## What runs locally

[check_appeal_text.py](skills/google-account-recovery/scripts/check_appeal_text.py) reads UTF-8 text from standard input or a file you specify. Optional `--compare` inputs are also local files. The script writes its report to standard output and diagnostics to standard error. It has no network calls, telemetry, credential store or submission step.

The report can contain counts, matched terms and similarity scores. A shell can retain commands, and a host can log prompts or output. Keep personal drafts out of chat, command arguments, screenshots, issues and shared logs. For a private review, use the standalone script locally with a redacted copy outside the repository. Check the host's permissions before installing any skill.

## Where you take over

- Never give an agent passwords, passkeys, recovery codes, cookies, verification codes or real contact details. Handle sign-in, 2FA and CAPTCHA yourself on the official site. Stop if a tool asks for these or offers to bypass a check.
- Treat flags as editing hints. Check the facts against your own records, compare translations and verify the contact address yourself. Keep material facts even when the linter flags a word. A passing check cannot predict the outcome.
- You alone decide whether to proceed. Only you may fill in private details and submit an appeal. Follow the instructions shown by Google.

## Stopping safely

Interrupt the command or close the agent session. The standalone checker makes no changes to drafts or accounts. If you installed the skill, disable it in the host and review any permissions you granted. Keep the original draft separate so you can discard edits without losing it.

Use [SECURITY.md](SECURITY.md) for a software vulnerability and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) for a conduct concern.
