"""Guards the skill text and packaging: frontmatter, house style (British spelling, no em
dashes, author shown as Hyder), honest-claims wording, referenced files exist, versions agree,
the release zip and no secret-like strings anywhere in the repo."""
import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(ROOT, "skills", "virality")


def read(*parts):
    with open(os.path.join(*parts), encoding="utf-8") as fh:
        return fh.read()


def text_files():
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    if not out:  # not a git checkout (for example the unzipped release)
        for dp, dn, fn in os.walk(ROOT):
            dn[:] = [d for d in dn if d not in (".git", "__pycache__", "dist")]
            out += [os.path.relpath(os.path.join(dp, f), ROOT) for f in fn]
    return [r for r in out if os.path.isfile(os.path.join(ROOT, r)) and not r.endswith((".png", ".zip", ".pyc"))]


def frontmatter(text):
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    assert m, "no frontmatter"
    return m.group(1)


class SkillFile(unittest.TestCase):
    def setUp(self):
        self.text = read(SKILL, "SKILL.md")
        self.fm = frontmatter(self.text)

    def test_frontmatter_name_and_description(self):
        self.assertRegex(self.fm, r"(?m)^name: virality$")
        desc = re.search(r"(?m)^description: (.+)$", self.fm).group(1)
        self.assertLessEqual(len(desc), 1024)
        for phrase in ("go viral", "Use when"):
            self.assertIn(phrase, desc)

    def test_author_is_hyder(self):
        self.assertRegex(self.fm, r"(?m)^\s+author: Hyder$")

    def test_skill_size(self):
        self.assertLess(len(self.text.splitlines()), 500)

    def test_required_behaviours(self):
        low = self.text.lower()
        for phrase in ("not an oracle", "mechanism check", "reason to share", "payoff for the sharer",
                       "confidence", "never give high without measured early signals", "label illustrations",
                       "changes beat verdicts", "prediction-ceiling caveat", "scripts/virality_score.py",
                       "cheapest real test", "lead with the answer"):
            self.assertIn(phrase, low, phrase)

    def test_referenced_files_exist(self):
        for rel in re.findall(r"`((?:references|scripts|templates|examples)/[^`\s]+)`", self.text):
            if rel.endswith("/"):
                rel = rel.rstrip("/")
            self.assertTrue(os.path.exists(os.path.join(SKILL, rel)), rel)


class HouseStyle(unittest.TestCase):
    US_TO_UK = {
        r"\bbehavior": "behaviour", r"\bcolor\b": "colour", r"\borganiz": "organis",
        r"\bfavor": "favour", r"\banalyz": "analys", r"\bprioritiz": "prioritis", r"\bcenter\b": "centre",
        r"\boptimiz": "optimis", r"\brecogniz": "recognis", r"\bnormaliz": "normalis", r"\blicense\b(?!:)": "licence",
    }

    def test_no_em_or_en_dashes(self):
        for rel in text_files():
            body = read(ROOT, rel)
            self.assertNotIn("\u2014", body, rel)
            self.assertNotIn("\u2013", body, rel)

    def test_author_never_full_name(self):
        for rel in text_files():
            self.assertNotIn("moha" + "mmed", read(ROOT, rel).lower(), rel)

    def test_british_spelling_in_prose(self):
        for rel in text_files():
            if not rel.endswith(".md") or rel.startswith("calibration/cases"):
                continue
            body = read(ROOT, rel)
            body = re.sub(r"https?://\S+", "", body)
            body = re.sub(r"`[^`]*`", "", body)
            body = re.sub(r"<[^>]+>", "", body)  # HTML attributes such as align="center"
            body = re.sub(r"\(see LICENSE\.txt\)|LICENSE(\.txt)?", "", body)
            for pat, uk in self.US_TO_UK.items():
                m = re.search(pat, body)  # lower case only, so proper nouns (Color, the app) pass
                self.assertIsNone(m, "%s: use %s (%s)" % (rel, uk, m.group(0) if m else ""))

    def test_no_hype_promises(self):
        for rel in ("README.md", "skills/virality/SKILL.md", "AGENTS.md"):
            body = read(ROOT, rel).lower()
            for bad in ("guaranteed to go viral", "will make you go viral", "100% accurate"):
                self.assertNotIn(bad, body, rel)

    def test_caveat_in_readme_and_template(self):
        self.assertIn("not an oracle", read(ROOT, "README.md").lower())
        self.assertIn("not a forecast", read(SKILL, "templates", "report.md").lower())

    def test_no_secret_like_strings(self):
        pat = re.compile(r"((sk|pk|rk)_(live|test)_[A-Za-z0-9]{4,}|sk-[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}|gh[pousr]_[A-Za-z0-9]{20,}|xox[abpr]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)")
        for rel in text_files():
            m = pat.search(read(ROOT, rel))
            self.assertIsNone(m, "%s: %s" % (rel, m.group(0)[:8] if m else ""))


class Research(unittest.TestCase):
    def test_core_sources_cited(self):
        body = read(SKILL, "references", "research.md")
        for src in ("10.1509/jmr.10.0353", "jonahberger.com", "heathbrothers.com", "forentrepreneurs.com",
                    "10.1287/mnsc.2015.2158", "10.1145/2229012.2229058", "arxiv.org/abs/1403.4608",
                    "10.1126/science.1121066", "arxiv.org/abs/1602.01013", "srep02522", "spectrum.ieee.org",
                    "Reed%27s_law", "nfx.com", "support.google.com/trends", "explodingtopics.com",
                    "10.1126/science.aap9559"):
            self.assertIn(src, body, src)

    def test_folklore_table_present(self):
        body = read(SKILL, "references", "research.md").lower()
        self.assertIn("what is predictive and what is folklore", body)
        self.assertIn("honest ceiling", body)


class Packaging(unittest.TestCase):
    def test_versions_agree(self):
        plugin = json.loads(read(ROOT, ".claude-plugin", "plugin.json"))
        sys.path.insert(0, os.path.join(SKILL, "scripts"))
        import virality_score as vs
        fm = frontmatter(read(SKILL, "SKILL.md"))
        self.assertEqual(plugin["version"], vs.VERSION)
        self.assertIn('version: "%s"' % vs.VERSION, fm)

    def test_plugin_and_marketplace(self):
        plugin = json.loads(read(ROOT, ".claude-plugin", "plugin.json"))
        market = json.loads(read(ROOT, ".claude-plugin", "marketplace.json"))
        self.assertEqual(plugin["name"], "virality")
        self.assertEqual(plugin["author"]["name"], "Hyder")
        self.assertEqual(plugin["license"], "MIT")
        self.assertEqual(market["owner"]["name"], "Hyder")
        self.assertEqual(market["plugins"][0]["name"], "virality")
        self.assertEqual(market["plugins"][0]["source"], "./")

    def test_licence_files(self):
        for p in ((ROOT, "LICENSE"), (SKILL, "LICENSE.txt")):
            body = read(*p)
            self.assertIn("MIT License", body)
            self.assertIn("Copyright (c) 2026 Hyder", body)

    def test_cursor_rule_matches_agents(self):
        mdc = read(ROOT, ".cursor", "rules", "virality.mdc")
        self.assertIn(read(ROOT, "AGENTS.md"), mdc)

    def test_zip_builds_with_skill_md_at_root_folder(self):
        build = os.path.join(ROOT, "tools", "build.py")
        if not os.path.exists(build):
            self.skipTest("build tool not shipped in the skill zip")
        subprocess.run([sys.executable, build], check=True, capture_output=True)
        zpath = os.path.join(ROOT, "dist", "virality.zip")
        with zipfile.ZipFile(zpath) as z:
            names = z.namelist()
            self.assertIn("virality/SKILL.md", names)
            self.assertIn("virality/scripts/virality_score.py", names)
            self.assertIn("virality/references/research.md", names)
            self.assertFalse(any("__pycache__" in n or n.endswith(".pyc") for n in names))
            with tempfile.TemporaryDirectory() as tmp:
                z.extractall(tmp)
                p = subprocess.run([sys.executable, os.path.join(tmp, "virality", "scripts", "virality_score.py"),
                                    os.path.join(tmp, "virality", "examples", "wordle.json")], capture_output=True, text=True)
                self.assertEqual(p.returncode, 0, p.stderr)


if __name__ == "__main__":
    unittest.main()
