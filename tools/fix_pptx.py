#!/usr/bin/env python3
"""Fix three things in a pandoc-made .pptx, in place.

- Numbered lists have zero margin and indent, so the number sticks to the
  text; give them a hanging indent and full-size numbers.
- Pictures all get shape id 0; ids must be unique on a slide, so number them
  after the highest id in use.
- SVG pictures get a PNG copy beside them. PowerPoint wants the PNG as the main
  picture and the SVG as an extension; LibreOffice then still uses the SVG.

usage: fix_pptx.py DECK.pptx
"""
import itertools
import os
import posixpath
import re
import subprocess
import sys
import zipfile


def fix(m):
    lvl = int(m.group(1))
    return (f'<a:pPr lvl="{lvl}" marL="{457200 * (lvl + 1)}" indent="-457200">'
            '<a:buSzPct val="100000"/><a:buAutoNum')


def unique_ids(xml):
    ids = itertools.count(max(map(int, re.findall(r'<p:cNvPr[^>]*? id="(\d+)"', xml))) + 1)
    return re.sub(r'(<p:cNvPr[^>]*? id=)"0"', lambda m: f'{m.group(1)}"{next(ids)}"', xml)


SVG_EXT = ('<a:extLst><a:ext uri="{{96DAC541-7B7A-43D3-8B79-37D633B846F1}}">'
           '<asvg:svgBlip xmlns:asvg="http://schemas.microsoft.com/office/drawing/2016/SVG/main" r:embed="{}"/>'
           '</a:ext></a:extLst>')


def png_fallback(files, slide):
    rels = slide.replace("slides/", "slides/_rels/") + ".rels"
    xml, rel = files[slide].decode("utf-8"), files[rels].decode("utf-8")
    for tag in re.findall(r'<Relationship [^>]*\.svg"[^>]*>', rel):
        rid, target = (re.search(rf'{k}="([^"]+)"', tag)[1] for k in ("Id", "Target"))
        blip = re.compile(rf'<a:blip r:embed="{rid}"\s*/>')
        if not blip.search(xml):
            continue
        svg = posixpath.normpath(posixpath.join(posixpath.dirname(slide), target))
        files[svg[:-4] + ".png"] = subprocess.run(
            ["rsvg-convert", "-w", "1800"], input=files[svg], stdout=subprocess.PIPE, check=True).stdout
        rel = rel.replace("</Relationships>", tag.replace(f'"{rid}"', f'"{rid}png"').replace('.svg"', '.png"')
                          + "</Relationships>")
        xml = blip.sub(f'<a:blip r:embed="{rid}png">{SVG_EXT.format(rid)}</a:blip>', xml)
    files[slide], files[rels] = xml.encode("utf-8"), rel.encode("utf-8")


path = sys.argv[1]
tmp = path + ".tmp"
with zipfile.ZipFile(path) as src:
    files = {n: src.read(n) for n in src.namelist()}
for name in [n for n in files if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]:
    xml = re.sub(r'<a:pPr lvl="(\d)" indent="0" marL="0"><a:buAutoNum', fix, files[name].decode("utf-8"))
    files[name] = unique_ids(xml).encode("utf-8")
    png_fallback(files, name)
types = files["[Content_Types].xml"].decode("utf-8")
for ext, mime in ("png", "image/png"), ("svg", "image/svg+xml"):
    if f'Extension="{ext}"' not in types:
        types = re.sub(r"(<Types[^>]*>)", rf'\1<Default Extension="{ext}" ContentType="{mime}"/>', types)
files["[Content_Types].xml"] = types.encode("utf-8")
with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
    for name, data in files.items():
        dst.writestr(name, data)
os.replace(tmp, path)
