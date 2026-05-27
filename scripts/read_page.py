"""Extract text from specified PDF pages with page number mapping.

Usage:
  python3 tools/read_page.py --pdf <path> [--offset N] <start> [end]
  python3 tools/read_page.py --pdf <path> [--offset N] --pdf-page <start> [end]
  python3 tools/read_page.py --pdf <path> [--offset N] --outline

Default mode: page numbers are book/printed page numbers (1-based).
Use --pdf-page to specify raw PDF page numbers instead.
The --offset N controls: book_page = pdf_page - offset.
"""
import sys
import os
import argparse

from PyPDF2 import PdfReader


def safe_print(text):
    """Print text safely, handling surrogate characters from PyPDF2."""
    if text:
        text = text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')
    print(text)


def extract_pages(pdf_path, start_idx, end_idx, offset, mode):
    """Extract and print pages from start_idx to end_idx (0-based PDF indices)."""
    reader = PdfReader(pdf_path)
    total = len(reader.pages)

    for idx in range(start_idx, end_idx + 1):
        if idx < 0 or idx >= total:
            print(f"[警告] PDF 索引 {idx} 超出范围（共 {total} 页）")
            continue

        pdf_page = idx + 1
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
        text = reader.pages[idx].extract_text()
        if text:
            safe_print(text)
        else:
            print("[提示] 该页无可提取文本，可能是影印版，请使用 ocr_page.py")
        print()


def main():
    parser = argparse.ArgumentParser(
        description="Extract text from PDF pages with page number mapping")
    parser.add_argument("--pdf", required=True, help="Path to PDF file")
    parser.add_argument("--offset", type=int, default=0,
                        help="Front matter pages count (book_page = pdf_page - offset)")
    parser.add_argument("--pdf-page", dest="pdf_mode", action="store_true",
                        help="Treat page numbers as raw PDF page numbers")
    parser.add_argument("--outline", action="store_true",
                        help="Show outline instead of reading pages")
    parser.add_argument("pages", nargs="*", type=int, help="Start page [end page]")
    args = parser.parse_args()

    if args.outline:
        reader = PdfReader(args.pdf)
        _show_outline(reader, args.offset)
        return

    if not args.pages:
        parser.print_help()
        sys.exit(1)

    start = args.pages[0]
    end = args.pages[1] if len(args.pages) > 1 else start

    if args.pdf_mode:
        start_idx = start - 1
        end_idx = end - 1
    else:
        start_idx = start + args.offset - 1
        end_idx = end + args.offset - 1

    extract_pages(args.pdf, start_idx, end_idx, args.offset, "pdf" if args.pdf_mode else "book")


def _show_outline(reader, offset):
    def _walk(items, indent=0):
        for item in items:
            if isinstance(item, list):
                _walk(item, indent + 1)
            else:
                pdf_idx = reader._get_page_number_by_indirect(item.page)
                pdf_page = pdf_idx + 1
                book_page = pdf_page - offset
                if book_page > 0:
                    page_str = f"PDF p.{pdf_page} / 印刷 p.{book_page}"
                else:
                    page_str = f"PDF p.{pdf_page}" + (" (前页)" if offset > 0 else "")
                print(f"{'  ' * indent}{item.title}  →  {page_str}")

    print(f"大纲 (前页 offset = {offset}):")
    _walk(reader.outline)
    print()


if __name__ == "__main__":
    main()
