#!/usr/bin/env python3
"""
PDF to PPT Converter

Usage:
    python3 convert.py <input.pdf> [output.pptx]

If output path is omitted, saves alongside the input PDF with the same name.
"""

import sys
import os
import io
import subprocess
import importlib

REQUIRED_PACKAGES = {
    "pymupdf": "pymupdf",
    "python-pptx": "python-pptx",
    "pillow": "pillow",
}

# Import names differ from package names
IMPORT_MAP = {
    "pymupdf": "fitz",
    "python-pptx": "pptx",
    "pillow": "PIL",
}


def check_dependencies():
    """Return list of missing package names (as pip knows them)."""
    missing = []
    for pip_name, import_name in IMPORT_MAP.items():
        try:
            importlib.import_module(import_name)
        except ImportError:
            missing.append(pip_name)
    return missing


def install(package):
    print(f"  Installing {package}...")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "install", "--user", package],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        print(f"  pip install failed for {package}:", file=sys.stderr)
        print(result.stderr, file=sys.stderr)
        sys.exit(1)


def convert(pdf_path, output_path):
    import fitz
    from pptx import Presentation
    from pptx.util import Inches

    doc = fitz.open(pdf_path)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Blank layout is index 6 in python-pptx's default template
    blank_layout = prs.slide_layouts[6]
    total = doc.page_count
    print(f"Converting {total} page(s)...")

    for page_num in range(total):
        page = doc[page_num]
        pix = page.get_pixmap(matrix=fitz.Matrix(2.0, 2.0))
        img_bytes = pix.tobytes("png")

        slide = prs.slides.add_slide(blank_layout)
        # Remove placeholder shapes for a truly blank canvas
        for ph in list(slide.placeholders):
            ph._element.getparent().remove(ph._element)
        slide.shapes.add_picture(
            io.BytesIO(img_bytes),
            Inches(0), Inches(0),
            prs.slide_width, prs.slide_height
        )
        print(f"  Slide {page_num + 1}/{total}")

    doc.close()
    prs.save(output_path)
    return total


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 convert.py <input.pdf> [output.pptx]", file=sys.stderr)
        sys.exit(1)

    pdf_path = os.path.abspath(sys.argv[1])

    if not os.path.isfile(pdf_path):
        print(f"Error: file not found — {pdf_path}", file=sys.stderr)
        sys.exit(1)

    if len(sys.argv) >= 3:
        output_path = os.path.abspath(sys.argv[2])
    else:
        base = os.path.splitext(pdf_path)[0]
        output_path = f"{base}.pptx"

    # Auto-install missing dependencies
    missing = check_dependencies()
    if missing:
        print("Installing missing dependencies...")
        for pkg in missing:
            install(pkg)
        importlib.invalidate_caches()

    page_count = convert(pdf_path, output_path)

    # Verify slide count matches page count
    from pptx import Presentation as VerifyPres
    verify_doc = VerifyPres(output_path)
    slide_count = len(verify_doc.slides)

    if page_count == slide_count:
        print(f"\nDone! {page_count} page(s) converted successfully.")
        print(f"Output: {output_path}")
    else:
        print(f"\nWARNING: Page count mismatch! PDF has {page_count}, PPT has {slide_count}.",
              file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
