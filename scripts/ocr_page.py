"""OCR scanned PDF pages with page number mapping.

Dependencies: pytesseract, pdf2image, Pillow
Install: uv pip install pytesseract pdf2image Pillow

System dependency: tesseract-ocr
  Ubuntu/Debian: sudo apt install tesseract-ocr tesseract-ocr-chi-sim tesseract-ocr-chi-tra
  The language packs are needed for Chinese text recognition.

Usage:
  python3 tools/ocr_page.py --pdf <path> [--offset N] <start> [end]
  python3 tools/ocr_page.py --pdf <path> [--offset N] --pdf-page <start> [end]
  python3 tools/ocr_page.py --pdf <path> [--offset N] --list-langs

Default mode: page numbers are book/printed page numbers.
Use --pdf-page for raw PDF page numbers.
"""
import sys
import os
import argparse


def safe_print(text):
    """Print text safely, handling surrogate characters from PyPDF2."""
    if text:
        text = text.encode('utf-8', errors='surrogatepass').decode('utf-8', errors='replace')
    print(text)


def check_dependencies():
    """Check if OCR dependencies are available."""
    missing = []
    try:
        import pytesseract
    except ImportError:
        missing.append("pytesseract")
    try:
        from pdf2image import convert_from_path
    except ImportError:
        missing.append("pdf2image")
    try:
        from PIL import Image
    except ImportError:
        missing.append("Pillow")

    if missing:
        print(f"缺少依赖: {', '.join(missing)}")
        print(f"安装命令: uv pip install pytesseract pdf2image Pillow")
        print("系统依赖: sudo apt install tesseract-ocr tesseract-ocr-chi-sim")
        sys.exit(1)

    # Check tesseract binary
    import shutil
    if shutil.which("tesseract") is None:
        print("未找到 tesseract 命令。请安装: sudo apt install tesseract-ocr")
        print("中文支持: sudo apt install tesseract-ocr-chi-sim tesseract-ocr-chi-tra")
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description="OCR scanned PDF pages with page number mapping")
    parser.add_argument("--pdf", required=True, help="Path to PDF file")
    parser.add_argument("--offset", type=int, default=0,
                        help="Front matter pages count (book_page = pdf_page - offset)")
    parser.add_argument("--pdf-page", dest="pdf_mode", action="store_true",
                        help="Treat page numbers as raw PDF page numbers")
    parser.add_argument("--lang", default="eng+chi_sim",
                        help="Tesseract language (default: eng+chi_sim)")
    parser.add_argument("--dpi", type=int, default=300,
                        help="OCR DPI (default: 300)")
    parser.add_argument("--list-langs", action="store_true",
                        help="List available Tesseract languages")
    parser.add_argument("pages", nargs="*", type=int, help="Start page [end page]")
    args = parser.parse_args()

    check_dependencies()
    import pytesseract
    from pdf2image import convert_from_path

    if args.list_langs:
        import subprocess
        result = subprocess.run(["tesseract", "--list-langs"], capture_output=True, text=True)
        print(result.stdout)
        return

    if not args.pages:
        parser.print_help()
        sys.exit(1)

    start = args.pages[0]
    end = args.pages[1] if len(args.pages) > 1 else start

    if args.pdf_mode:
        start_pdf = start
        end_pdf = end
    else:
        start_pdf = start + args.offset
        end_pdf = end + args.offset

    print(f"正在 OCR PDF 页面 {start_pdf}–{end_pdf} ...")
    print(f"(语言: {args.lang}, DPI: {args.dpi})")
    print()

    for pdf_page in range(start_pdf, end_pdf + 1):
        book_page = pdf_page - args.offset

        parts = [f"PDF p.{pdf_page}"]
        if args.offset > 0:
            if book_page > 0:
                parts.append(f"印刷 p.{book_page}")
            else:
                parts.append("(前页)")
        label = " / ".join(parts)

        print(f"{'='*60}")
        print(f"=== {label}")
        print(f"{'='*60}")

        # Convert single page to image
        images = convert_from_path(
            args.pdf, dpi=args.dpi,
            first_page=pdf_page, last_page=pdf_page
        )
        if images:
            text = pytesseract.image_to_string(images[0], lang=args.lang)
            safe_print(text)
        else:
            print("[错误] 无法转换该页")
        print()


if __name__ == "__main__":
    main()
