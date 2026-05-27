"""List PDF outline (bookmarks) with page number mapping.

Usage:
  python3 tools/list_outline.py --pdf <path> [--offset N] [keyword...]

Output shows both PDF page number and book page number for each entry.
The --offset N parameter controls: book_page = pdf_page - offset.
"""
import sys
import os
import argparse

from PyPDF2 import PdfReader


def flatten_outline(reader):
    """Return list of (depth, title, pdf_page) in DFS order."""
    entries = []

    def _walk(items, depth=0):
        for item in items:
            if isinstance(item, list):
                _walk(item, depth + 1)
            else:
                pdf_idx = reader._get_page_number_by_indirect(item.page)
                entries.append((depth, item.title, pdf_idx + 1))

    _walk(reader.outline)
    return entries


def main():
    parser = argparse.ArgumentParser(description="List PDF outline with page mapping")
    parser.add_argument("--pdf", required=True, help="Path to PDF file")
    parser.add_argument("--offset", type=int, default=0,
                        help="Front matter pages count (book_page = pdf_page - offset)")
    parser.add_argument("keyword", nargs="*", help="Optional keyword to filter outline entries")
    args = parser.parse_args()

    reader = PdfReader(args.pdf)
    entries = flatten_outline(reader)
    total_pages = len(reader.pages)

    keyword = " ".join(args.keyword).lower() if args.keyword else None

    if keyword:
        print(f"搜索大纲: \"{keyword}\"")
    else:
        print(f"PDF 文件: {os.path.basename(args.pdf)}")
        print(f"总页数: {total_pages}")
        if args.offset > 0:
            print(f"前页: PDF 1–{args.offset}, 正文从 PDF p.{args.offset + 1} 开始 (印刷 p.1)")
        print(f"大纲条目数: {len(entries)}")
    print()

    for depth, title, pdf_page in entries:
        if keyword and keyword not in title.lower():
            continue
        book_page = pdf_page - args.offset
        if book_page > 0:
            page_str = f"PDF p.{pdf_page} / 印刷 p.{book_page}"
        else:
            page_str = f"PDF p.{pdf_page}" + (" (前页)" if args.offset > 0 else "")
        prefix = "  " * depth
        print(f"{prefix}{title}  →  {page_str}")

    print()


if __name__ == "__main__":
    main()
