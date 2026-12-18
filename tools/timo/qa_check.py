#!/usr/bin/env python3
"""
Kiểm tra chất lượng (QA) toàn bộ kho số hóa đề thi Toán TIMO & HKIMO trong repo:
1. Đảm bảo KHÔNG có file .pdf nào được track trong Git.
2. Kiểm tra YAML frontmatter, cân bằng công thức LaTeX ($...$, $$...$$) trong timo/**/*.md và hkimo/**/*.md.
3. Kiểm tra mọi ảnh/SVG tham chiếu trong bài viết đều tồn tại trong public/timo/ hoặc public/hkimo/.
4. Kiểm tra mọi file .svg đều là XML hợp lệ và có viewBox.
"""
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTESTS = ["timo", "hkimo"]


def check_no_pdfs():
    res = subprocess.run(["git", "ls-files", "*.pdf"], cwd=ROOT, capture_output=True, text=True)
    pdfs = [line.strip() for line in res.stdout.splitlines() if line.strip()]
    return [f"PDF bị track trong Git: {p}" for p in pdfs]


def check_markdown():
    errors = []
    for contest in CONTESTS:
        cdir = ROOT / contest
        if not cdir.exists():
            continue
        for md in sorted(cdir.rglob("*.md")):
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

            for m in re.finditer(r"(/public/(?:timo|hkimo)/[^)\"'\s}]+)", body):
                asset_rel = m.group(1).lstrip("/")
                if not (ROOT / asset_rel).exists():
                    errors.append(f"{rel}: thiếu tài nguyên {asset_rel}")

    return errors


def check_svgs():
    errors = []
    for contest in CONTESTS:
        pdir = ROOT / "public" / contest
        if not pdir.exists():
            continue
        for svg in sorted(pdir.rglob("*.svg")):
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
    for contest in CONTESTS:
        cdir = ROOT / contest
        if not cdir.exists():
            continue
        for p in sorted(cdir.rglob("*.md")):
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

    md_count = sum(len(list((ROOT / c).rglob("*.md"))) for c in CONTESTS if (ROOT / c).exists())
    svg_count = sum(len(list((ROOT / "public" / c).rglob("*.svg"))) for c in CONTESTS if (ROOT / "public" / c).exists())
    webp_count = sum(len(list((ROOT / "public" / c).rglob("*.webp"))) for c in CONTESTS if (ROOT / "public" / c).exists())

    print(f"TIMO & HKIMO QA Summary: {md_count} bài Markdown, {svg_count} hình SVG, {webp_count} ảnh WebP")
    if errors:
        print(f"PHÁT HIỆN {len(errors)} LỖI:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    print("PASS: 0 lỗi, 0 file PDF trong Git.")


if __name__ == "__main__":
    main()
