"""Extract an entire section from PDF by section number or keyword.

Usage:
  python3 tools/read_section.py --pdf <path> [--offset N] <query>
  python3 tools/read_section.py --pdf <path> [--offset N] --list

Section end = start of next section at same or shallower depth.
If multiple entries match, candidates are listed and extraction is skipped.
"""
import sys
import os
import re
import argparse

from PyPDF2 import PdfReader


def safe_print(text):
    """Print text safely, handling surrogate characters from PyPDF2."""
    if text:
        text = text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')
    print(text)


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


def find_section_range(entries, match_idx):
    """Given a matched entry index, return (start_pdf_page, end_pdf_page).

    End is the start of the next entry at depth <= matched entry's depth,
    minus 1. If no such entry, end is None (meaning to end of PDF).
    """
    match_depth = entries[match_idx][0]
    start_page = entries[match_idx][2]

    for i in range(match_idx + 1, len(entries)):
        if entries[i][0] <= match_depth:
            end_page = entries[i][2] - 1
            if end_page < start_page:
                end_page = start_page
            return start_page, end_page

    return start_page, None


def match_entries(entries, query):
    """Match query against section numbers or keywords.

    Returns list of (index, depth, title, start_page).
    """
    results = []

    # Try exact section number match first (e.g., "2.1", "2.1.3")
    pattern = re.compile(r'(?:^|\s)' + re.escape(query) + r'(?:\s|$)')
    for i, (depth, title, page) in enumerate(entries):
        if pattern.search(title):
            results.append((i, depth, title, page))

    if results:
        return results

    # Fall back to case-insensitive keyword match
    q = query.lower()
    for i, (depth, title, page) in enumerate(entries):
        if q in title.lower():
            results.append((i, depth, title, page))

    return results


def extract_pages(pdf_path, start_page, end_page, offset):
    """Extract and print pages (PDF 1-based)."""
    reader = PdfReader(pdf_path)
    total = len(reader.pages)

    if end_page is None:
        end_page = total

    print(f"=== 共 {end_page - start_page + 1} 页 ===\n")

    for pdf_page in range(start_page, end_page + 1):
        book_page = pdf_page - offset
        parts = [f"PDF p.{pdf_page}"]
        if offset > 0:
            if book_page > 0:
                parts.append(f"印刷 p.{book_page}")
            else:
                parts.append("(前页)")
        label = " / ".join(parts)

        print(f"{'='*60}")
        print(f"=== {label}")
        print(f"{'='*60}")
        text = reader.pages[pdf_page - 1].extract_text()
        if text:
            safe_print(text)
        else:
            print("[提示] 该页无可提取文本，可能是影印版，请使用 ocr_page.py")
        print()


def list_all_sections(entries, offset):
    """Print all sections with page info."""
    print(f"{'PDF':<8} {'Book':<8} Title")
    print("-" * 70)
    for depth, title, pdf_page in entries:
        book_page = pdf_page - offset
        book_str = f"p.{book_page}" if book_page > 0 else "-"
        indent = "  " * depth
        print(f"{pdf_page:<8} {book_str:<8} {indent}{title}")


def main():
    parser = argparse.ArgumentParser(
        description="Extract PDF section by section number or keyword")
    parser.add_argument("--pdf", required=True, help="Path to PDF file")
    parser.add_argument("--offset", type=int, default=0,
                        help="Front matter pages count (book_page = pdf_page - offset)")
    parser.add_argument("--list", action="store_true",
                        help="List all sections and exit")
    parser.add_argument("query", nargs="*", help="Section number or keyword to search")
    args = parser.parse_args()

    reader = PdfReader(args.pdf)
    entries = flatten_outline(reader)
    total_pages = len(reader.pages)

    if not entries:
        print("PDF 没有大纲（书签）。尝试以下方法：")
        print("1. 使用 read_page.py 直接按页码读取")
        print("2. 如果是影印版，使用 ocr_page.py")
        sys.exit(1)

    if args.list:
        list_all_sections(entries, args.offset)
        return

    if not args.query:
        parser.print_help()
        sys.exit(1)

    query = " ".join(args.query)
    matches = match_entries(entries, query)

    if not matches:
        print(f"未找到匹配: \"{query}\"")
        print("提示: 使用 --list 查看所有章节")
        sys.exit(1)

    if len(matches) > 1:
        print(f"\"{query}\" 匹配到 {len(matches)} 个条目：\n")
        for idx, (i, depth, title, start_page) in enumerate(matches):
            start, end = find_section_range(entries, i)
            if end is None:
                end = total_pages
            pages = end - start + 1
            book_start = start - args.offset
            book_end = end - args.offset
            print(f"  [{idx + 1}] {title}")
            book_info = f" / 印刷 p.{book_start}–{book_end}" if args.offset > 0 and book_start > 0 else ""
            print(f"      PDF p.{start}–{end} ({pages} 页){book_info}")
        print(f"\n请用更精确的关键词重新搜索。")
        sys.exit(0)

    # Exactly one match — extract
    i, depth, title, start_page = matches[0]
    start, end = find_section_range(entries, i)
    if end is None:
        end = total_pages

    pages = end - start + 1
    book_start = start - args.offset
    book_end = end - args.offset

    print(f"# {title}")
    book_info = f" / 印刷 p.{book_start}–{book_end}" if args.offset > 0 and book_start > 0 else ""
    print(f"# PDF p.{start}–{end} ({pages} 页){book_info}")
    print()

    extract_pages(args.pdf, start, end, args.offset)


if __name__ == "__main__":
    main()
