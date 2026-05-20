"""
Convert PDF figures from arxiv LaTeX source package to PNG for Markdown embedding.
Requires: pip install PyMuPDF

Usage:
    python convert_figures.py <source_figures_dir> <output_dir>

Example:
    python convert_figures.py /tmp/paper/source/Figures/ paper/figures/aurora/
"""
import fitz
import os
import sys


def convert_all(source_dir, output_dir, dpi=200):
    """Convert all PDF files in source_dir to PNG in output_dir."""
    os.makedirs(output_dir, exist_ok=True)
    pdf_files = sorted(f for f in os.listdir(source_dir) if f.endswith('.pdf'))

    if not pdf_files:
        print(f"No PDF files found in {source_dir}")
        return

    success = 0
    for fig in pdf_files:
        fig_path = os.path.join(source_dir, fig)
        try:
            doc = fitz.open(fig_path)
            page = doc[0]
            pix = page.get_pixmap(dpi=dpi)
            out_name = fig.replace('.pdf', '.png')
            out_path = os.path.join(output_dir, out_name)
            pix.save(out_path)
            print(f"OK: {out_name} ({pix.width}x{pix.height})")
            doc.close()
            success += 1
        except Exception as e:
            print(f"FAIL: {fig} - {e}")

    print(f"Converted {success}/{len(pdf_files)} files.")


def extract_pages(pdf_path, output_dir, pages=None, dpi=200):
    """Extract specific pages from a PDF as PNG images."""
    os.makedirs(output_dir, exist_ok=True)
    doc = fitz.open(pdf_path)
    total = len(doc)

    if pages is None:
        pages = range(1, total + 1)

    for p in pages:
        try:
            page = doc[p - 1]
            pix = page.get_pixmap(dpi=dpi)
            out_path = os.path.join(output_dir, f"page_{p:02d}.png")
            pix.save(out_path)
            print(f"OK: page {p}/{total} ({pix.width}x{pix.height})")
        except Exception as e:
            print(f"FAIL: page {p} - {e}")
    doc.close()


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(1)

    source = sys.argv[1]
    output = sys.argv[2]

    if os.path.isdir(source):
        convert_all(source, output)
    elif os.path.isfile(source) and source.endswith('.pdf'):
        extract_pages(source, output)
    else:
        print(f"Error: {source} is not a directory or PDF file")
        sys.exit(1)
