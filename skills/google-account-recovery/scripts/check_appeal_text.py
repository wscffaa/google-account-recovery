#!/usr/bin/env python3
"""Read-only linter for Google account recovery appeal drafts.

Validates length, forbidden network/proxy vocabulary, COPPA age-risk wording,
unreplaced placeholders, embedded email addresses (redacted), and cross-appeal
similarity against prior appeals using Python 3 standard library only.
"""

from __future__ import annotations

import argparse
import difflib
import json
import re
import sys
import unicodedata
from pathlib import Path
from typing import Any, NoReturn

SCHEMA_VERSION = 1
DEFAULT_MIN_CHARS = 600
DEFAULT_SOFT_MAX_CHARS = 920
DEFAULT_MAX_CHARS = 1000
GOOGLE_HARD_MAX_CHARS = 1000
DEFAULT_MAX_SIMILARITY = 0.55

ASCII_FORBIDDEN_NETWORK_TERMS: tuple[str, ...] = (
    "clash party",
    "shadowrocket",
    "proxies",
    "mihomo",
    "trojan",
    "bypass",
    "tunnel",
    "ladder",
    "proxy",
    "clash",
    "v2ray",
    "nodes",
    "xray",
    "node",
    "vpn",
    "fq",
)

CJK_FORBIDDEN_NETWORK_TERMS: tuple[str, ...] = (
    "翻墙",
    "代理",
    "节点",
)

COPPA_AGE_RISK_TERMS: tuple[str, ...] = (
    "for my child",
    "for my kid",
    "my daughter",
    "minor child",
    "my child",
    "underage",
    "my kid",
    "my son",
)

HARD_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("<YOUR_NAME>", re.compile(r"<\s*YOUR_NAME\s*>", re.IGNORECASE)),
    ("[YOUR_NAME]", re.compile(r"\[\s*YOUR_NAME\s*\]", re.IGNORECASE)),
    ("YOUR_NAME", re.compile(r"(?<![A-Za-z0-9])YOUR_NAME(?![A-Za-z0-9])")),
    ("<DATE>", re.compile(r"<\s*DATE\s*>", re.IGNORECASE)),
    ("<EMAIL_N>", re.compile(r"<\s*EMAIL_\d+\s*>", re.IGNORECASE)),
)

SOFT_PLACEHOLDER_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Alex Chen", re.compile(r"(?<![A-Za-z0-9])Alex[\s_-]+Chen(?![A-Za-z0-9])", re.IGNORECASE)),
)

EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}(?![A-Za-z0-9])"
)
TOKEN_RE = re.compile(r"[a-z0-9]+")


def _normalize_line_endings(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def _normalize_for_analysis(text: str) -> str:
    return unicodedata.normalize("NFKC", _normalize_line_endings(text))


def _normalize_text(text: str) -> str:
    return " ".join(TOKEN_RE.findall(_normalize_for_analysis(text).lower()))


def _word_trigrams(normalized_text: str) -> set[tuple[str, ...]]:
    words = normalized_text.split()
    if not words:
        return set()
    if len(words) < 3:
        return {tuple(words)}
    return {tuple(words[i : i + 3]) for i in range(len(words) - 2)}


def compute_similarity(text_a: str, text_b: str) -> tuple[float, float, float, bool]:
    """Return (sequence_ratio, trigram_jaccard, max_similarity, comparable)."""
    norm_a = _normalize_text(text_a)
    norm_b = _normalize_text(text_b)
    if not norm_a or not norm_b:
        return 0.0, 0.0, 0.0, False
    seq_ratio = difflib.SequenceMatcher(None, norm_a, norm_b).ratio()
    tri_a = _word_trigrams(norm_a)
    tri_b = _word_trigrams(norm_b)
    union = tri_a | tri_b
    jaccard = (len(tri_a & tri_b) / len(union)) if union else 0.0
    return seq_ratio, jaccard, max(seq_ratio, jaccard), True


def _match_ascii_terms(text: str, terms: tuple[str, ...]) -> list[str]:
    matched: list[str] = []
    for term in terms:
        escaped = r"[\s_-]+".join(re.escape(part) for part in term.split())
        pattern = re.compile(rf"(?<![A-Za-z0-9]){escaped}(?![A-Za-z0-9])", re.IGNORECASE)
        if pattern.search(text):
            matched.append(term)
    return matched


def lint_appeal(
    raw_text: str,
    *,
    min_chars: int = DEFAULT_MIN_CHARS,
    max_chars: int = DEFAULT_MAX_CHARS,
    family_link: bool = False,
    compare_entries: list[tuple[str, str]] | None = None,
    max_similarity: float = DEFAULT_MAX_SIMILARITY,
) -> dict[str, Any]:
    """Evaluate an appeal draft and return a sanitized structured report."""
    stripped = _normalize_line_endings(raw_text).strip()
    analyzed = _normalize_for_analysis(stripped)
    char_count = len(stripped)
    checks: list[dict[str, Any]] = []
    similarities: list[dict[str, Any]] = []

    # 1. Length check
    soft_max = min(DEFAULT_SOFT_MAX_CHARS, max_chars)
    if char_count == 0:
        checks.append(
            {
                "id": "length",
                "status": "FAIL",
                "message": "Appeal text is empty.",
            }
        )
    elif char_count > max_chars:
        checks.append(
            {
                "id": "length",
                "status": "FAIL",
                "message": f"Appeal length {char_count} exceeds hard limit {max_chars} characters.",
            }
        )
    elif char_count < min_chars:
        checks.append(
            {
                "id": "length",
                "status": "WARN",
                "message": f"Appeal length {char_count} is below recommended minimum {min_chars} characters (target 750-900).",
            }
        )
    elif char_count > soft_max:
        checks.append(
            {
                "id": "length",
                "status": "WARN",
                "message": f"Appeal length {char_count} is above recommended ceiling {soft_max} characters (hard limit {max_chars}).",
            }
        )
    else:
        checks.append(
            {
                "id": "length",
                "status": "PASS",
                "message": f"Appeal length {char_count} is within recommended range ({min_chars}-{soft_max}, hard limit {max_chars}).",
            }
        )

    # 2. Forbidden network / proxy vocabulary (NFKC + ASCII alphanumeric boundaries)
    matched_network = _match_ascii_terms(analyzed, ASCII_FORBIDDEN_NETWORK_TERMS)
    for cjk_term in CJK_FORBIDDEN_NETWORK_TERMS:
        if cjk_term in analyzed:
            matched_network.append(cjk_term)
    if matched_network:
        checks.append(
            {
                "id": "network_proxy_vocab",
                "status": "FAIL",
                "matched": sorted(set(matched_network)),
                "message": "Remove forbidden network/proxy vocabulary: "
                + ", ".join(sorted(set(matched_network)))
                + ".",
            }
        )
    else:
        checks.append(
            {
                "id": "network_proxy_vocab",
                "status": "PASS",
                "matched": [],
                "message": "No forbidden network or proxy vocabulary detected.",
            }
        )

    # 3. COPPA age-risk vocabulary
    matched_coppa = _match_ascii_terms(analyzed, COPPA_AGE_RISK_TERMS)
    if family_link:
        checks.append(
            {
                "id": "coppa_age_risk",
                "status": "PASS",
                "matched": [],
                "message": "COPPA age-risk check bypassed via explicit --family-link flag.",
            }
        )
    elif matched_coppa:
        checks.append(
            {
                "id": "coppa_age_risk",
                "status": "FAIL",
                "matched": sorted(set(matched_coppa)),
                "message": (
                    "Avoid COPPA age-risk phrases on non-Family-Link accounts ("
                    + ", ".join(sorted(set(matched_coppa)))
                    + "); rewrite using 'personal use' or 'family member', or pass --family-link if genuinely a Family Link account."
                ),
            }
        )
    else:
        checks.append(
            {
                "id": "coppa_age_risk",
                "status": "PASS",
                "matched": [],
                "message": "No COPPA age-risk wording detected.",
            }
        )

    # 4. Unreplaced placeholder check
    hard_placeholders = [
        label for label, pattern in HARD_PLACEHOLDER_PATTERNS if pattern.search(analyzed)
    ]
    soft_placeholders = [
        label for label, pattern in SOFT_PLACEHOLDER_PATTERNS if pattern.search(analyzed)
    ]
    if hard_placeholders:
        checks.append(
            {
                "id": "unreplaced_placeholder",
                "status": "FAIL",
                "matched": hard_placeholders,
                "message": "Replace literal template placeholders before submission: "
                + ", ".join(hard_placeholders)
                + ".",
            }
        )
    elif soft_placeholders:
        checks.append(
            {
                "id": "unreplaced_placeholder",
                "status": "WARN",
                "matched": soft_placeholders,
                "message": "Sample placeholder name detected ("
                + ", ".join(soft_placeholders)
                + "); verify this is replaced with the account owner's real name before submission.",
            }
        )
    else:
        checks.append(
            {
                "id": "unreplaced_placeholder",
                "status": "PASS",
                "matched": [],
                "message": "No unreplaced template placeholders detected.",
            }
        )

    # 5. Embedded email / contact redaction guard (NEVER echo raw email addresses)
    email_matches = EMAIL_RE.findall(analyzed)
    if email_matches:
        checks.append(
            {
                "id": "embedded_email",
                "status": "WARN",
                "count": len(email_matches),
                "message": (
                    f"Detected {len(email_matches)} embedded email address(es) in the appeal body (redacted). "
                    "Place the contact email in Google's Step-3 contact field instead of the appeal body."
                ),
            }
        )
    else:
        checks.append(
            {
                "id": "embedded_email",
                "status": "PASS",
                "count": 0,
                "message": "No embedded email addresses detected in the appeal body.",
            }
        )

    # 6. Cross-appeal similarity check (opaque compare#<n> labels, fail on non-comparable)
    compare_failed = False
    non_comparable_count = 0
    for label, prior_text in compare_entries or []:
        seq_ratio, trigram_jaccard, max_score, comparable = compute_similarity(
            analyzed, prior_text
        )
        if not comparable:
            compare_failed = True
            non_comparable_count += 1
            similarities.append(
                {
                    "file": label,
                    "sequenceRatio": 0.0,
                    "trigramJaccard": 0.0,
                    "maxSimilarity": 0.0,
                    "threshold": round(max_similarity, 4),
                    "status": "FAIL",
                    "reason": "non_comparable",
                }
            )
            continue

        status = "FAIL" if max_score >= max_similarity else "PASS"
        if status == "FAIL":
            compare_failed = True
        similarities.append(
            {
                "file": label,
                "sequenceRatio": round(seq_ratio, 4),
                "trigramJaccard": round(trigram_jaccard, 4),
                "maxSimilarity": round(max_score, 4),
                "threshold": round(max_similarity, 4),
                "status": status,
            }
        )

    if compare_entries:
        if non_comparable_count > 0:
            checks.append(
                {
                    "id": "cross_appeal_similarity",
                    "status": "FAIL",
                    "message": (
                        f"Non-comparable input detected across {non_comparable_count} comparison(s) "
                        "(empty, whitespace-only, or zero normalized tokens); supply valid English appeal text."
                    ),
                }
            )
        elif compare_failed:
            checks.append(
                {
                    "id": "cross_appeal_similarity",
                    "status": "FAIL",
                    "message": f"Candidate appeal similarity meets or exceeds threshold {max_similarity:.2f} against one or more prior appeals; rewrite independently.",
                }
            )
        else:
            checks.append(
                {
                    "id": "cross_appeal_similarity",
                    "status": "PASS",
                    "message": f"All {len(compare_entries)} compared prior appeal(s) are below similarity threshold {max_similarity:.2f}.",
                }
            )

    statuses = {c["status"] for c in checks}
    if "FAIL" in statuses:
        overall = "FAIL"
    elif "WARN" in statuses:
        overall = "WARN"
    else:
        overall = "PASS"

    return {
        "schemaVersion": SCHEMA_VERSION,
        "overall": overall,
        "charCount": char_count,
        "checks": checks,
        "similarities": similarities,
    }


class _SanitizedArgumentParser(argparse.ArgumentParser):
    """ArgumentParser that never echoes raw user arguments, paths, or values on error."""

    def error(self, message: str) -> NoReturn:
        print("error: invalid CLI arguments (run with --help)", file=sys.stderr)
        raise SystemExit(2)


def _build_parser() -> argparse.ArgumentParser:
    parser = _SanitizedArgumentParser(
        prog="check_appeal_text.py",
        description=(
            "Read-only linter for Google account recovery appeal drafts. "
            "Exit 0 on PASS/WARN, 1 on FAIL, 2 on invalid arguments or unreadable input."
        ),
    )
    src = parser.add_mutually_exclusive_group()
    src.add_argument(
        "--file",
        metavar="PATH",
        help="Path to appeal text file, or '-' to read from stdin.",
    )
    src.add_argument(
        "--text",
        metavar="STRING",
        help="Inline appeal text to lint.",
    )
    parser.add_argument(
        "--compare",
        action="append",
        default=[],
        metavar="PREV_APPEAL_FILE",
        help="Prior appeal file to compare against for anti-correlation similarity (repeatable).",
    )
    parser.add_argument(
        "--max-similarity",
        type=float,
        default=DEFAULT_MAX_SIMILARITY,
        help=f"Maximum allowed similarity ratio before failing (default: {DEFAULT_MAX_SIMILARITY}).",
    )
    parser.add_argument(
        "--family-link",
        action="store_true",
        help="Opt in when the account is genuinely a Google Family Link child account.",
    )
    parser.add_argument(
        "--min-chars",
        type=int,
        default=DEFAULT_MIN_CHARS,
        help=f"Recommended minimum character count (default: {DEFAULT_MIN_CHARS}).",
    )
    parser.add_argument(
        "--max-chars",
        type=int,
        default=DEFAULT_MAX_CHARS,
        help=f"Hard maximum character count in 1..{GOOGLE_HARD_MAX_CHARS} (default: {DEFAULT_MAX_CHARS}).",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Emit sanitized machine-readable JSON output.",
    )
    return parser


def _read_utf8_file(path_str: str, label: str) -> str:
    path = Path(path_str)
    try:
        if not path.is_file():
            raise OSError("not a regular file")
        raw_bytes = path.read_bytes()
    except OSError:
        print(f"error: unreadable {label}", file=sys.stderr)
        raise SystemExit(2)
    try:
        return _normalize_line_endings(raw_bytes.decode("utf-8", errors="strict"))
    except UnicodeDecodeError:
        print(f"error: invalid UTF-8 in {label}", file=sys.stderr)
        raise SystemExit(2)


def _read_utf8_stdin() -> str:
    try:
        raw_bytes = sys.stdin.buffer.read()
    except OSError:
        print("error: unreadable stdin input", file=sys.stderr)
        raise SystemExit(2)
    try:
        return _normalize_line_endings(raw_bytes.decode("utf-8", errors="strict"))
    except UnicodeDecodeError:
        print("error: invalid UTF-8 in stdin input", file=sys.stderr)
        raise SystemExit(2)


def _format_human_report(report: dict[str, Any]) -> str:
    lines = [
        f"Overall: {report['overall']} (chars: {report['charCount']})",
    ]
    for check in report["checks"]:
        lines.append(f"[{check['status']}] {check['id']}: {check['message']}")
    for sim in report["similarities"]:
        if sim.get("reason") == "non_comparable":
            lines.append(f"[{sim['status']}] compare {sim['file']}: non_comparable")
        else:
            lines.append(
                f"[{sim['status']}] compare {sim['file']}: "
                f"seq={sim['sequenceRatio']:.4f}, trigram={sim['trigramJaccard']:.4f}, "
                f"max={sim['maxSimilarity']:.4f} (threshold {sim['threshold']:.2f})"
            )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if (
        args.min_chars < 0
        or args.max_chars < 1
        or args.max_chars > GOOGLE_HARD_MAX_CHARS
        or args.min_chars > args.max_chars
    ):
        print(
            f"error: invalid character bounds (--max-chars must be 1..{GOOGLE_HARD_MAX_CHARS}, 0 <= --min-chars <= --max-chars)",
            file=sys.stderr,
        )
        return 2
    if not (0.0 < args.max_similarity <= 1.0):
        print("error: invalid --max-similarity (must be in (0.0, 1.0])", file=sys.stderr)
        return 2

    if args.text is not None:
        raw_text = args.text
    elif args.file is not None:
        if args.file == "-":
            raw_text = _read_utf8_stdin()
        else:
            raw_text = _read_utf8_file(args.file, "--file input")
    elif not sys.stdin.isatty():
        raw_text = _read_utf8_stdin()
    else:
        print(
            "error: missing appeal input (provide --file, --text, or piped stdin)",
            file=sys.stderr,
        )
        return 2

    compare_entries: list[tuple[str, str]] = []
    for idx, compare_path in enumerate(args.compare, start=1):
        prior_text = _read_utf8_file(compare_path, f"--compare #{idx}")
        compare_entries.append((f"compare#{idx}", prior_text))

    report = lint_appeal(
        raw_text,
        min_chars=args.min_chars,
        max_chars=args.max_chars,
        family_link=args.family_link,
        compare_entries=compare_entries,
        max_similarity=args.max_similarity,
    )

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        print(_format_human_report(report))

    return 1 if report["overall"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
