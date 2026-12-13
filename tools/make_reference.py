#!/usr/bin/env python3
"""Build the Quarto/pandoc reference-doc in the official FST ZČU style.

Starts from pandoc's own default reference.pptx (its layouts already have the
English names pandoc looks for) and replaces the master, the layouts, the
theme colours and the fonts.

Where the style comes from:
- "FST-vzor prezentace 16x9.pptx", the faculty's own template, linked from
  https://www.fst.zcu.cz/cs/Students/ : grey title band, Arial, triangle
  bullets, FAKULTA STROJNÍ / WWW.FST.ZCU.CZ in the footer, title slide with
  the logo on a soft gradient, centred blue title and a thin blue line.
- Logomanuál ZČU valid from 15 Aug 2025 (https://www.zcu.cz/cs/University/Media/):
  the FST blue and grey. The template (2015) still has an older blue.
- The logo is the one on fst.zcu.cz.

Differences from the faculty template, because the decks are dense: body text
20/18 pt instead of 24/22, the content area starts higher, and the course name
and slide number are always in the footer.

usage: make_reference.py OUT.pptx      (needs `quarto` on PATH)
"""
import io
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "templates" / "assets"

FST = "008ECF"   # faculty blue (manual 4.8)
ZCU = "0047C7"   # university blue (manual 3.1); links, darker on white
GREY = "808080"
LIGHT = "BBBDC7"  # faculty grey (manual 4.8)
FONT = "Arial"
FOOTER = "KKE/CE – Člověk a energie"
DEPARTMENT = "Katedra energetických strojů a zařízení"

THEME = {"dk2": "4D4D4D", "lt2": "EDEDED", "accent1": FST, "accent2": ZCU,
         "accent3": GREY, "accent4": LIGHT, "accent5": "3FB2D2", "accent6": "4D4D4D",
         "hlink": ZCU, "folHlink": ZCU}

# EMU, 914400 per inch
W, H = 12192000, 6858000
LEFT = 268560  # text starts 91440 further in, at the template's 360000
RIGHT = W - LEFT
WIDTH = RIGHT - LEFT
BAND = 1080000
TOP, BOTTOM = 1260000, 6130000
HEIGHT = BOTTOM - TOP
GAP = 300000
COL = (WIDTH - GAP) // 2
COL2 = LEFT + COL + GAP
HEAD = 560000      # header boxes of "Comparison"
CAPTION = 1280000  # text above the table or picture in "Content with Caption"

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HEADER = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'


def scheme(color, lum=None):
    mod = f'<a:lumMod val="{lum}"/>' if lum else ""
    return f'<a:schemeClr val="{color}">{mod}</a:schemeClr>'


def table_style():
    """"Medium Style 2 - Accent 1", which pandoc's tables refer to. Spelled out
    because LibreOffice needs the definition to make the header bold."""
    def fill(tint=None):
        t = f'<a:tint val="{tint}"/>' if tint else ""
        return f'<a:fill><a:solidFill><a:schemeClr val="accent1">{t}</a:schemeClr></a:solidFill></a:fill>'

    def line(side, w=12700):
        return f'<a:{side}><a:ln w="{w}" cmpd="sng"><a:solidFill><a:schemeClr val="lt1"/></a:solidFill></a:ln></a:{side}>'

    def txt(color, b=""):
        return f'<a:tcTxStyle{b}><a:fontRef idx="minor"><a:prstClr val="black"/></a:fontRef><a:schemeClr val="{color}"/></a:tcTxStyle>'

    borders = "".join(map(line, ("left", "right", "top", "bottom", "insideH", "insideV")))
    guid = "{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"
    return (f'{HEADER}<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{guid}">'
            f'<a:tblStyle styleId="{guid}" styleName="Medium Style 2 - Accent 1">'
            f'<a:wholeTbl>{txt("dk1")}<a:tcStyle><a:tcBdr>{borders}</a:tcBdr>{fill(20000)}</a:tcStyle></a:wholeTbl>'
            f'<a:band1H><a:tcStyle><a:tcBdr/>{fill(40000)}</a:tcStyle></a:band1H>'
            f'<a:firstRow>{txt("lt1", ' b="on"')}<a:tcStyle><a:tcBdr>{line("bottom", 38100)}</a:tcBdr>{fill()}</a:tcStyle></a:firstRow>'
            f'</a:tblStyle></a:tblStyleLst>')


class Shapes:
    """Collects the shapes of one slide tree and the images they use."""

    def __init__(self):
        self.xml, self.images, self.n = [], [], 1

    def _id(self):
        self.n += 1
        return self.n

    @staticmethod
    def _xfrm(box):
        x, y, cx, cy = box
        return f'<a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'

    def rect(self, box, color="accent1", lum=None):
        i = self._id()
        self.xml.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Rect {i}"/><p:cNvSpPr/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr>{self._xfrm(box)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
            f'<a:solidFill>{scheme(color, lum)}</a:solidFill><a:ln><a:noFill/></a:ln></p:spPr>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="cs-CZ"/></a:p></p:txBody></p:sp>')

    def label(self, box, content, size, align="l", color="accent3"):
        i = self._id()
        rpr = (f'lang="cs-CZ" sz="{size}"><a:solidFill><a:schemeClr val="{color}"/></a:solidFill>')
        run = (f'<a:fld id="{{B6F15528-21DE-4FAA-801E-634DDDAF4B2B}}" type="slidenum"><a:rPr {rpr}</a:rPr><a:t>‹#›</a:t></a:fld>'
               if content is None else f'<a:r><a:rPr {rpr}</a:rPr><a:t>{content}</a:t></a:r>')
        self.xml.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Label {i}"/><p:cNvSpPr txBox="1"/><p:nvPr userDrawn="1"/></p:nvSpPr>'
            f'<p:spPr>{self._xfrm(box)}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" anchor="ctr"/><a:lstStyle/><a:p><a:pPr algn="{align}"/>{run}</a:p></p:txBody></p:sp>')

    def image(self, asset, x, y, height):
        data = (ASSETS / asset).read_bytes()
        w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")  # PNG header
        i = self._id()
        self.images.append(asset)
        self.xml.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="{Path(asset).stem}" descr="Fakulta strojní ZČU"/>'
            f'<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr userDrawn="1"/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="rIdImg{len(self.images)}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr>{self._xfrm((x, y, height * w // h, height))}<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')

    def ph(self, attrs, box, anchor="t", style=""):
        i = self._id()
        self.xml.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Placeholder {i}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph {attrs}/></p:nvPr></p:nvSpPr><p:spPr>{self._xfrm(box)}</p:spPr>'
            f'<p:txBody><a:bodyPr anchor="{anchor}"><a:normAutofit/></a:bodyPr><a:lstStyle>{style}</a:lstStyle>'
            f'<a:p><a:r><a:rPr lang="cs-CZ"/><a:t>Text</a:t></a:r></a:p></p:txBody></p:sp>')

    def tree(self):
        return ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/>'
                + "".join(self.xml) + "</p:spTree>")


def level(n, size, *, bold=False, color="tx1", align="l", bullet=None, mar=0, indent=0, before=600):
    bu = (f'<a:buClr><a:schemeClr val="accent1"/></a:buClr><a:buSzPct val="80000"/>'
          f'<a:buFont typeface="Arial"/><a:buChar char="{bullet}"/>' if bullet else "<a:buNone/>")
    return (f'<a:lvl{n}pPr marL="{mar}" indent="{indent}" algn="{align}" defTabSz="914400" rtl="0" eaLnBrk="1" latinLnBrk="0" hangingPunct="1">'
            f'<a:lnSpc><a:spcPct val="90000"/></a:lnSpc><a:spcBef><a:spcPts val="{before}"/></a:spcBef>{bu}'
            f'<a:defRPr sz="{size}" b="{int(bold)}" kern="1200"><a:solidFill><a:schemeClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/><a:cs typeface="+mn-cs"/></a:defRPr></a:lvl{n}pPr>')


# Title and section slides: white centre, light grey towards the edges.
GRADIENT = ('<p:bg><p:bgPr><a:gradFill><a:gsLst>'
            f'<a:gs pos="0">{scheme("bg1")}</a:gs><a:gs pos="100000">{scheme("bg1", 95000)}</a:gs></a:gsLst>'
            '<a:path path="circle"><a:fillToRect l="50000" t="50000" r="50000" b="50000"/></a:path></a:gradFill>'
            '<a:effectLst/></p:bgPr></p:bg>')


def content_slide():
    s = Shapes()
    s.ph('type="title"', (LEFT, 0, WIDTH, BAND), "ctr")
    return s


def cover(title, subtitle):
    s = Shapes()
    s.image("fst-logo.png", 500000, 480000, 870000)
    s.ph(title, (LEFT, 2000000, WIDTH, 1440000), "b", level(1, 5400, color="accent1", align="ctr", before=0))
    s.ph(subtitle, (LEFT, 3620000, WIDTH, 1950000), "t", level(1, 2800, align="ctr", before=300))
    s.rect((0, 5760000, W, 10800))
    s.label((LEFT, 5900000, WIDTH, 500000), DEPARTMENT, 2000, "ctr", "tx1")
    return s


def layouts():
    plain = level(1, 2000)
    yield "Title Slide", "title", cover('type="ctrTitle"', 'type="subTitle" idx="1"')

    s = content_slide()
    s.ph('idx="1"', (LEFT, TOP, WIDTH, HEIGHT))
    yield "Title and Content", "obj", s

    yield "Section Header", "secHead", cover('type="title"', 'type="body" idx="1"')

    s = content_slide()
    s.ph('sz="half" idx="1"', (LEFT, TOP, COL, HEIGHT))
    s.ph('sz="half" idx="2"', (COL2, TOP, COL, HEIGHT))
    yield "Two Content", "twoObj", s

    s = content_slide()
    s.ph('type="body" idx="1"', (LEFT, TOP, COL, HEAD), "b", level(1, 2000, bold=True))
    s.ph('sz="half" idx="2"', (LEFT, TOP + HEAD, COL, HEIGHT - HEAD))
    s.ph('type="body" sz="quarter" idx="3"', (COL2, TOP, COL, HEAD), "b", level(1, 2000, bold=True))
    s.ph('sz="quarter" idx="4"', (COL2, TOP + HEAD, COL, HEIGHT - HEAD))
    yield "Comparison", "twoTxTwoObj", s

    yield "Title Only", "titleOnly", content_slide()
    yield "Blank", "blank", Shapes()

    s = content_slide()
    s.ph('idx="1"', (LEFT, TOP + CAPTION, WIDTH, HEIGHT - CAPTION))
    s.ph('type="body" sz="half" idx="2"', (LEFT, TOP, WIDTH, CAPTION), "t", plain)
    yield "Content with Caption", "objTx", s


def master(n_layouts):
    s = Shapes()
    s.rect((0, 0, W, BAND), "bg1", 95000)
    s.ph('type="title"', (LEFT, 0, WIDTH, BAND), "ctr")
    s.ph('type="body" idx="1"', (LEFT, TOP, WIDTH, HEIGHT))
    s.image("fst-footer-left.png", 330000, 6309000, 310000)
    s.label((3033240, 6284000, 6165981, 360000), FOOTER, 1200, "ctr")
    s.label((8700000, 6284000, 700000, 360000), None, 1200, "r")
    s.image("fst-footer-right.png", W - 330000 - 310000 * 1004 // 119, 6309000, 310000)
    body = (level(1, 2000, bullet="►", mar=342900, indent=-342900)
            + level(2, 1800, bullet="•", mar=685800, indent=-285750, before=400)
            + "".join(level(i, 1600, bullet="•", mar=685800 + 300000 * (i - 2), indent=-285750, before=300) for i in range(3, 10)))
    ids = "".join(f'<p:sldLayoutId id="{2147483649 + i}" r:id="rId{i + 1}"/>' for i in range(n_layouts))
    xml = (f'{HEADER}<p:sldMaster {NS}><p:cSld><p:bg><p:bgPr><a:solidFill><a:schemeClr val="bg1"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
           f'{s.tree()}</p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
           f'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/><p:sldLayoutIdLst>{ids}</p:sldLayoutIdLst>'
           f'<p:txStyles><p:titleStyle>{level(1, 2800, before=0)}</p:titleStyle><p:bodyStyle>{body}</p:bodyStyle>'
           f'<p:otherStyle>{"".join(level(i, 1800, before=0) for i in range(1, 10))}</p:otherStyle></p:txStyles></p:sldMaster>')
    return xml, s.images


def rels(entries):
    return (f'{HEADER}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            + "".join(f'<Relationship Id="{i}" Type="{REL}/{t}" Target="{target}"/>' for i, t, target in entries)
            + "</Relationships>")


def main(out):
    base = subprocess.run(["quarto", "pandoc", "--print-default-data-file", "reference.pptx"],
                          check=True, capture_output=True).stdout
    with zipfile.ZipFile(io.BytesIO(base)) as z:
        files = {n: z.read(n) for n in z.namelist()}

    # Slides of a reference-doc are ignored; drop them and the old layouts.
    dropped = re.compile(r"ppt/(slides|notesSlides|slideLayouts|slideMasters)/")
    files = {n: d for n, d in files.items() if not dropped.match(n)}

    def edit(name, *subs):
        s = files[name].decode("utf-8")
        for pat, new in subs:
            s, n = re.subn(pat, new, s, flags=re.S)
            if not n:
                sys.exit(f"{name}: nothing matches {pat}")
        files[name] = s.encode("utf-8")

    # Pandoc keeps only media named imageN.*
    media = {}

    def image_rels(images):
        for a in images:
            if a not in media:
                media[a] = f"image{len(media) + 1}{Path(a).suffix}"
                files[f"ppt/media/{media[a]}"] = (ASSETS / a).read_bytes()
        return [(f"rIdImg{i}", "image", f"../media/{media[a]}") for i, a in enumerate(images, 1)]

    built = list(layouts())
    overrides = ""
    for i, (name, kind, s) in enumerate(built, 1):
        part = f"ppt/slideLayouts/slideLayout{i}.xml"
        hide = ' showMasterSp="0"' if kind in ("title", "secHead") else ""
        files[part] = (f'{HEADER}<p:sldLayout {NS}{hide} type="{kind}" preserve="1"><p:cSld name="{name}">{GRADIENT if hide else ""}{s.tree()}</p:cSld>'
                       f'<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>').encode("utf-8")
        files[f"ppt/slideLayouts/_rels/slideLayout{i}.xml.rels"] = rels(
            [("rId1", "slideMaster", "../slideMasters/slideMaster1.xml")] + image_rels(s.images)).encode()
        overrides += (f'<Override PartName="/{part}" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>')

    xml, images = master(len(built))
    files["ppt/slideMasters/slideMaster1.xml"] = xml.encode("utf-8")
    files["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = rels(
        [(f"rId{i}", "slideLayout", f"../slideLayouts/slideLayout{i}.xml") for i in range(1, len(built) + 1)]
        + [("rIdTheme", "theme", "../theme/theme1.xml")] + image_rels(images)).encode()

    files["ppt/tableStyles.xml"] = table_style().encode("utf-8")

    edit("[Content_Types].xml",
         (r'<Override PartName="/ppt/(?:slides|notesSlides|slideLayouts)/[^"]*"[^>]*/>', ""),
         (r"</Types>", overrides + "</Types>"))
    if b'Extension="png"' not in files["[Content_Types].xml"]:
        edit("[Content_Types].xml", (r"(<Types[^>]*>)", r'\1<Default Extension="png" ContentType="image/png"/>'))
    edit("ppt/_rels/presentation.xml.rels", (r'<Relationship [^>]*Target="slides/[^"]*"[^>]*/>', ""))
    edit("ppt/presentation.xml",
         (r"<p:sldIdLst>.*?</p:sldIdLst>", ""),
         (r"<p:sldSz[^>]*/>", f'<p:sldSz cx="{W}" cy="{H}"/>'))
    edit("ppt/theme/theme1.xml",
         *((rf"<a:{k}>.*?</a:{k}>", f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>') for k, v in THEME.items()),
         (r'(<a:(?:major|minor)Font><a:latin typeface=")[^"]*"[^>]*/>', rf'\g<1>{FONT}"/>'))

    Path(out).parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        # [Content_Types].xml first, as Office writes it; fixed dates keep git diffs quiet.
        for name in sorted(files, key=lambda n: (n != "[Content_Types].xml", n)):
            z.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), files[name], zipfile.ZIP_DEFLATED)
    print(f"{out}: {Path(out).stat().st_size // 1024} KiB")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
