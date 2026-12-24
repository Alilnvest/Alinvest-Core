#!/usr/bin/env python3
"""یکسانی نسخه و مستندات. بررسی: python scripts/check_release.py  |  اصلاح: --fix"""
from __future__ import annotations

import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
_V = r"\d+\.\d+\.\d+"
SPOTS = (
    ("pyproject.toml", rf'(?m)^(version = "){_V}'),
    ("README.md", rf"(badge/Version-){_V}"),
    ("README.md", rf'(alt="نسخه )({_V})'),
    ("README.md", rf"(\[!\[نسخه ){_V}"),
    ("README.md", rf"(نسخهٔ فعلی: \*\*){_V}"),
    ("README.md", rf"(\| نسخه \| `){_V}"),
    ("RELEASE_CHECKLIST.md", rf"(\A# [^\n]*?){_V}"),
)
OLD_IMPORT = re.compile(r"\b(import|from) alilnvest_codal\b")
OLD_CLAIM = re.compile(r"alilnvest_codal[^\n]*(alias|کار می\u200cکن)")
HISTORY = ("CHANGELOG", "RELEASE_NOTES", "REVIEW")


def check(fix: bool = False) -> list[str]:
    version = re.search(_V, (ROOT / "src/alinvest_codal/_version.py").read_text(encoding="utf-8")).group()
    problems = []
    for name, pattern in SPOTS:
        path = ROOT / name
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")

        def repl(match, version=version):
            return match.group(1) + version

        updated = re.sub(pattern, repl, text)
        if updated != text:
            problems.append(f"{name}: نسخه با {version} یکی نیست")
            if fix:
                path.write_text(updated, encoding="utf-8")
    changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    if f"## {version}" not in changelog:
        problems.append(f"CHANGELOG.md: بخش {version} ندارد")
    for path in [*ROOT.glob("*.md"), *ROOT.glob("*.py"), *ROOT.glob("src/**/*.py")]:
        if path.name.startswith(HISTORY):
            continue
        text = path.read_text(encoding="utf-8")
        if OLD_IMPORT.search(text):
            problems.append(f"{path.name}: ایمپورت قدیمی alilnvest_codal")
            if fix:
                text = OLD_IMPORT.sub(r"\1 alinvest_codal", text)
                path.write_text(text, encoding="utf-8")
        if path.suffix == ".md" and OLD_CLAIM.search(text):
            problems.append(f"{path.name}: ادعا می\u200cکند نام قدیمی هنوز کار می\u200cکند (دستی اصلاح شود)")
    return problems


if __name__ == "__main__":
    fix = "--fix" in sys.argv
    found = check(fix)
    print("\n".join(found) or "همه\u200cچیز یکسان است")
    if fix:
        found = check()
        print("باقی\u200cمانده: " + ("\n".join(found) or "هیچ"))
    sys.exit(1 if found else 0)
