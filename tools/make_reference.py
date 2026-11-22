#!/usr/bin/env python3
"""Build the Quarto/pandoc reference-doc from a ZČU deck.

Pandoc picks slide layouts by their English names ("Title Slide",
"Title and Content", ...). The ZČU template has Czech names, so pandoc
would fall back to its own plain layouts. This copies the deck and
renames the layouts it needs. Slide contents of a reference-doc are
ignored by pandoc, so the slides are left as they are.

usage: make_reference.py SOURCE.pptx OUT.pptx
"""
import re
import sys
import zipfile

RENAME = {
    "Úvodní snímek": "Title Slide",
    "Title and Content": "Title and Content",
    "Záhlaví části": "Section Header",
    "Dva obsahy": "Two Content",
    "Porovnání": "Comparison",
    "Obsah s titulkem": "Content with Caption",
    "Prázdný": "Blank",
}

def main(src, out):
    found = set()
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", item.filename):
                xml = data.decode("utf-8")
                m = re.search(r'<p:cSld name="([^"]*)"', xml)
                if m and m.group(1) in RENAME:
                    new = RENAME[m.group(1)]
                    found.add(new)
                    xml = xml.replace(f'<p:cSld name="{m.group(1)}"', f'<p:cSld name="{new}"', 1)
                    data = xml.encode("utf-8")
            zout.writestr(item, data)
    missing = set(RENAME.values()) - found
    for name in sorted(found):
        print("layout:", name)
    if missing:
        sys.exit(f"missing layouts: {', '.join(sorted(missing))}")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
