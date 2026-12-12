"""Tests for the offline scanner and the skill package. Standard library only.

    python3 -m unittest discover -s tests -v
"""
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "unslop-growth-marketing")
SCAN = os.path.join(SKILL, "scripts", "slop_scan.py")
FX = os.path.join(ROOT, "tests", "fixtures")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def scan(*args, stdin=None):
    p = subprocess.run([sys.executable, "-I", SCAN, *args, "--format", "json"], input=stdin,
                       capture_output=True, text=True, timeout=60)
    data = json.loads(p.stdout) if p.stdout.strip().startswith("{") else None
    return p.returncode, data, p.stderr


def rules(data):
    return {f["rule"] for f in data["findings"]}


class ScannerText(unittest.TestCase):
    def test_slop_is_heavy(self):
        code, d, _ = scan(os.path.join(FX, "meta_slop.txt"), "--channel", "meta-ad")
        self.assertEqual(code, 0)
        self.assertGreaterEqual(d["score"], 61)
        self.assertEqual(d["band"], "Heavy slop")
        for r in ("U6", "L1", "N1", "S1", "S2", "O2", "U3", "L2c"):
            self.assertIn(r, rules(d), r)

    def test_clean_is_clean(self):
        code, d, _ = scan(os.path.join(FX, "meta_clean.txt"), "--channel", "meta-ad")
        self.assertEqual(code, 0)
        self.assertLessEqual(d["score"], 15)
        self.assertEqual(d["risk_flags"], 0)

    def test_stdin(self):
        code, d, _ = scan("-", stdin="Certainly! Here's a revised version. Unlock seamless growth today.")
        self.assertEqual(code, 0)
        self.assertIn("N4", rules(d))

    def test_compare_flags_new_numbers(self):
        with tempfile.TemporaryDirectory() as t:
            fixed = os.path.join(t, "fixed.txt")
            open(fixed, "w").write("Cut reporting time by 72% for 4,000 teams.")
            code, d, _ = scan(os.path.join(FX, "meta_slop.txt"), "--compare", fixed)
        self.assertEqual(code, 0)
        self.assertIn("72%", d["compare"]["new_numbers"])
        self.assertIn("4000", d["compare"]["new_numbers"])

    def test_injection_reported(self):
        code, d, _ = scan(os.path.join(FX, "inject.txt"))
        self.assertIn("X1", rules(d))
        code, d, _ = scan(os.path.join(FX, "email.html"), "--channel", "email")
        self.assertTrue(any(f["rule"] == "X1" and "comment" in f["location"] for f in d["findings"]))

    def test_non_english_note(self):
        code, d, _ = scan(os.path.join(FX, "fr.txt"))
        self.assertTrue(any("English" in n for n in d["notes"]))


class ScannerChannels(unittest.TestCase):
    def test_google_hard_limits(self):
        code, d, _ = scan(os.path.join(FX, "google.json"), "--channel", "google-ad")
        p1 = [f for f in d["findings"] if f["rule"] == "P1"]
        self.assertEqual(len(p1), 3)
        self.assertTrue(all(f["severity"] == 3 for f in p1))

    def test_push_limits_and_cta(self):
        code, d, _ = scan(os.path.join(FX, "push.csv"), "--channel", "push")
        self.assertIn("P1", rules(d))
        self.assertIn("S3", rules(d))
        self.assertFalse(any("row 3" in f["location"] for f in d["findings"]), "clean row flagged")

    def test_sms_segments_and_optout(self):
        code, d, _ = scan(os.path.join(FX, "sms.txt"), "--channel", "sms")
        self.assertIn("P3", rules(d))
        self.assertIn("P4", rules(d))

    def test_markdown_in_ads(self):
        code, d, _ = scan("-", "--channel", "meta-ad", stdin="**Free shipping** on every order this week.")
        self.assertIn("L6", rules(d))


class ScannerExamples(unittest.TestCase):
    """The README scenarios: every 'before' is heavy slop, every 'after' is clean with no new numbers."""
    CASES = [
        ("01-meta-ad-creative-skincare", "before.txt", "after.txt", "meta-ad"),
        ("02-b2b-saas-landing-page-email", "before.html", "after.html", "landing-page"),
        ("02-b2b-saas-landing-page-email", "email-before.txt", "email-after.txt", "email"),
        ("03-fintech-app-push-dashboard", "push-before.csv", "push-after.csv", "push"),
        ("03-fintech-app-push-dashboard", "dashboard-before.xlsx", "dashboard-after.xlsx", "sheet"),
    ]

    def test_examples(self):
        for folder, before, after, channel in self.CASES:
            d = os.path.join(ROOT, "examples", folder)
            code, data, err = scan(os.path.join(d, before), "--channel", channel, "--compare",
                                   os.path.join(d, after), "--facts", os.path.join(d, "facts.txt") if os.path.exists(os.path.join(d, "facts.txt")) else os.path.join(d, after))
            self.assertEqual(code, 0, err)
            self.assertGreaterEqual(data["score"], 61, (folder, before))
            self.assertLessEqual(data["compare"]["fixed_score"], 15, (folder, after))
            self.assertEqual(data["compare"]["fixed_risk_flags"], 0, (folder, after))
            self.assertEqual(data["compare"]["new_numbers"], [], (folder, after))

    def test_merge_tags(self):
        code, d, _ = scan("-", "--channel", "email", stdin="Subject: Hi {{first_name}}\nHello {{name|there}}, your order shipped.")
        tags = [f for f in d["findings"] if f["rule"] == "U5b"]
        self.assertEqual(len(tags), 1)
        code, d, _ = scan("-", "--channel", "meta-ad", stdin="Get 20% off, {{first_name}}.")
        self.assertIn("U5", rules(d))

    def test_number_one_claim(self):
        code, d, _ = scan("-", stdin="The #1 serum for dull skin.")
        self.assertIn("U1", rules(d))


class ScannerOffice(unittest.TestCase):
    def test_xlsx_errors_totals_insights(self):
        code, d, _ = scan(os.path.join(FX, "dashboard.xlsx"))
        self.assertEqual(code, 0)
        locs = {f["location"] for f in d["findings"]}
        self.assertIn("Paid Social!D6", locs)          # #DIV/0!
        self.assertIn("Paid Social!B5", locs)          # total 31000 vs 30000
        self.assertNotIn("Paid Social!C5", locs)       # 1140 is correct
        self.assertIn("D4", rules(d))

    def test_pptx_titles(self):
        code, d, _ = scan(os.path.join(FX, "deck.pptx"))
        titles = [f for f in d["findings"] if f["rule"] == "D3"]
        self.assertEqual(len(titles), 4)

    def test_docx(self):
        code, d, _ = scan(os.path.join(FX, "brief.docx"))
        self.assertIn("N3", rules(d))
        self.assertIn("L4", rules(d))


class ScannerSafety(unittest.TestCase):
    def assertRefused(self, path, words):
        code, d, _ = scan(path)
        self.assertEqual(code, 2)
        self.assertIn("error", d)
        self.assertRegex(d["error"].lower(), words)

    def test_empty(self):
        self.assertRefused(os.path.join(FX, "empty.txt"), "empty")

    def test_fake_office(self):
        self.assertRefused(os.path.join(FX, "fake.xlsx"), "damaged")

    def test_password_or_legacy(self):
        self.assertRefused(os.path.join(FX, "old.xls"), "password")

    def test_xxe_refused(self):
        self.assertRefused(os.path.join(FX, "xxe.docx"), "unsafe xml")

    def test_zip_bomb_refused(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "bomb.xlsx")
            with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("xl/workbook.xml", b"0" * (70 * 1024 * 1024))
            self.assertRefused(p, "unsafe size")

    def test_missing_and_folder(self):
        self.assertRefused(os.path.join(FX, "nope.txt"), "not found")
        self.assertRefused(FX, "folder")

    def test_pdf_and_image_redirected(self):
        with tempfile.TemporaryDirectory() as t:
            pdf = os.path.join(t, "a.pdf"); open(pdf, "wb").write(b"%PDF-1.7\n")
            png = os.path.join(t, "a.png"); open(png, "wb").write(b"\x89PNG\r\n\x1a\n" + b"0" * 20)
            self.assertRefused(pdf, "standard input")
            self.assertRefused(png, "overlay text")

    def test_bad_args(self):
        p = subprocess.run([sys.executable, "-I", SCAN, "x", "--channel", "nope"], capture_output=True, text=True)
        self.assertEqual(p.returncode, 3)

    def test_no_network_or_writes(self):
        src = read(SCAN)
        for banned in ("import socket", "urllib", "http.client", "requests", "subprocess", "open(path, \"w"):
            self.assertNotIn(banned, src)
        self.assertIsNone(re.search(r"open\([^)]*['\"][wa]b?['\"]", src), "scanner must not write files")


class SkillPackage(unittest.TestCase):
    def test_frontmatter(self):
        text = read(os.path.join(SKILL, "SKILL.md"))
        m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        self.assertTrue(m)
        fm = m.group(1)
        name = re.search(r"^name:\s*(\S+)$", fm, re.M).group(1)
        desc = re.search(r"^description:\s*(.+)$", fm, re.M).group(1)
        self.assertEqual(name, os.path.basename(SKILL))
        self.assertRegex(name, r"^[a-z0-9]+(-[a-z0-9]+)*$")
        self.assertLessEqual(len(name), 64)
        self.assertLessEqual(len(desc), 1024)
        self.assertNotIn("<", desc)
        self.assertLess(len(text.splitlines()), 500)

    def test_referenced_files_exist(self):
        text = read(os.path.join(SKILL, "SKILL.md"))
        for ref in set(re.findall(r"`((?:references|scripts)/[\w.-]+)`", text)):
            self.assertTrue(os.path.exists(os.path.join(SKILL, ref)), ref)

    def test_size_lightweight(self):
        total = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(SKILL) for f in fs)
        self.assertLess(total, 200 * 1024)

    def test_plugin_manifests(self):
        pj = json.loads(read(os.path.join(ROOT, ".claude-plugin", "plugin.json")))
        mj = json.loads(read(os.path.join(ROOT, ".claude-plugin", "marketplace.json")))
        self.assertEqual(pj["name"], "unslop-growth-marketing")
        self.assertEqual(mj["plugins"][0]["name"], pj["name"])
        self.assertTrue(mj["plugins"][0]["source"].startswith("./"))


if __name__ == "__main__":
    unittest.main()
