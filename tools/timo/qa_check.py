#!/usr/bin/env python3
"""
Kiểm tra chất lượng (QA) toàn bộ kho số hóa đề thi Toán TIMO trong repo:
1. Đảm bảo KHÔNG có file .pdf nào được track trong Git.
2. Kiểm tra YAML frontmatter, cân bằng công thức LaTeX ($...$, $$...$$) trong timo/**/*.md.
3. Kiểm tra mọi ảnh/SVG tham chiếu trong bài viết đều tồn tại trong public/timo/.
4. Kiểm tra mọi file .svg đều là XML hợp lệ và có viewBox.
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TIMO_DIR = ROOT / "timo"
PUBLIC_TIMO = ROOT / "public" / "timo"


def check_no_pdfs():
    res = subprocess.run(["git", "ls-files", "*.pdf"], cwd=ROOT, capture_output=True, text=True)
    pdfs = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    return [f"PDF bị track trong Git: {p}" for p in pdfs]


def check_markdown():
    errors = []
    if not TIMO_DIR.exists():
        return errors
    for md in sorted(TIMO_DIR.rglob("*.md")):
        text = md.read_text(encoding="utf-8")
        rel = md.relative_to(ROOT)

        if not text.startswith("---\n"):
            errors.append(f"{rel}: thiếu YAML frontmatter")
            continue
        parts = text.split("---\n", 2)
        if len(parts) < 3:
            errors.append(f"{rel}: YAML frontmatter không đóng đúng")
            continue
        body = parts[2]

        dd_count = len(re.findall(r"(?<!\\)\$\$", body))
        if dd_count % 2 != 0:
            errors.append(f"{rel}: số dấu $$ lẻ ({dd_count})")

        no_dd = re.sub(r"(?<!\\)\$\$.*?(?<!\\)\$\$", "", body, flags=re.S)
        no_code = re.sub(r"```.*?```", "", no_dd, flags=re.S)
        single_d = len(re.findall(r"(?<!\\)\$", no_code))
        if single_d % 2 != 0:
            errors.append(f"{rel}: số dấu $ inline lẻ ({single_d})")

        for m in re.finditer(r"(/public/timo/[^)\"'\s}]+)", body):
            asset_rel = m.group(1).lstrip("/")
            if not (ROOT / asset_rel).exists():
                errors.append(f"{rel}: thiếu tài nguyên {asset_rel}")

    return errors


def check_svgs():
    errors = []
    if not PUBLIC_TIMO.exists():
        return errors
    for svg in sorted(PUBLIC_TIMO.rglob("*.svg")):
        rel = svg.relative_to(ROOT)
        try:
            tree = ET.parse(svg)
            root = tree.getroot()
            if "viewBox" not in root.attrib:
                errors.append(f"{rel}: thiếu thuộc tính viewBox")
        except ET.ParseError as e:
            errors.append(f"{rel}: lỗi XML ({e})")
    return errors


def check_liquid_braces():
    errs = []
    if not TIMO_DIR.exists():
        return errs
    for p in sorted(TIMO_DIR.rglob("*.md")):
        txt = p.read_text(encoding="utf-8")
        for idx, line in enumerate(txt.splitlines(), 1):
            for m in re.finditer(r"\{\{", line):
                rest = line[m.start():]
                if not re.match(r"\{\{\s*(?:['\"][^'\"]+['\"]\s*\|\s*relative_url|site\.|page\.|include\.)", rest):
                    errs.append(f"Liquid syntax risk ({{{{ in LaTeX): {p.relative_to(ROOT)}:{idx}")
                    break
    return errs


def main():
    errors = []
    errors.extend(check_no_pdfs())
    errors.extend(check_markdown())
    errors.extend(check_svgs())
    errors.extend(check_liquid_braces())

    md_count = len(list(TIMO_DIR.rglob("*.md"))) if TIMO_DIR.exists() else 0
    svg_count = len(list(PUBLIC_TIMO.rglob("*.svg"))) if PUBLIC_TIMO.exists() else 0
    webp_count = len(list(PUBLIC_TIMO.rglob("*.webp"))) if PUBLIC_TIMO.exists() else 0

    print(f"TIMO QA Summary: {md_count} bài Markdown, {svg_count} hình SVG, {webp_count} ảnh WebP")
    if errors:
        print(f"PHÁT HIỆN {len(errors)} LỖI:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("PASS: 0 lỗi, 0 file PDF trong Git.")


if __name__ == "__main__":
    main()
