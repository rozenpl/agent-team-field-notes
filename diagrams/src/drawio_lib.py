"""Малый генератор файлов draw.io: единая палитра и стили для всех схем.

Подписи - обычный текст (html=0): так SVG рисуется в любом просмотрщике без foreignObject.
"""
from xml.sax.saxutils import escape

FONT = "Segoe UI"
TEXT = "#2B2F33"
MUTED = "#5F6B76"

# Спокойная палитра: (заливка, обводка)
PAL = {
    "vladelec": ("#F7EBD3", "#C29A55"),   # владелец
    "glavnyj": ("#DCE8F5", "#5B82B5"),    # главный агент
    "ispoln": ("#E2F0DE", "#6E9E5A"),     # исполнители
    "revyu": ("#ECE4F5", "#8A6BAE"),      # ревьюеры
    "disp": ("#EEF0F3", "#7A8590"),         # диспетчер и сторожа
    "uzel": ("#DCEFEC", "#4C948D"),       # узлы и хранилища
    "vorota": ("#FBEFD9", "#C48A1C"),     # ворота и проверки
    "vozvrat": ("#F7E0DD", "#B5564E"),    # возвраты и отказы
    "kanal": ("#F4F5F7", "#A3ACB5"),      # каналы и служебное
    "belyj": ("#FFFFFF", "#A3ACB5"),
}

BOX = ("rounded=1;html=0;arcSize={arc};fontFamily=" + FONT +
       ";fontSize={fs};fontColor=" + TEXT + ";fillColor={fill};strokeColor={stroke};strokeWidth=1.3;"
       "spacingLeft=8;spacingRight=8;spacingTop=4;spacingBottom=4;align={align};verticalAlign={valign};fontStyle={fst};")

EDGE = ("edgeStyle=orthogonalEdgeStyle;rounded=1;html=0;endArrow=block;endFill=1;endSize=7;"
        "fontFamily=" + FONT + ";fontSize=11;fontColor=#4A545E;labelBackgroundColor=#FFFFFF;"
        "strokeColor={color};strokeWidth={w};dashed={dashed};jettySize=auto;orthogonalLoop=1;")

EDGE_KIND = {
    "main": ("#5F6B76", 1.6, 0),
    "vozvrat": ("#B5564E", 1.4, 1),
    "sluzh": ("#9AA3AD", 1.2, 1),
    "dannye": ("#4C948D", 1.4, 0),
}


def perenos(value, style, w):
    """Ручной перенос строк: без whiteSpace=wrap draw.io пишет в SVG обычный текст, а не картинки."""
    import re, textwrap
    m = re.search(r"fontSize=(\d+)", style)
    fs = int(m.group(1)) if m else 12
    if "rhombus" in style:
        w = w * 0.6
    width = max(8, int((w - 20) / (fs * 0.56)))
    out = []
    for line in value.split("\n"):
        if len(line) <= width:
            out.append(line)
        else:
            lead = "  " if line.startswith("•") else ""
            out.extend(textwrap.wrap(line, width, subsequent_indent=lead) or [""])
    return "\n".join(out)


class Diagram:
    def __init__(self, name, width, height):
        self.name, self.w, self.h = name, width, height
        self.cells = []
        self.n = 0

    def _id(self, cid):
        if cid:
            return cid
        self.n += 1
        return f"c{self.n}"

    def _add(self, cid, value, style, x, y, w, h, parent="1"):
        cid = self._id(cid)
        value = perenos(value, style, w)
        v = escape(value, {'"': "&quot;", "\n": "&#xa;"})
        self.cells.append(
            f'<mxCell id="{cid}" value="{v}" style="{style}" vertex="1" parent="{parent}">'
            f'<mxGeometry x="{x}" y="{y}" width="{w}" height="{h}" as="geometry"/></mxCell>')
        return cid

    def box(self, x, y, w, h, text, kind="belyj", cid=None, fs=13, bold=False, arc=12,
            align="center", valign="middle", extra=""):
        fill, stroke = PAL[kind]
        st = BOX.format(arc=arc, fs=fs, fill=fill, stroke=stroke, align=align, valign=valign,
                        fst=1 if bold else 0) + extra
        return self._add(cid, text, st, x, y, w, h)

    def group(self, x, y, w, h, title, kind, cid=None, fs=14):
        fill, stroke = PAL[kind]
        st = ("rounded=1;arcSize=3;html=0;fontFamily=" + FONT + f";fontSize={fs};fontStyle=1;"
              f"fontColor={TEXT};fillColor={fill};strokeColor={stroke};strokeWidth=1.3;opacity=100;"
              "align=left;verticalAlign=top;spacingLeft=14;spacingTop=8;")
        return self._add(cid, title, st, x, y, w, h)

    def pill(self, x, y, w, h, text, kind, cid=None, fs=13):
        return self.box(x, y, w, h, text, kind, cid=cid, fs=fs, arc=50)

    def romb(self, x, y, w, h, text, kind="vorota", cid=None, fs=12):
        fill, stroke = PAL[kind]
        st = ("rhombus;html=0;fontFamily=" + FONT + f";fontSize={fs};fontColor={TEXT};"
              f"fillColor={fill};strokeColor={stroke};strokeWidth=1.3;")
        return self._add(cid, text, st, x, y, w, h)

    def dot(self, x, y, d=22, cid=None):
        st = "ellipse;html=0;fillColor=#5F6B76;strokeColor=#5F6B76;"
        return self._add(cid, "", st, x, y, d, d)

    def text(self, x, y, w, h, text, fs=12, bold=False, color=MUTED, align="left", cid=None):
        st = ("text;html=0;fontFamily=" + FONT + f";fontSize={fs};fontColor={color};"
              f"align={align};verticalAlign=top;fontStyle={1 if bold else 0};")
        return self._add(cid, text, st, x, y, w, h)

    def title(self, text, sub=None):
        self.text(30, 18, self.w - 60, 32, text, fs=22, bold=True, color=TEXT)
        if sub:
            self.text(30, 52, self.w - 60, 24, sub, fs=13, color=MUTED)

    def edge(self, src, tgt, label="", kind="main", pts=None, ex=None, ey=None, nx=None, ny=None,
             extra="", cid=None):
        color, w, dashed = EDGE_KIND[kind]
        st = EDGE.format(color=color, w=w, dashed=dashed)
        if ex is not None:
            st += f"exitX={ex};exitY={ey};exitDx=0;exitDy=0;"
        if nx is not None:
            st += f"entryX={nx};entryY={ny};entryDx=0;entryDy=0;"
        st += extra
        cid = self._id(cid)
        v = escape(label, {'"': "&quot;", "\n": "&#xa;"})
        geo = '<mxGeometry relative="1" as="geometry">'
        if pts:
            geo += '<Array as="points">' + "".join(f'<mxPoint x="{px}" y="{py}"/>' for px, py in pts) + "</Array>"
        geo += "</mxGeometry>"
        self.cells.append(f'<mxCell id="{cid}" value="{v}" style="{st}" edge="1" parent="1" '
                          f'source="{src}" target="{tgt}">{geo}</mxCell>')
        return cid

    def save(self, path):
        body = "".join(self.cells)
        xml = (f'<mxfile host="drawio-gen"><diagram id="{self.name}" name="{self.name}">'
               f'<mxGraphModel dx="{self.w}" dy="{self.h}" grid="1" gridSize="10" guides="1" tooltips="1" '
               f'connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="{self.w}" '
               f'pageHeight="{self.h}" background="#FFFFFF" math="0" shadow="0"><root>'
               f'<mxCell id="0"/><mxCell id="1" parent="0"/>{body}</root></mxGraphModel></diagram></mxfile>')
        with open(path, "w", encoding="utf-8") as f:
            f.write(xml)
