#!/usr/bin/env python3
"""Fix two things in a pandoc-made .pptx, in place.

- Numbered lists have zero margin and indent, so the number sticks to the
  text; give them a hanging indent and full-size numbers.
- Pictures all get shape id 0; ids must be unique on a slide, so number them
  after the highest id in use.

usage: fix_pptx.py DECK.pptx
"""
import itertools
import os
import re
import sys
import zipfile


def fix(m):
    lvl = int(m.group(1))
    return (f'<a:pPr lvl="{lvl}" marL="{457200 * (lvl + 1)}" indent="-457200">'
            '<a:buSzPct val="100000"/><a:buAutoNum')


def unique_ids(xml):
    ids = itertools.count(max(map(int, re.findall(r'<p:cNvPr[^>]*? id="(\d+)"', xml))) + 1)
    return re.sub(r'(<p:cNvPr[^>]*? id=)"0"', lambda m: f'{m.group(1)}"{next(ids)}"', xml)


path = sys.argv[1]
tmp = path + ".tmp"
with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
    for info in src.infolist():
        data = src.read(info)
        if re.fullmatch(r"ppt/slides/slide\d+\.xml", info.filename):
            xml = re.sub(r'<a:pPr lvl="(\d)" indent="0" marL="0"><a:buAutoNum', fix, data.decode("utf-8"))
            data = unique_ids(xml).encode("utf-8")
        dst.writestr(info, data, zipfile.ZIP_DEFLATED)
os.replace(tmp, path)
