#!/usr/bin/env python3
"""Convert LuaTeX review comments to standard PDF text notes with popup windows."""
import argparse
from collections import Counter
from pathlib import Path
import pymupdf as fitz


def review_notes(doc):
    return Counter(
        (page.number, annot.info["content"], annot.info["title"])
        for page in doc
        for annot in page.annots() or ()
        if annot.type[1] == "Text"
    )


def normalize(source, output):
    with fitz.open(source) as doc:
        expected = review_notes(doc)
        changed = 0
        for page in doc:
            for old in list(page.annots() or ()):
                if old.type[1] != "Text":
                    continue
                info = old.info
                if info["title"] != "Review" or (info["name"] == "Note" and old.has_popup):
                    continue
                # PyMuPDF exposes a normalized 18pt icon rectangle for text
                # annotations. The one-point adjustment matches that rectangle
                # when a standard note is created, without shifting its anchor.
                rect = old.rect
                flags = old.flags
                colors = old.colors
                note = page.add_text_annot(rect.tl - fitz.Point(1, 1), info["content"], icon="Note")
                note.set_info(
                    content=info["content"], title=info["title"], subject=info["subject"],
                    creationDate=info["creationDate"], modDate=info["modDate"],
                )
                if colors["stroke"]:
                    note.set_colors(stroke=colors["stroke"])
                note.set_flags(flags)
                note.update()
                # Explicit popup positioned within the page; closed on opening.
                width = min(260, page.rect.width - 24)
                height = min(150, page.rect.height - 24)
                x = min(rect.x1 + 10, page.rect.width - width - 12)
                y = min(rect.y0, page.rect.height - height - 12)
                note.set_popup(fitz.Rect(x, y, x + width, y + height))
                note.set_open(False)
                if abs(note.rect.x0 - rect.x0) > 0.1 or abs(note.rect.y0 - rect.y0) > 0.1:
                    raise RuntimeError(f"review-note anchor moved on page {page.number + 1}")
                page.delete_annot(old)
                changed += 1
        if review_notes(doc) != expected:
            raise RuntimeError("review note contents, authors or pages changed")
        doc.save(output, garbage=4, deflate=True)

    with fitz.open(output) as result:
        if review_notes(result) != expected:
            raise RuntimeError("review notes differ after saving")
        for page in result:
            for note in page.annots() or ():
                if note.type[1] == "Text" and note.info["title"] == "Review":
                    if note.info["name"] != "Note" or not note.has_popup:
                        raise RuntimeError(f"nonstandard review note on page {page.number + 1}")
    print(f"Normalized {changed} review notes; contents, authors and pages preserved.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    if args.source.resolve() == args.output.resolve():
        parser.error("source and output must be different")
    normalize(args.source, args.output)
