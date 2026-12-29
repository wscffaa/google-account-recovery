"""Unit tests for check_appeal_text.py, release workflow logic, and repository hygiene."""

from __future__ import annotations

import ipaddress
import json
import os
import re
import stat
import struct
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT_PATH = REPO_ROOT / "skills" / "google-account-recovery" / "scripts" / "check_appeal_text.py"
_OVERLAY_RELEASE_WORKFLOW = REPO_ROOT / "release-overlay" / ".github" / "workflows" / "release.yml"
RELEASE_WORKFLOW_PATH = (
    _OVERLAY_RELEASE_WORKFLOW
    if _OVERLAY_RELEASE_WORKFLOW.is_file()
    else REPO_ROOT / ".github" / "workflows" / "release.yml"
)

CLEAN_APPEAL_780 = (
    "Hello Google Accounts Team, I am requesting a manual review of my personal Google "
    "account disabled on November 12, 2026 under an automated policy check. I created "
    "this account myself on my own laptop for routine email correspondence, technical "
    "study notes, calendar planning, and standard Google services. I have never used "
    "scripts, bots, bulk registration tools, or spam software, and I believe this flag "
    "is an automated false positive. I am happy to verify my identity by phone or any "
    "additional security check you require, and once access is restored I will enable "
    "2-Step Verification with a hardware Passkey and offline backup codes to keep the "
    "account well protected. Thank you for taking the time to re-evaluate my account "
    "history and reinstate normal access. Sincerely, Jordan Lin"
)

DISTINCT_REWRITTEN_APPEAL = (
    "Dear Support Reviewers, please reconsider the suspension placed on my everyday "
    "Google profile on November 18, 2026. This mailbox belongs solely to me and was "
    "registered by hand on my personal smartphone for reading documentation, syncing "
    "bookmarks, storing coursework documents, and managing personal appointments. No "
    "automated utility, mass-signup program, or promotional mailing activity has ever "
    "touched this profile. I would gladly complete phone ownership confirmation or "
    "other verification steps requested by your team. Immediately after reinstatement, "
    "I plan to enroll an authenticator application alongside a Passkey and keep backup "
    "recovery codes safely offline. I appreciate your careful review of this request "
    "and hope to resume normal use soon. Best regards, Morgan Wu"
)

ALLOWED_EMAIL_DOMAINS = {"example.com", "example.org", "example.net", "example.invalid"}
ALLOWED_EXACT_EMAILS = {"wscffaa" + "@" + "users.noreply.github.com"}
RFC5737_NETWORKS = (
    ipaddress.ip_network("192.0.2.0/24"),
    ipaddress.ip_network("198.51.100.0/24"),
    ipaddress.ip_network("203.0.113.0/24"),
)

SCAN_EMAIL_RE = re.compile(
    r"(?<![A-Za-z0-9._%+-])([A-Za-z0-9._%+-]+)@([A-Za-z0-9.-]+\.[A-Za-z]{2,})(?![A-Za-z0-9])"
)
SCAN_HOME_PATH_RE = re.compile(
    r"(?:(?<![A-Za-z0-9_])/(?:Users|home)/[A-Za-z0-9._-]+|C:\\Users\\[A-Za-z0-9._-]+)"
)
SCAN_IPV4_RE = re.compile(r"(?<![0-9.])(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})(?![0-9.])")


def _is_allowed_ipv4(ip_str: str) -> bool:
    try:
        addr = ipaddress.IPv4Address(ip_str)
    except ValueError:
        return True  # Not a valid IPv4 address (e.g., version tuple 1.2.3.400)
    if addr == ipaddress.IPv4Address("127.0.0.1"):
        return True
    return any(addr in net for net in RFC5737_NETWORKS)


def scan_directory_for_privacy_violations(root: Path) -> list[str]:
    """Scan text files under root for non-RFC-2606 emails, home paths, and non-doc IPv4s."""
    skip_dirs = {".git", "node_modules", "tmp"}
    binary_suffixes = {".png", ".gif", ".ico", ".jpg", ".jpeg", ".webp", ".pdf", ".woff2"}
    expected_text_suffixes = {".md", ".yml", ".yaml", ".json", ".py", ".sh", ".svg"}
    expected_text_names = {"LICENSE", ".gitignore"}
    violations: list[str] = []

    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if any(part in skip_dirs for part in rel.parts) or not path.is_file():
            continue
        if path.suffix.lower() in binary_suffixes:
            continue
        try:
            content = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            if path.suffix.lower() in expected_text_suffixes or path.name in expected_text_names:
                violations.append(f"{rel}: invalid UTF-8 in expected text file")
            continue

        for local, domain in SCAN_EMAIL_RE.findall(content):
            full_email = f"{local}@{domain}".lower()
            domain_l = domain.lower()
            if full_email in ALLOWED_EXACT_EMAILS:
                continue
            if domain_l in ALLOWED_EMAIL_DOMAINS or any(
                domain_l.endswith("." + d) for d in ALLOWED_EMAIL_DOMAINS
            ):
                continue
            violations.append(f"{rel}: disallowed email domain ({domain_l})")

        if SCAN_HOME_PATH_RE.search(content):
            violations.append(f"{rel}: local home directory path detected")

        for ip_str in SCAN_IPV4_RE.findall(content):
            if not _is_allowed_ipv4(ip_str):
                violations.append(f"{rel}: non-documentation IPv4 literal detected")

    return violations


def _run_linter(
    args: list[str],
    *,
    stdin_text: str | None = None,
) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        input=stdin_text,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )


def _run_linter_bytes(
    args: list[str],
    *,
    stdin_bytes: bytes,
) -> subprocess.CompletedProcess[bytes]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return subprocess.run(
        [sys.executable, str(SCRIPT_PATH), *args],
        input=stdin_bytes,
        capture_output=True,
        env=env,
        check=False,
    )


class TestCheckAppealText(unittest.TestCase):
    def test_happy_path_clean_appeal_passes_json(self) -> None:
        self.assertGreaterEqual(len(CLEAN_APPEAL_780), 750)
        self.assertLessEqual(len(CLEAN_APPEAL_780), 900)
        res = _run_linter(["--text", CLEAN_APPEAL_780, "--json"])
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["schemaVersion"], 1)
        self.assertEqual(data["overall"], "PASS")
        self.assertEqual(data["charCount"], len(CLEAN_APPEAL_780))
        self.assertTrue(all(c["status"] == "PASS" for c in data["checks"]))

    def test_stdin_input_works(self) -> None:
        res = _run_linter(["--file", "-", "--json"], stdin_text=CLEAN_APPEAL_780)
        self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["overall"], "PASS")

    def test_strict_utf8_decode_on_implicit_stdin_and_dash_file(self) -> None:
        for args in ([], ["--file", "-"]):
            res = _run_linter_bytes(args, stdin_bytes=b"\xff")
            self.assertEqual(res.returncode, 2, msg=f"args={args}")
            self.assertIn(b"error: invalid UTF-8 in stdin input", res.stderr)

    def test_crlf_and_lf_normalize_identically_at_1000_char_limit(self) -> None:
        lf_bytes = ("a" * 499 + "\n" + "b" * 500).encode("utf-8")
        crlf_bytes = ("a" * 499 + "\r\n" + "b" * 500).encode("utf-8")
        self.assertEqual(len(lf_bytes), 1000)
        self.assertEqual(len(crlf_bytes), 1001)

        with tempfile.TemporaryDirectory() as tmpdir_str:
            tmpdir = Path(tmpdir_str)
            for label, payload in (("lf", lf_bytes), ("crlf", crlf_bytes)):
                draft_file = tmpdir / f"draft-{label}.txt"
                draft_file.write_bytes(payload)

                res_file = _run_linter(["--file", str(draft_file), "--json"])
                self.assertEqual(res_file.returncode, 0, msg=f"--file {label}: {res_file.stdout}")
                self.assertEqual(json.loads(res_file.stdout)["charCount"], 1000)

                res_stdin = _run_linter_bytes(["--file", "-", "--json"], stdin_bytes=payload)
                self.assertEqual(res_stdin.returncode, 0, msg=f"--file - {label}: {res_stdin.stdout!r}")
                self.assertEqual(json.loads(res_stdin.stdout.decode("utf-8"))["charCount"], 1000)

    def test_length_boundaries_and_max_chars_cap(self) -> None:
        # Empty fails with exit 1
        res_empty = _run_linter(["--text", "   ", "--json"])
        self.assertEqual(res_empty.returncode, 1)
        self.assertEqual(json.loads(res_empty.stdout)["overall"], "FAIL")

        # Short (< 600) warns with exit 0
        short_text = "Hello Google team, please review my personal account manually. Sincerely, Jordan Lin."
        res_short = _run_linter(["--text", short_text, "--json"])
        self.assertEqual(res_short.returncode, 0)
        self.assertEqual(json.loads(res_short.stdout)["overall"], "WARN")

        # Exactly 1000 chars passes with WARN (> 920)
        pad_needed = 1000 - len(CLEAN_APPEAL_780)
        exact_1000 = CLEAN_APPEAL_780 + (" " + "a" * (pad_needed - 1))
        self.assertEqual(len(exact_1000), 1000)
        res_1000 = _run_linter(["--text", exact_1000, "--json"])
        self.assertEqual(res_1000.returncode, 0)
        self.assertEqual(json.loads(res_1000.stdout)["overall"], "WARN")

        # 1001 chars fails with exit 1
        over_1001 = exact_1000 + "b"
        self.assertEqual(len(over_1001), 1001)
        res_1001 = _run_linter(["--text", over_1001, "--json"])
        self.assertEqual(res_1001.returncode, 1)
        self.assertEqual(json.loads(res_1001.stdout)["overall"], "FAIL")

        # P1-4: --max-chars > 1000 exits 2 (never relax Google's 1000-char ceiling)
        res_relax = _run_linter(["--text", CLEAN_APPEAL_780, "--max-chars", "1001"])
        self.assertEqual(res_relax.returncode, 2)

        # P1-4: tighter --max-chars 800 fails 801-char appeal and passes 790-char appeal
        appeal_790 = CLEAN_APPEAL_780 + " " + "x" * (790 - len(CLEAN_APPEAL_780) - 1)
        self.assertEqual(len(appeal_790), 790)
        res_790 = _run_linter(["--text", appeal_790, "--max-chars", "800", "--json"])
        self.assertEqual(res_790.returncode, 0)
        self.assertEqual(json.loads(res_790.stdout)["overall"], "PASS")

        appeal_801 = appeal_790 + " " + "y" * 10
        self.assertEqual(len(appeal_801), 801)
        res_801 = _run_linter(["--text", appeal_801, "--max-chars", "800", "--json"])
        self.assertEqual(res_801.returncode, 1)
        self.assertEqual(json.loads(res_801.stdout)["overall"], "FAIL")

    def test_forbidden_network_vocab_nfkc_cjk_adjacent_and_hyphens(self) -> None:
        # Innocent word 'approximate' must NOT false-positive on 'proxy'
        innocent = CLEAN_APPEAL_780.replace("routine email", "approximate email")
        res_ok = _run_linter(["--text", innocent, "--json"])
        self.assertEqual(res_ok.returncode, 0)
        self.assertEqual(json.loads(res_ok.stdout)["overall"], "PASS")

        # Case-insensitive, CJK-adjacent, fullwidth NFKC, and hyphenated terms fail exit 1
        for bad_sample in ("VPN", "Proxy", "Clash Party", "clash-party", "tunnel", "节点", "中文VPN测试", "ＶＰＮ"):
            bad_text = CLEAN_APPEAL_780 + f" Mentioning {bad_sample} here."
            res_bad = _run_linter(["--text", bad_text, "--json"])
            self.assertEqual(res_bad.returncode, 1, msg=f"Expected FAIL for {bad_sample}")
            data = json.loads(res_bad.stdout)
            net_check = next(c for c in data["checks"] if c["id"] == "network_proxy_vocab")
            self.assertEqual(net_check["status"], "FAIL")

    def test_coppa_age_risk_including_hyphenated_and_family_link_opt_in(self) -> None:
        for phrase in ("for my child", "for-my-child"):
            coppa_text = CLEAN_APPEAL_780.replace(
                "my personal Google account",
                f"an account created {phrase}",
            )
            res_fail = _run_linter(["--text", coppa_text, "--json"])
            self.assertEqual(res_fail.returncode, 1, msg=f"Expected FAIL for {phrase}")
            data_fail = json.loads(res_fail.stdout)
            coppa_check = next(c for c in data_fail["checks"] if c["id"] == "coppa_age_risk")
            self.assertEqual(coppa_check["status"], "FAIL")
            self.assertIn("for my child", coppa_check["matched"])

            res_ok = _run_linter(["--text", coppa_text, "--family-link", "--json"])
            self.assertEqual(res_ok.returncode, 0)
            data_ok = json.loads(res_ok.stdout)
            self.assertEqual(data_ok["overall"], "PASS")

    def test_unreplaced_placeholder_fails(self) -> None:
        placeholder_text = CLEAN_APPEAL_780.replace("Jordan Lin", "<YOUR_NAME>")
        res = _run_linter(["--text", placeholder_text, "--json"])
        self.assertEqual(res.returncode, 1)
        data = json.loads(res.stdout)
        ph_check = next(c for c in data["checks"] if c["id"] == "unreplaced_placeholder")
        self.assertEqual(ph_check["status"], "FAIL")
        self.assertIn("<YOUR_NAME>", ph_check["matched"])

    def test_embedded_email_warns_without_echoing_raw_email(self) -> None:
        secret_email = "private-contact-99@example.org"
        with_email = CLEAN_APPEAL_780.replace(
            "Sincerely, Jordan Lin",
            f"Reach me at {secret_email}. Sincerely, Jordan Lin",
        )
        for extra_flags in (["--json"], []):
            res = _run_linter(["--text", with_email, *extra_flags])
            self.assertEqual(res.returncode, 0)
            self.assertNotIn(secret_email, res.stdout)
            self.assertNotIn(secret_email, res.stderr)
            if "--json" in extra_flags:
                data = json.loads(res.stdout)
                self.assertEqual(data["overall"], "WARN")
                email_check = next(c for c in data["checks"] if c["id"] == "embedded_email")
                self.assertEqual(email_check["status"], "WARN")
                self.assertEqual(email_check["count"], 1)

    def test_zero_raw_identifier_echo_across_compare_errors_and_cli(self) -> None:
        synthetic_id = "synthetic-contact" + "@example.org"
        with tempfile.TemporaryDirectory() as tmpdir:
            prior_file = Path(tmpdir) / f"appeal-{synthetic_id}.txt"
            prior_file.write_text(CLEAN_APPEAL_780, encoding="utf-8")

            # 1. --compare filename must never echo in stdout, stderr, or --json
            for flags in (["--json"], []):
                res_cmp = _run_linter(
                    ["--text", DISTINCT_REWRITTEN_APPEAL, "--compare", str(prior_file), *flags]
                )
                self.assertEqual(res_cmp.returncode, 0)
                self.assertNotIn(synthetic_id, res_cmp.stdout)
                self.assertNotIn(synthetic_id, res_cmp.stderr)
                if "--json" in flags:
                    data = json.loads(res_cmp.stdout)
                    self.assertEqual(data["similarities"][0]["file"], "compare#1")
                else:
                    self.assertIn("compare#1", res_cmp.stdout)

            # 2. Missing --file path must not echo synthetic identifier
            missing_path = str(Path(tmpdir) / f"missing-{synthetic_id}.txt")
            res_missing = _run_linter(["--file", missing_path])
            self.assertEqual(res_missing.returncode, 2)
            self.assertNotIn(synthetic_id, res_missing.stdout)
            self.assertNotIn(synthetic_id, res_missing.stderr)

            # 3. Unknown flag carrying synthetic identifier must not echo
            res_unknown = _run_linter([f"--unknown-{synthetic_id}"])
            self.assertEqual(res_unknown.returncode, 2)
            self.assertNotIn(synthetic_id, res_unknown.stdout)
            self.assertNotIn(synthetic_id, res_unknown.stderr)

            # 4. Invalid --min-chars value carrying synthetic identifier must not echo
            res_bad_int = _run_linter(["--text", CLEAN_APPEAL_780, "--min-chars", synthetic_id])
            self.assertEqual(res_bad_int.returncode, 2)
            self.assertNotIn(synthetic_id, res_bad_int.stdout)
            self.assertNotIn(synthetic_id, res_bad_int.stderr)

            # 5. Invalid UTF-8 in --compare file must not echo path or bytes
            bad_utf8 = Path(tmpdir) / f"bad-{synthetic_id}.txt"
            bad_utf8.write_bytes(b"\xff\xfe")
            res_bad_utf8 = _run_linter(["--text", CLEAN_APPEAL_780, "--compare", str(bad_utf8)])
            self.assertEqual(res_bad_utf8.returncode, 2)
            self.assertNotIn(synthetic_id, res_bad_utf8.stdout)
            self.assertNotIn(synthetic_id, res_bad_utf8.stderr)
            self.assertIn("error: invalid UTF-8 in --compare #1", res_bad_utf8.stderr)

    def test_multi_appeal_compare_similarity_and_non_comparable_blank(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            prior_file = Path(tmpdir) / "appeal-account-1.txt"
            prior_file.write_text(CLEAN_APPEAL_780, encoding="utf-8")

            # Near-duplicate fails exit 1 and reports opaque compare#1 label
            near_dup = CLEAN_APPEAL_780.replace("November 12, 2026", "November 13, 2026")
            res_dup = _run_linter(
                ["--text", near_dup, "--compare", str(prior_file), "--json"]
            )
            self.assertEqual(res_dup.returncode, 1)
            data_dup = json.loads(res_dup.stdout)
            self.assertEqual(data_dup["overall"], "FAIL")
            self.assertEqual(len(data_dup["similarities"]), 1)
            self.assertEqual(data_dup["similarities"][0]["file"], "compare#1")
            self.assertEqual(data_dup["similarities"][0]["status"], "FAIL")
            self.assertNotIn("Hello Google Accounts Team", res_dup.stdout)

            # Genuinely rewritten distinct appeal passes exit 0
            res_distinct = _run_linter(
                ["--text", DISTINCT_REWRITTEN_APPEAL, "--compare", str(prior_file), "--json"]
            )
            self.assertEqual(res_distinct.returncode, 0, msg=res_distinct.stdout)
            data_distinct = json.loads(res_distinct.stdout)
            self.assertEqual(data_distinct["overall"], "PASS")
            self.assertEqual(data_distinct["similarities"][0]["status"], "PASS")

            # P2-3: whitespace-only --compare file must FAIL (never PASS 0.0)
            blank_file = Path(tmpdir) / "blank-prior.txt"
            blank_file.write_text("   \n\t  ", encoding="utf-8")
            res_blank = _run_linter(
                ["--text", CLEAN_APPEAL_780, "--compare", str(blank_file), "--json"]
            )
            self.assertEqual(res_blank.returncode, 1)
            data_blank = json.loads(res_blank.stdout)
            self.assertEqual(data_blank["overall"], "FAIL")
            self.assertEqual(data_blank["similarities"][0]["status"], "FAIL")
            self.assertEqual(data_blank["similarities"][0]["reason"], "non_comparable")

    def test_invalid_cli_and_missing_files_exit_2(self) -> None:
        res_missing = _run_linter(["--file", "/nonexistent/path/draft.txt"])
        self.assertEqual(res_missing.returncode, 2)

        res_bad_sim = _run_linter(["--text", CLEAN_APPEAL_780, "--max-similarity", "1.5"])
        self.assertEqual(res_bad_sim.returncode, 2)

        res_bad_compare = _run_linter(
            ["--text", CLEAN_APPEAL_780, "--compare", "/nonexistent/prior.txt"]
        )
        self.assertEqual(res_bad_compare.returncode, 2)


class TestReleaseWorkflowPublishScript(unittest.TestCase):
    """P2-6: Verify Create or verify GitHub Release step distinguishes API errors from 404."""

    @staticmethod
    def _extract_publish_step_script() -> str:
        text = RELEASE_WORKFLOW_PATH.read_text(encoding="utf-8")
        marker = "      - name: Create or verify GitHub Release\n"
        start = text.index(marker)
        section = text[start:]
        run_marker = "        run: |\n"
        run_start = section.index(run_marker) + len(run_marker)
        script_lines: list[str] = []
        for line in section[run_start:].splitlines():
            if line.startswith("          "):
                script_lines.append(line[10:])
            elif line.strip() == "":
                script_lines.append("")
            else:
                break
        return "\n".join(script_lines) + "\n"

    def test_api_error_fails_without_calling_upload_or_create(self) -> None:
        script = self._extract_publish_step_script()
        with tempfile.TemporaryDirectory() as tmpdir_str:
            tmpdir = Path(tmpdir_str)
            bin_dir = tmpdir / "bin"
            bin_dir.mkdir()
            log_file = tmpdir / "gh.log"
            (tmpdir / "SHA256SUMS.txt").write_text("abc  SKILL.md\n", encoding="utf-8")

            mock_gh = bin_dir / "gh"
            mock_gh.write_text(
                "#!/usr/bin/env bash\n"
                f'echo "$*" >> "{log_file}"\n'
                'if [[ "$1 $2" == "release view" ]]; then\n'
                '  echo "HTTP 500: Internal Server Error" >&2\n'
                "  exit 1\n"
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            mock_gh.chmod(mock_gh.stat().st_mode | stat.S_IEXEC)

            env = dict(os.environ)
            env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
            env["GH_TOKEN"] = "dummy-token"
            env["TAG"] = "v1.0.0"

            res = subprocess.run(
                ["bash", "-c", script],
                cwd=tmpdir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertNotEqual(res.returncode, 0, msg="API error must exit non-zero")
            calls = log_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(calls), 1, msg=f"Unexpected gh calls: {calls}")
            self.assertTrue(calls[0].startswith("release view "))
            self.assertFalse(any("upload" in c or "create" in c for c in calls))

    def test_release_not_found_404_invokes_create(self) -> None:
        script = self._extract_publish_step_script()
        with tempfile.TemporaryDirectory() as tmpdir_str:
            tmpdir = Path(tmpdir_str)
            bin_dir = tmpdir / "bin"
            bin_dir.mkdir()
            log_file = tmpdir / "gh.log"
            (tmpdir / "SHA256SUMS.txt").write_text("abc  SKILL.md\n", encoding="utf-8")

            mock_gh = bin_dir / "gh"
            mock_gh.write_text(
                "#!/usr/bin/env bash\n"
                f'echo "$*" >> "{log_file}"\n'
                'if [[ "$1 $2" == "release view" ]]; then\n'
                '  echo "release not found" >&2\n'
                "  exit 1\n"
                "fi\n"
                "exit 0\n",
                encoding="utf-8",
            )
            mock_gh.chmod(mock_gh.stat().st_mode | stat.S_IEXEC)

            env = dict(os.environ)
            env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
            env["GH_TOKEN"] = "dummy-token"
            env["TAG"] = "v1.0.0"

            res = subprocess.run(
                ["bash", "-c", script],
                cwd=tmpdir,
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(res.returncode, 0, msg=res.stdout + res.stderr)
            calls = log_file.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(calls), 2, msg=f"Unexpected gh calls: {calls}")
            self.assertTrue(calls[1].startswith("release create v1.0.0 "))

    def test_malformed_release_view_json_fails_without_writes(self) -> None:
        script = self._extract_publish_step_script()
        cases = (
            ("truncated_json", "{\n"),
            ("empty_stdout", ""),
            ("null_assets", '{"assets": null}\n'),
        )
        for case_name, stdout_payload in cases:
            with self.subTest(case=case_name), tempfile.TemporaryDirectory() as tmpdir_str:
                tmpdir = Path(tmpdir_str)
                bin_dir = tmpdir / "bin"
                bin_dir.mkdir()
                log_file = tmpdir / "gh.log"
                payload_file = tmpdir / "view-stdout.txt"
                payload_file.write_text(stdout_payload, encoding="utf-8")
                (tmpdir / "SHA256SUMS.txt").write_text("abc  SKILL.md\n", encoding="utf-8")

                mock_gh = bin_dir / "gh"
                mock_gh.write_text(
                    "#!/usr/bin/env bash\n"
                    f'echo "$*" >> "{log_file}"\n'
                    'if [[ "$1 $2" == "release view" ]]; then\n'
                    f'  cat "{payload_file}"\n'
                    "  exit 0\n"
                    "fi\n"
                    "exit 0\n",
                    encoding="utf-8",
                )
                mock_gh.chmod(mock_gh.stat().st_mode | stat.S_IEXEC)

                env = dict(os.environ)
                env["PATH"] = f"{bin_dir}:{env.get('PATH', '')}"
                env["GH_TOKEN"] = "dummy-token"
                env["TAG"] = "v1.0.0"

                res = subprocess.run(
                    ["bash", "-c", script],
                    cwd=tmpdir,
                    env=env,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertNotEqual(res.returncode, 0, msg=f"{case_name} must exit non-zero")
                calls = log_file.read_text(encoding="utf-8").splitlines()
                self.assertEqual(len(calls), 1, msg=f"{case_name}: unexpected gh calls {calls}")
                self.assertTrue(calls[0].startswith("release view "))
                self.assertFalse(any("upload" in c or "create" in c for c in calls))


class TestRepositoryHygiene(unittest.TestCase):
    def test_no_python_bytecode_in_repo(self) -> None:
        found = [
            p
            for p in REPO_ROOT.rglob("*")
            if (p.suffix == ".pyc" or p.name == "__pycache__")
            and "node_modules" not in p.parts
            and ".git" not in p.parts
        ]
        self.assertEqual(found, [], msg=f"Unexpected Python bytecode found: {found}")

    def test_structural_privacy_policy_across_all_repo_files(self) -> None:
        violations = scan_directory_for_privacy_violations(REPO_ROOT)
        self.assertEqual(violations, [], msg=f"Privacy violations found: {violations}")

    def test_structural_privacy_scanner_negative_self_test(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir_str:
            tmpdir = Path(tmpdir_str)
            bad_email = "alice" + "@" + "acme-internal.co"
            bad_ip = ".".join(("10", "24", "36", "48"))
            bad_home = "/" + "Users" + "/" + "exampleuser" + "/secret.txt"
            (tmpdir / "sample.md").write_text(
                f"Contact {bad_email} at {bad_ip} from {bad_home}\n",
                encoding="utf-8",
            )
            violations = scan_directory_for_privacy_violations(tmpdir)
            self.assertTrue(
                any("disallowed email domain" in v for v in violations),
                msg=f"Expected email violation in {violations}",
            )
            self.assertTrue(
                any("non-documentation IPv4" in v for v in violations),
                msg=f"Expected IPv4 violation in {violations}",
            )
            self.assertTrue(
                any("local home directory path" in v for v in violations),
                msg=f"Expected home path violation in {violations}",
            )

    def test_flagship_visual_assets_and_social_preview_dimensions(self) -> None:
        required_assets = [
            REPO_ROOT / ".github" / "assets" / "hero-dark.svg",
            REPO_ROOT / ".github" / "assets" / "hero-light.svg",
            REPO_ROOT / ".github" / "assets" / "workflow-dark.svg",
            REPO_ROOT / ".github" / "assets" / "workflow-light.svg",
            REPO_ROOT / ".github" / "assets" / "linter-demo.gif",
            REPO_ROOT / ".github" / "social-preview.png",
            REPO_ROOT / ".claude-plugin" / "icon.png",
        ]
        for asset in required_assets:
            self.assertTrue(asset.is_file(), msg=f"Missing required visual asset: {asset}")

        png_bytes = (REPO_ROOT / ".github" / "social-preview.png").read_bytes()
        self.assertEqual(png_bytes[:8], b"\x89PNG\r\n\x1a\n")
        width, height, bit_depth, color_type = struct.unpack(">IIBB", png_bytes[16:26])
        self.assertEqual((width, height), (1280, 640))
        self.assertEqual(bit_depth, 8)
        self.assertEqual(color_type, 2, msg="social-preview.png must be 8-bit RGB (color_type=2)")

        gif_size = (REPO_ROOT / ".github" / "assets" / "linter-demo.gif").stat().st_size
        self.assertLess(gif_size, 350 * 1024, msg=f"linter-demo.gif too large: {gif_size} bytes")


class GuideMedia(HTMLParser):
    """Keep the associations between links, badges and picture fallbacks."""

    def __init__(self, text: str) -> None:
        super().__init__()
        self.link = None
        self.images = []
        self.pictures = []
        self.picture = None
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs) -> None:
        attributes = dict(attrs)
        if tag == "a":
            self.link = attributes.get("href")
        elif tag == "picture":
            self.picture = []
        elif tag in ("source", "img") and self.picture is not None:
            self.picture.append((tag, attributes))
        elif tag == "img":
            self.images.append((self.link, attributes))

    def handle_endtag(self, tag) -> None:
        if tag == "a":
            self.link = None
        elif tag == "picture":
            self.pictures.append(self.picture)
            self.picture = None


class TestPublicGuides(unittest.TestCase):
    guides = {
        "README.md": ("English | [中文](README.zh.md)", "workflow", "en"),
        "README.zh.md": ("[English](README.md) | 中文", "workflow-zh", "zh-CN"),
    }

    def setUp(self) -> None:
        self.texts = {
            name: re.sub(r"<!--.*?-->", "", (REPO_ROOT / name).read_text(encoding="utf-8"), flags=re.S)
            for name in self.guides
        }

    def test_language_switch_and_trust_links(self) -> None:
        docs = (
            "SAFETY.md", "THIRD_PARTY_NOTICES.md", "SECURITY.md",
            "CONTRIBUTING.md", "CODE_OF_CONDUCT.md", "LICENSE",
        )
        for doc in docs:
            self.assertTrue((REPO_ROOT / doc).is_file(), doc)
            self.assertTrue((REPO_ROOT / doc).read_text(encoding="utf-8").strip(), doc)
        for name, text in self.texts.items():
            with self.subTest(guide=name):
                self.assertIn(self.guides[name][0], text.split("## ", 1)[0].splitlines())
                for doc in docs:
                    self.assertIn(f"]({doc})", text)

    def test_main_workflow_badge(self) -> None:
        project = "wscffaa/google-account-recovery"
        workflow = "test-skill.yml"
        target = f"https://github.com/{project}/actions/workflows/{workflow}?query=branch%3Amain"
        expected = f"https://img.shields.io/github/actions/workflow/status/{project}/{workflow}"
        spec = (REPO_ROOT / ".github/workflows" / workflow).read_text(encoding="utf-8")
        self.assertIn("  push:\n    branches:\n      - main\n", spec)
        self.assertIn("python3 -m unittest discover -s tests -p 'test_*.py'", spec)
        for name, text in self.texts.items():
            with self.subTest(guide=name):
                self.assertNotRegex(unquote(text), r"(?i)img\.shields\.io/badge/[^\s\"<>]*passing")
                badges = [img for link, img in GuideMedia(text).images if link == target]
                self.assertEqual(len(badges), 1)
                self.assertNotIn("srcset", badges[0])
                src = urlsplit(badges[0]["src"])
                self.assertEqual(src._replace(query="").geturl(), expected)
                self.assertEqual(parse_qs(src.query, keep_blank_values=True), {
                    "branch": ["main"], "style": ["flat-square"], "label": ["tests (main)"],
                })
                self.assertIn("main", badges[0]["alt"])

    def test_localized_pictures(self) -> None:
        for name, text in self.texts.items():
            _, workflow, lang = self.guides[name]
            with self.subTest(guide=name):
                pictures = GuideMedia(text).pictures
                self.assertEqual(len(pictures), 2)
                for picture, stem in zip(pictures, ("hero", workflow)):
                    self.assertEqual([tag for tag, _ in picture], ["source", "source", "img"])
                    dark, light, fallback = [attrs for _, attrs in picture]
                    backgrounds = []
                    for theme, source in (("dark", dark), ("light", light)):
                        path = f".github/assets/{stem}-{theme}.svg"
                        self.assertEqual(source["media"], f"(prefers-color-scheme: {theme})")
                        self.assertEqual(source["srcset"], path)
                        self.assertTrue((REPO_ROOT / path).is_file(), path)
                        if stem == workflow:
                            backgrounds.append(self.check_diagram(REPO_ROOT / path, lang))
                    if stem == workflow:
                        self.assertNotEqual(backgrounds[0], backgrounds[1], "Expected distinct card colors")
                    self.assertNotIn("srcset", fallback)
                    self.assertEqual(fallback["src"], light["srcset"])
                    self.assertTrue(fallback["alt"].strip())

    def check_diagram(self, path: Path, lang: str) -> str:
        svg = path.read_text(encoding="utf-8")
        self.assertNotRegex(svg, r"(?i)<!DOCTYPE|<!ENTITY|<\?|url\s*\(")
        root = ET.fromstring(svg)
        ns = "{http://www.w3.org/2000/svg}"
        self.assertEqual(root.tag, ns + "svg")
        self.assertEqual(root.get("{http://www.w3.org/XML/1998/namespace}lang"), lang)
        self.assertEqual(root.get("role"), "img")
        for tag in ("title", "desc"):
            self.assertIn(tag, root.get("aria-labelledby", "").split())
            self.assertTrue(root.findtext(f"{ns}{tag}[@id='{tag}']", "").strip())
        allowed = {ns + tag for tag in ("svg", "title", "desc", "rect", "path", "g", "circle", "text")}
        for element in root.iter():
            self.assertIn(element.tag, allowed)
            for attr in element.attrib:
                self.assertNotRegex(attr, r"(?i)(?:^|\})(?:on\w*|href|style)$")
        labels = " ".join(node.text or "" for node in root.iter(ns + "text"))
        self.assertIn("check_appeal_text.py", labels)
        self.assertIn("本人复核" if lang == "zh-CN" else "Your review", labels)
        return root.find(ns + "rect").attrib["fill"].lower()

    def test_offline_copy_prompts(self) -> None:
        sample = "This is a fictional draft for a local check."
        command = (
            f"printf '%s' '{sample}' |\n"
            "  python3 -I -S -B skills/google-account-recovery/scripts/check_appeal_text.py --file - --json"
        )
        for name, text in self.texts.items():
            with self.subTest(guide=name):
                section = text.partition("\n## Copy-to-Agent\n")[2].partition("\n## ")[0]
                blocks = re.findall(r"^```text\n(.+?)\n```$", section, re.M | re.S)
                self.assertEqual(len(blocks), 1)
                self.assertIn("SAFETY.md", blocks[0])
                self.assertIn(command, blocks[0])
                limits = ("禁止安装、联网", "登录", "凭据", "绕过验证或提交任何内容") if name == "README.zh.md" else (
                    "Do not install", "sign in", "credentials", "bypass checks or submit anything",
                )
                for limit in limits:
                    self.assertIn(limit, blocks[0])
                self.assertIn(f"```sh\n{command}\n```", text)
        # Exercise only trusted arguments. Never execute shell code copied out of a README.
        result = _run_linter(["--file", "-", "--json"], stdin_text=sample)
        self.assertEqual(result.returncode, 0)
        report = json.loads(result.stdout)
        self.assertEqual((report["overall"], report["charCount"]), ("WARN", len(sample)))
        self.assertEqual([c["id"] for c in report["checks"] if c["status"] == "WARN"], ["length"])

    def test_asset_notices_and_reporting(self) -> None:
        notices = (REPO_ROOT / "THIRD_PARTY_NOTICES.md").read_text(encoding="utf-8")
        for asset in (".claude-plugin/icon.png", ".github/social-preview.png", ".github/assets/linter-demo.gif"):
            self.assertIn(f"]({asset})", notices)
        conduct = (REPO_ROOT / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
        self.assertIn("https://github.com/wscffaa)", conduct)
        self.assertIn("/reporting-abuse-or-spam)", conduct)
        self.assertNotIn("/security/advisories", conduct)
        self.assertIn("](LICENSE)", notices)
        self.assertIn("remain unverified", notices)
        security = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
        self.assertIn("If **Report a vulnerability** is available", security)
        self.assertNotIn("72 hours", security)
        self.assertIn("SECURITY.md", (REPO_ROOT / "CONTRIBUTING.md").read_text(encoding="utf-8"))
        self.assertIn("MIT License", (REPO_ROOT / "LICENSE").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
