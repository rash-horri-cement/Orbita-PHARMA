#!/usr/bin/env python3
"""Dependency-free structural checks for the Orbita Pharma static demonstrator."""
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
errors = []
html_files = sorted((ROOT / "frontend").rglob("*.html"))

if not html_files:
    errors.append("No frontend HTML files found.")

for path in html_files:
    content = path.read_text(encoding="utf-8")
    rel = path.relative_to(ROOT)
    if content.count("<html") != content.count("</html>"):
        errors.append(f"{rel}: unbalanced html root tags")
    if "<head" not in content or "</head>" not in content:
        errors.append(f"{rel}: missing head section")
    if "<body" not in content or "</body>" not in content:
        errors.append(f"{rel}: missing body section")
    if "PAGE_TITLE" in content or "BODY" in content:
        errors.append(f"{rel}: unresolved template marker")
    for target in re.findall(r'''(?:href|src)=[\"']([^\"']+)[\"']''', content):
        if target.startswith(("https://", "http://", "data:", "mailto:", "tel:", "#")):
            continue
        target_path = target.split("#", 1)[0].split("?", 1)[0]
        if not target_path:
            continue
        resolved = (path.parent / target_path).resolve()
        if not resolved.exists():
            errors.append(f"{rel}: missing local reference {target}")

if errors:
    print("\n".join("ERROR: " + e for e in errors))
    sys.exit(1)

print(f"OK: checked {len(html_files)} HTML pages and local references.")
