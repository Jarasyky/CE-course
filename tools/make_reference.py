#!/usr/bin/env python3
"""Build the Quarto/pandoc reference-doc from a ZČU deck.

Steps:

1. Rename layouts. Pandoc picks slide layouts by their English names
   ("Title Slide", "Title and Content", ...). The ZČU template has Czech
   names, so pandoc would fall back to its own plain layouts.
2. Strip slides. Pandoc ignores the slides of a reference-doc, so they
   are removed (with their notes and any media only they used). What is
   left is the theme, the master and the layouts.
3. Put the branding into the layouts. In the hand-made decks the ZČU
   logo, the KKE banner and the title photo were pasted onto slides; here
   they are added to the layouts so every generated slide inherits them.
   The images come from templates/assets/.
4. Fit the layouts to how the decks use them (see LAYOUT_PATCHES):
   the content area as wide as the cards in cv1–cv8, the caption of
   "Content with Caption" above its table or picture instead of beside
   it, text sizes, and the ZČU blue as the accent colour so pandoc's
   tables come out blue rather than in the template's orange.

usage: make_reference.py SOURCE.pptx OUT.pptx
"""
import posixpath
import re
import sys
import zipfile
from pathlib import Path

RENAME = {
    "Úvodní snímek": "Title Slide",
    "Title and Content": "Title and Content",
    "Záhlaví části": "Section Header",
    "Dva obsahy": "Two Content",
    "Porovnání": "Comparison",
    "Obsah s titulkem": "Content with Caption",
    "Prázdný": "Blank",
}

ASSETS = Path(__file__).resolve().parent.parent / "templates" / "assets"

BLUE = "1B4F9C"  # headings and accents in cv1–cv8

# Positions in EMU (914400 per inch; the slide is 12192000 × 6858000).
# Logo in the grey box right of the title, banner across the top of the
# title slide, photo in the box right of the title: as in cv1–cv8.
LOGO = ("zcu-logo.png", 10588752, 566928, 1609344, 1417320)
BRANDING = [
    ("Title Slide", "kke-banner.jpg", 0, 0, 12192000, 1553227),
    ("Title Slide", "title-photo.jpg", 9109166, 2569029, 3082834, 1726387),
    ("Title and Content", *LOGO),
    ("Two Content", *LOGO),
    ("Comparison", *LOGO),
    ("Content with Caption", *LOGO),
    ("Jenom nadpis", *LOGO),
    ("Section Header", "zcu-logo.png", 10588752, 2700000, 1609344, 1417320),
]

# Content area: left edge of the title, right edge and bottom of the cards
# in cv1–cv8.
LEFT, TOP, RIGHT, BOTTOM = 680322, 2336873, 11512296, 6355080
WIDTH, HEIGHT = RIGHT - LEFT, BOTTOM - TOP
GAP = 274320
COL = (WIDTH - GAP) // 2
COL2 = LEFT + COL + GAP
HEAD = 693135  # header boxes of "Comparison"
CAPTION = 1250000  # caption box of "Content with Caption"

# layout -> list of (placeholder selector, x, y, cx, cy, lvl1 font size or None)
LAYOUT_PATCHES = {
    "Title Slide": [
        ('type="ctrTitle"', None, None, None, None, 4800),
        ('type="subTitle"', None, None, None, None, 3600),
    ],
    "Title and Content": [('<p:ph idx="1"/>', LEFT, TOP, WIDTH, HEIGHT, None)],
    "Two Content": [
        ('idx="1"', LEFT, TOP, COL, HEIGHT, None),
        ('idx="2"', COL2, TOP, COL, HEIGHT, None),
    ],
    "Comparison": [
        ('idx="1"', LEFT, TOP, COL, HEAD, 2000),
        ('idx="2"', LEFT, TOP + HEAD, COL, HEIGHT - HEAD, None),
        ('idx="3"', COL2, TOP, COL, HEAD, 2000),
        ('idx="4"', COL2, TOP + HEAD, COL, HEIGHT - HEAD, None),
    ],
    "Content with Caption": [
        ('idx="2"', LEFT, TOP, WIDTH, CAPTION, 2000),
        ('<p:ph idx="1"/>', LEFT, TOP + CAPTION, WIDTH, HEIGHT - CAPTION, None),
    ],
}
# Placeholders pandoc would fill but the hand-made decks never showed.
LAYOUT_DROP = {"Title Slide": ['type="dt"']}

REL_IMAGE = "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image"


def rels_path(part):
    d, f = posixpath.split(part)
    return f"{d}/_rels/{f}.rels"


def text(files, name):
    return files[name].decode("utf-8")


def put(files, name, s):
    files[name] = s.encode("utf-8")


def strip_slides(files):
    """Remove slides and notes, and everything that pointed at them."""
    for name in [n for n in files if re.match(r"ppt/(slides|notesSlides)/", n)]:
        del files[name]

    pres = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", "", text(files, "ppt/presentation.xml"), flags=re.S)
    put(files, "ppt/presentation.xml", pres)

    prels = text(files, "ppt/_rels/presentation.xml.rels")
    prels = re.sub(r'<Relationship [^>]*Target="slides/[^"]*"[^>]*/>', "", prels)
    put(files, "ppt/_rels/presentation.xml.rels", prels)

    ct = text(files, "[Content_Types].xml")
    ct = re.sub(r'<Override PartName="/ppt/(slides|notesSlides)/[^"]*"[^>]*/>', "", ct)
    put(files, "[Content_Types].xml", ct)


def drop_unused_media(files):
    used = set()
    for name in files:
        if name.endswith(".rels"):
            base = posixpath.dirname(posixpath.dirname(name))
            for target in re.findall(r'Target="([^"]+)"', text(files, name)):
                used.add(posixpath.normpath(posixpath.join(base, target)))
    for name in [n for n in files if n.startswith("ppt/media/") and n not in used]:
        del files[name]


def layout_parts(files):
    out = {}
    for name in files:
        if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", name):
            m = re.search(r'<p:cSld name="([^"]*)"', text(files, name))
            if m:
                out[m.group(1)] = name
    return out


def media_name(files, asset):
    """Pandoc carries over only media named ppt/media/imageN.*; use a free N."""
    taken = [int(n) for n in re.findall(r"ppt/media/image(\d+)\.", " ".join(files))]
    return f"ppt/media/image{max(taken, default=0) + 1}{Path(asset).suffix}"


def add_picture(files, layout, asset, x, y, cx, cy, media_for):
    if asset not in media_for:
        media = media_name(files, asset)
        files[media] = (ASSETS / asset).read_bytes()
        media_for[asset] = media
        ext = Path(asset).suffix[1:].lower()
        mime = {"png": "image/png", "jpg": "image/jpeg", "jpeg": "image/jpeg"}[ext]
        ct = text(files, "[Content_Types].xml")
        if f'Extension="{ext}"' not in ct:
            put(files, "[Content_Types].xml", ct.replace("<Default ", f'<Default Extension="{ext}" ContentType="{mime}"/><Default ', 1))
    media = media_for[asset]

    rp = rels_path(layout)
    rels = text(files, rp)
    ids = [int(i) for i in re.findall(r'Id="rId(\d+)"', rels)]
    rid = f"rId{max(ids, default=0) + 1}"
    rels = rels.replace(
        "</Relationships>",
        f'<Relationship Id="{rid}" Type="{REL_IMAGE}" Target="../media/{posixpath.basename(media)}"/></Relationships>',
    )
    put(files, rp, rels)

    xml = text(files, layout)
    sid = max([int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', xml)], default=1) + 1
    pic = (
        f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{Path(asset).stem}"/>'
        f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr userDrawn="1"/></p:nvPicPr>'
        f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
        f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
    )
    # On top of everything: the layouts' coloured boxes sit underneath.
    xml = xml.replace("</p:spTree>", pic + "</p:spTree>", 1)
    put(files, layout, xml)


def find_placeholder(xml, selector):
    """First <p:sp> whose <p:ph .../> contains selector (or equals it, if
    selector is a whole <p:ph .../> tag)."""
    for m in re.finditer(r"<p:sp>.*?</p:sp>", xml, re.S):
        ph = re.search(r"<p:ph[^>]*/>", m.group(0))
        if ph and (ph.group(0) == selector if selector.startswith("<") else selector in ph.group(0)):
            return m
    return None


def patch_placeholder(xml, selector, x, y, cx, cy, size):
    m = find_placeholder(xml, selector)
    if m is None:
        raise KeyError(selector)
    sp = m.group(0)
    if x is not None:
        xfrm = f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
        if "<a:xfrm>" in sp:
            sp = re.sub(r"<a:xfrm>.*?</a:xfrm>", xfrm, sp, count=1, flags=re.S)
        elif "<p:spPr/>" in sp:
            sp = sp.replace("<p:spPr/>", f"<p:spPr>{xfrm}</p:spPr>", 1)
        else:
            sp = sp.replace("<p:spPr>", f"<p:spPr>{xfrm}", 1)
    if size is not None:
        if re.search(r"<a:lvl1pPr[^>]*>.*?<a:defRPr[^>]*sz=", sp, re.S):
            sp = re.sub(r'(<a:lvl1pPr[^>]*>.*?<a:defRPr[^>]*?)sz="\d+"', rf'\1sz="{size}"', sp, count=1, flags=re.S)
        elif "<a:lstStyle/>" in sp:
            sp = sp.replace("<a:lstStyle/>", f'<a:lstStyle><a:lvl1pPr><a:defRPr sz="{size}"/></a:lvl1pPr></a:lstStyle>', 1)
        else:
            raise ValueError(f"cannot set size on {selector}")
    return xml[: m.start()] + sp + xml[m.end():]


def drop_placeholder(xml, selector):
    m = find_placeholder(xml, selector)
    return xml if m is None else xml[: m.start()] + xml[m.end():]


def patch_theme(files):
    for name in files:
        if re.fullmatch(r"ppt/theme/theme\d+\.xml", name):
            xml = re.sub(
                r"<a:accent1>.*?</a:accent1>",
                f'<a:accent1><a:srgbClr val="{BLUE}"/></a:accent1>',
                text(files, name),
                flags=re.S,
            )
            put(files, name, xml)


def patch_master(files):
    """Body text 20/18 pt instead of 24/20: the decks are dense."""
    name = "ppt/slideMasters/slideMaster1.xml"
    xml = text(files, name)
    body = re.search(r"<p:bodyStyle>.*?</p:bodyStyle>", xml, re.S)
    style = body.group(0)
    for lvl, size in (("1", 2000), ("2", 1800)):
        style = re.sub(rf'(<a:lvl{lvl}pPr[^>]*>.*?<a:defRPr[^>]*?)sz="\d+"', rf'\1sz="{size}"', style, count=1, flags=re.S)
    put(files, name, xml[: body.start()] + style + xml[body.end():])


def main(src, out):
    with zipfile.ZipFile(src) as zin:
        infos = {i.filename: i for i in zin.infolist()}
        files = {n: zin.read(n) for n in infos}

    found = set()
    for name in list(files):
        if re.fullmatch(r"ppt/slideLayouts/slideLayout\d+\.xml", name):
            xml = text(files, name)
            m = re.search(r'<p:cSld name="([^"]*)"', xml)
            if m and m.group(1) in RENAME:
                new = RENAME[m.group(1)]
                found.add(new)
                put(files, name, xml.replace(f'<p:cSld name="{m.group(1)}"', f'<p:cSld name="{new}"', 1))
    missing = set(RENAME.values()) - found
    if missing:
        sys.exit(f"missing layouts: {', '.join(sorted(missing))}")

    strip_slides(files)
    drop_unused_media(files)

    layouts = layout_parts(files)
    media_for = {}
    for name, *pic in BRANDING:
        if name not in layouts:
            sys.exit(f"missing layout for branding: {name}")
        add_picture(files, layouts[name], *pic, media_for)
    for name, patches in LAYOUT_PATCHES.items():
        xml = text(files, layouts[name])
        for patch in patches:
            xml = patch_placeholder(xml, *patch)
        for selector in LAYOUT_DROP.get(name, []):
            xml = drop_placeholder(xml, selector)
        put(files, layouts[name], xml)
    patch_theme(files)
    patch_master(files)

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        # [Content_Types].xml first, as Office writes it.
        for name in sorted(files, key=lambda n: n != "[Content_Types].xml"):
            zout.writestr(infos.get(name, name), files[name])

    for name in sorted(found):
        print("layout:", name)
    print(f"{out}: {Path(out).stat().st_size // 1024} KiB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
