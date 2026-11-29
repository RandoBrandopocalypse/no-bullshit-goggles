"""Skills layout: three entry skills at the top of skills/, helper skills under skills/pack/,
frontmatter names match folders, and every relative link or skills/ path in a skill resolves."""
import re
import unittest
from pathlib import Path

from _util import REPO

SKILLS = REPO / "skills"
ENTRY = {"one-front-door", "source-check", "virgil-gate"}
PACK = {"auditor", "check-the-number", "check-then-ask", "claim-before-build", "look-before-you-ask",
        "no-page-no-proof", "prove-it", "pstack-gate", "red-x", "show-your-work"}
LINK = re.compile(r"\]\(([^)#\s]+)(#[^)]*)?\)")
TICK = re.compile(r"`(skills/[^`\s]+)`")


def name_of(p):
    m = re.search(r"(?m)^name:\s*(\S+)", p.read_text(encoding="utf-8"))
    return m.group(1) if m else None


class SkillsLayoutTests(unittest.TestCase):
    def test_entry_and_pack_layout(self):
        top = {p.name for p in SKILLS.iterdir() if p.is_dir()}
        self.assertEqual(top, ENTRY | {"pack"})
        self.assertEqual({p.name for p in (SKILLS / "pack").iterdir() if p.is_dir()}, PACK)
        self.assertFalse((REPO / "SKILL.md").exists(), "the checklist lives in skills/source-check/")

    def test_names_match_folders(self):
        for p in SKILLS.rglob("SKILL.md"):
            with self.subTest(str(p.relative_to(REPO))):
                self.assertEqual(name_of(p), p.parent.name)

    def test_links_resolve(self):
        for p in SKILLS.rglob("SKILL.md"):
            t = p.read_text(encoding="utf-8")
            for m in LINK.finditer(t):
                target = m.group(1)
                if "://" in target:
                    continue
                with self.subTest(f"{p.relative_to(REPO)} -> {target}"):
                    self.assertTrue((p.parent / target).exists())
            for m in TICK.finditer(t):
                with self.subTest(f"{p.relative_to(REPO)} -> {m.group(1)}"):
                    self.assertTrue((REPO / m.group(1)).exists())

    def test_entry_skills_route_to_real_tools(self):
        front = (SKILLS / "one-front-door/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("skills/source-check/SKILL.md", front)
        self.assertIn("skills/virgil-gate/SKILL.md", front)
        gate = (SKILLS / "virgil-gate/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("python3 -m virgil_gate stage --contract", gate)
        sibling = REPO.parent / "virgil-gate" / "README.md"
        if sibling.exists():
            self.assertIn("python3 -m virgil_gate stage --contract", sibling.read_text(encoding="utf-8"))
        self.assertTrue((REPO / "scripts/contract_validate.py").exists())


if __name__ == "__main__":
    unittest.main()
