#!/usr/bin/env python3
"""Strip phone numbers and tel: links from static snapshot HTML."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "snapshot"

LI_BLOCK = re.compile(
    r"<li\b[^>]*>\s*<a\b[^>]*href=[\"']tel:[^\"']*[\"'][^>]*>.*?"
    r"(?:Call now|888-\d{3}-\d{4}|727-793-1667|727-243-2050).*?</a>\s*</li>",
    re.I | re.S,
)

LI_PHONE_ICON = re.compile(
    r"<li\b[^>]*>\s*<a\b[^>]*href=[\"']tel:[^\"']*[\"'][^>]*>"
    r".*?<span class=\"elementor-icon-list-text\">888[^<]*</span>.*?</a>\s*</li>",
    re.I | re.S,
)

TEL_ANCHOR = re.compile(
    r"<a\b[^>]*href=[\"']tel:[^\"']*[\"'][^>]*>(.*?)</a>",
    re.I | re.S,
)

PHONE_TEXT = re.compile(
    r"888-\d{3}-\d{4}|727-793-1667|727-243-2050|\(727\)\s*243-2050",
    re.I,
)

JSON_LD_PHONE = re.compile(
    r'^\s*["\']telephone["\']\s*:\s*["\'][^"\']*["\'],?\s*$',
    re.I | re.M,
)

OR_CALL = re.compile(
    r"\s*(?:or call|call or text)\s*(?:<a[^>]*>.*?</a>|[\d\-() ]+)",
    re.I | re.S,
)


def clean_html(text: str) -> str:
    updated = text
    updated = LI_BLOCK.sub("", updated)
    updated = LI_PHONE_ICON.sub("", updated)

    def tel_repl(match: re.Match[str]) -> str:
        inner = match.group(1)
        if PHONE_TEXT.search(inner) or re.search(r"call now", inner, re.I):
            return ""
        return inner

    updated = TEL_ANCHOR.sub(tel_repl, updated)
    updated = JSON_LD_PHONE.sub("", updated)
    updated = OR_CALL.sub("", updated)
    updated = PHONE_TEXT.sub("", updated)
    updated = re.sub(r"<p>\s*</p>", "", updated)
    updated = re.sub(r"\n{3,}", "\n\n", updated)
    return updated


def main() -> None:
    changed = 0
    for html in ROOT.rglob("*.html"):
        text = html.read_text(encoding="utf-8", errors="replace")
        if not PHONE_TEXT.search(text) and "tel:" not in text.lower():
            continue
        updated = clean_html(text)
        if updated != text:
            html.write_text(updated, encoding="utf-8")
            changed += 1
            print(f"updated {html.relative_to(ROOT)}")
    print(f"updated {changed} html files")


if __name__ == "__main__":
    main()