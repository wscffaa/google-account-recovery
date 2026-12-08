# Post-Submission Checklist, Pitfalls, and Data Rescue

Use this reference immediately after submitting a Google account recovery appeal or when evaluating risky third-party workarounds.

## Post-Submission Checklist

1. **Restore everyday routing**: Switch the general Google web proxy group in Clash Party back to the user's normal everyday node. Continue leaving any dedicated fail-closed AI/Claude proxy groups untouched.
2. **Respect the review window (12 hours to 2 business days)**: Do not repeatedly attempt to sign in, refresh challenge flows, or submit duplicate appeals while Google's review is pending. Duplicate submissions can reset review queues or reinforce automated-abuse signals.
3. **Monitor the Step-3 contact email**: Watch the designated contact inbox (and spam folder) for Google's official decision message.
4. **Harden immediately upon reinstatement**: As soon as access is restored, open `https://myaccount.google.com/security` and configure Passkey, Authenticator (TOTP), and 10 offline Backup Codes.

## Pitfalls to Avoid

- **Virtual SMS rental and temporary number platforms**: Never use disposable SMS-receive websites or virtual rental numbers to verify a Google account. These numbers are heavily recycled and flagged, frequently causing immediate re-locks permanently tied to an inaccessible disposable number.
- **Defunct legacy browser extensions**: Avoid unmaintained third-party helpers such as `google-qr-sms-helper`. They break against current Google challenge flows and introduce unnecessary credential-exposure risks.
- **Shared appeal templates or shared contact emails**: Reusing identical appeal text or the same Step-3 contact address across multiple accounts links those accounts in automated abuse review.

## Data Rescue Fallback

If a final appeal is rejected while a temporary or partial session still allows access (or Google presents a data-download option on the disabled notice), immediately export account data via `https://takeout.google.com` before the session expires.
