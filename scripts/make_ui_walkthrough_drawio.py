"""
Generates a native draw.io (.drawio) source for the UI walkthrough
figure, geometrically matching fig_ui_walkthrough.png.
"""
S = 7.0
CANVAS_H = 78

_id = [2000]
def nid():
    _id[0] += 1
    return f"u{_id[0]}"

cells = []

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;"))

def T(x, y, w, h):
    X = x * S
    Y = (CANVAS_H - (y + h)) * S
    return X, Y, w * S, h * S

def vertex(x, y, w, h, label, style, cid=None):
    cid = cid or nid()
    X, Y, W, H = T(x, y, w, h)
    cells.append(f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" vertex="1" parent="1">'
                 f'<mxGeometry x="{X:.1f}" y="{Y:.1f}" width="{W:.1f}" height="{H:.1f}" as="geometry"/></mxCell>')
    return cid

def free_edge(x1, y1, x2, y2, label="", style="", cid=None, curved=False):
    cid = cid or nid()
    X1, Y1 = x1 * S, (CANVAS_H - y1) * S
    X2, Y2 = x2 * S, (CANVAS_H - y2) * S
    cells.append(f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" edge="1" parent="1">'
                 f'<mxGeometry relative="1" as="geometry">'
                 f'<mxPoint x="{X1:.1f}" y="{Y1:.1f}" as="sourcePoint"/>'
                 f'<mxPoint x="{X2:.1f}" y="{Y2:.1f}" as="targetPoint"/>'
                 f'</mxGeometry></mxCell>')
    return cid

SIDEBAR = "#2B3A4C"; BG = "#F3F4F6"; BORDER = "#D6D9DD"; RED = "#E24A5F"
BLUE = "#2E7BDB"; TEXT = "#26313F"; TEXTLT = "#8B95A1"; GREEN = "#3FBF8F"

PANEL = f"rounded=0;whiteSpace=wrap;html=1;fillColor={BG};strokeColor={BORDER};verticalAlign=top;align=left;fontSize=9;spacingLeft=4;spacingTop=4;"
BODY  = "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D6D9DD;verticalAlign=top;align=left;"
SIDE  = f"rounded=0;whiteSpace=wrap;html=1;fillColor={SIDEBAR};strokeColor={SIDEBAR};fontColor=#FFFFFF;align=left;verticalAlign=top;fontSize=7;spacingLeft=3;spacingTop=6;"
FIELD = "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D6D9DD;align=left;spacingLeft=4;fontSize=8;fontColor=#8B95A1;"
BTN   = f"rounded=0;whiteSpace=wrap;html=1;fillColor={RED};strokeColor={RED};fontColor=#FFFFFF;fontStyle=1;fontSize=8.5;align=center;"
LIST  = "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D6D9DD;align=left;verticalAlign=top;fontSize=7.5;spacingLeft=5;spacingTop=3;"
STEP  = "ellipse;whiteSpace=wrap;html=1;fillColor=#26313F;strokeColor=#26313F;fontColor=#FFFFFF;fontStyle=1;fontSize=11;"
CAP   = "text;html=1;align=center;verticalAlign=middle;fontStyle=1;fontSize=9;"

PW, PH = 20, 17
gapx, gapy = 3, 6
row1_y, row2_y = 26, 26-PH-gapy
col_x = [2, 2+PW+gapx, 2+2*(PW+gapx)]

SENSOR_LIST = "Select all\nTemperature\nDissolved Oxygen (DO)\npH\nSalinity\nTurbidity\nChlorophyll\nSea Level"
LOC_LIST = "Select all\nZhoushan\nShinghai\nBiejang"

def panel(x, y, title):
    vertex(x, y, PW, PH, "", PANEL)
    vertex(x, y, PW*0.16, PH, "&#9737; Dashboard<br><br>&#9686; Charts", SIDE)
    bx, bw = x+PW*0.16+0.4, PW-PW*0.16-0.8
    by, bh = y+0.8, PH-1.6
    vertex(bx, by, bw, bh, "", BODY)
    vertex(bx, by+bh-1.6, bw, 1.6, f"<b>Perform Data Analytics</b>", "text;html=1;align=left;verticalAlign=middle;fontSize=6.5;fontColor=#8B95A1;spacingLeft=3;")
    return bx, by, bw, bh

def step_and_caption(x, y, n, cap):
    vertex(x-1.6, y+PH+0.2, 2.6, 2.6, str(n), STEP)
    vertex(x, y-2.6, PW, 2.0, esc(cap), CAP)

# Panel 1
bx,by,bw,bh = panel(col_x[0], row1_y, "p1")
vertex(bx+0.4, by+bh-4.0, bw-0.8, 1.6, "&#9899; Current Data", "text;html=1;align=left;fontSize=7;spacingLeft=2;")
vertex(bx+0.4, by+bh-5.6, bw-0.8, 1.6, "&#9711; Historical Data", "text;html=1;align=left;fontSize=7;fontColor=#8B95A1;spacingLeft=2;")
vertex(bx+0.4, by+bh-8.2, bw-0.8, 1.8, "None selected  &#9660;", FIELD)
vertex(bx+0.4, by+bh-10.4, bw-0.8, 1.8, "None selected  &#9660;", FIELD)
vertex(bx+0.4, by+bh-13.4, bw-0.8, 2.0, "View Analytics", BTN)
step_and_caption(col_x[0], row1_y, 1, "Select analytics mode")

# Panel 2
bx,by,bw,bh = panel(col_x[1], row1_y, "p2")
vertex(bx+0.4, by+bh-4.0, bw-0.8, 1.6, "&#9711; Current Data", "text;html=1;align=left;fontSize=7;fontColor=#8B95A1;spacingLeft=2;")
vertex(bx+0.4, by+bh-5.6, bw-0.8, 1.6, "&#9899; Historical Data", "text;html=1;align=left;fontSize=7;fontStyle=1;spacingLeft=2;")
vertex(bx+0.4, by+bh-7.8, bw-0.8, 1.8, "4/08 05:00 PM &#8211; 5/25 01:00 AM",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#2E7BDB;strokeWidth=1.4;align=left;spacingLeft=3;fontSize=6.5;")
vertex(bx+0.4, by+bh-14.5, bw-0.8, 6.5, "Apr 2021        May 2021\n(calendar date-range picker)", LIST)
vertex(bx+bw-6.0, by+bh-15.6, 4.8, 1.6, "Apply", "rounded=0;whiteSpace=wrap;html=1;fillColor=#2E7BDB;strokeColor=#2E7BDB;fontColor=#FFFFFF;fontSize=6.5;")
step_and_caption(col_x[1], row1_y, 2, "Choose date/time range (historical)")

# Panel 3
bx,by,bw,bh = panel(col_x[2], row1_y, "p3")
vertex(bx+0.4, by+bh-4.0, bw-0.8, 1.6, "&#9711; Current Data", "text;html=1;align=left;fontSize=7;fontColor=#8B95A1;spacingLeft=2;")
vertex(bx+0.4, by+bh-5.6, bw-0.8, 1.6, "&#9899; Historical Data", "text;html=1;align=left;fontSize=7;fontStyle=1;spacingLeft=2;")
vertex(bx+0.4, by+bh-7.8, bw-0.8, 1.8, "4/08 05:00 PM &#8211; 5/25 01:00 AM", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-9.8, bw-0.8, 8.6, SENSOR_LIST, LIST)
vertex(bx+0.6, by+bh-9.8-2.4, bw-1.2, 1.1, "&#9745; Temperature",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#2E7BDB;strokeColor=#2E7BDB;fontColor=#FFFFFF;fontSize=6.5;align=left;spacingLeft=3;fontStyle=1;")
step_and_caption(col_x[2], row1_y, 3, "Select primary sensor(s)")

# Panel 4
bx,by,bw,bh = panel(col_x[0], row2_y, "p4")
vertex(bx+0.4, by+bh-4.0, bw-0.8, 1.6, "&#9711; Current Data", "text;html=1;align=left;fontSize=7;fontColor=#8B95A1;spacingLeft=2;")
vertex(bx+0.4, by+bh-5.6, bw-0.8, 1.6, "&#9899; Historical Data", "text;html=1;align=left;fontSize=7;fontStyle=1;spacingLeft=2;")
vertex(bx+0.4, by+bh-7.8, bw-0.8, 1.8, "4/08 05:00 PM &#8211; 5/25 01:00 AM", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-9.8, bw-0.8, 1.8, "pH, Salinity  &#9660;", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-11.8, bw-0.8, 9.5, SENSOR_LIST, LIST)
vertex(bx+0.6, by+bh-11.8-4.1, bw-1.2, 2.0, "pH\nSalinity  (marked)",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFF6B0;strokeColor=none;fontSize=6.5;align=left;spacingLeft=3;")
vertex(bx+0.6, by+bh-11.8-7.6, bw-1.2, 1.1, "&#9745; Chlorophyll",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;strokeColor=#D6D9DD;fontColor=#2E7BDB;fontSize=6.5;align=left;spacingLeft=3;fontStyle=1;")
step_and_caption(col_x[0], row2_y, 4, "Select correlated sensor(s)")

# Panel 5
bx,by,bw,bh = panel(col_x[1], row2_y, "p5")
vertex(bx+0.4, by+bh-3.4, bw-0.8, 1.8, "4/08 05:00 PM &#8211; 5/25 01:00 AM", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-5.4, (bw-1.0)/2, 1.8, "pH, Salinity", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4+(bw-1.0)/2+0.2, by+bh-5.4, (bw-1.0)/2, 1.8, "DO, Chlorophyll", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-7.4, bw-0.8, 1.8, "None selected  &#9660;", FIELD)
vertex(bx+0.4, by+bh-9.4, bw-0.8, 5.4, LOC_LIST, LIST)
vertex(bx+0.6, by+bh-9.4-3.3, bw-1.2, 1.1, "&#9745; Shinghai",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;fontColor=#2E7BDB;strokeColor=#D6D9DD;fontSize=6.5;align=left;spacingLeft=3;fontStyle=1;")
vertex(bx+0.6, by+bh-9.4-4.6, bw-1.2, 1.1, "&#9745; Biejang",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#FFFFFF;fontColor=#2E7BDB;strokeColor=#D6D9DD;fontSize=6.5;align=left;spacingLeft=3;fontStyle=1;")
step_and_caption(col_x[1], row2_y, 5, "Select location(s)")

# Panel 6
bx,by,bw,bh = panel(col_x[2], row2_y, "p6")
vertex(bx+0.4, by+bh-3.4, bw-0.8, 1.8, "4/08 05:00 PM &#8211; 5/25 01:00 AM", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-5.4, (bw-1.0)/2, 1.8, "pH, Salinity", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4+(bw-1.0)/2+0.2, by+bh-5.4, (bw-1.0)/2, 1.8, "DO, Chlorophyll", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-7.4, bw-0.8, 1.8, "Shinghai, Biejang", FIELD.replace("fontColor=#8B95A1;", "fontColor=#26313F;"))
vertex(bx+0.4, by+bh-10.0, bw-0.8, 2.1, "View Analytics", BTN)
vertex(bx+bw*0.2, by+bh-15.0, bw*0.6, 3.6, "&#9612;&#9611;&#9613;&#9614;&#9612; (result chart)",
       "rounded=0;whiteSpace=wrap;html=1;fillColor=#EAF2FD;strokeColor=#2E7BDB;fontSize=6.5;align=center;fontColor=#2E7BDB;")
step_and_caption(col_x[2], row2_y, 6, "Run analytics & view result")

# Flow arrows
FLOW = "endArrow=block;html=1;strokeWidth=1.6;"
mid1 = row1_y + PH/2
mid2 = row2_y + PH/2
free_edge(col_x[0]+PW+0.2, mid1, col_x[1]-0.2, mid1, "", FLOW)
free_edge(col_x[1]+PW+0.2, mid1, col_x[2]-0.2, mid1, "", FLOW)
free_edge(col_x[0]+PW+0.2, mid2, col_x[1]-0.2, mid2, "", FLOW)
free_edge(col_x[1]+PW+0.2, mid2, col_x[2]-0.2, mid2, "", FLOW)

# S-curve panel3 -> panel4
eid = nid()
X1, Y1 = (col_x[2]+PW*0.5)*S, (CANVAS_H-row1_y+0.3)*S
X2, Y2 = (col_x[0]+PW*0.5)*S, (CANVAS_H-(row2_y+PH+0.3))*S
Xm, Ym = ((col_x[2]+PW*0.5+col_x[0]+PW*0.5)/2)*S, (CANVAS_H-(row1_y-6))*S
cells.append(f'<mxCell id="{eid}" value="" style="endArrow=block;html=1;strokeWidth=1.6;curved=1;" edge="1" parent="1">'
             f'<mxGeometry relative="1" as="geometry">'
             f'<mxPoint x="{X1:.1f}" y="{Y1:.1f}" as="sourcePoint"/>'
             f'<mxPoint x="{X2:.1f}" y="{Y2:.1f}" as="targetPoint"/>'
             f'<Array as="points"><mxPoint x="{Xm:.1f}" y="{Ym:.1f}"/></Array>'
             f'</mxGeometry></mxCell>')

# Current-data branch (dashed, top)
DASH = "endArrow=block;html=1;dashed=1;strokeColor=#8B95A1;fontColor=#8B95A1;fontStyle=2;fontSize=7;strokeWidth=1.1;"
free_edge(col_x[0]+PW*0.5, row1_y+PH+3.0, col_x[2]+PW*0.28, row1_y+PH+3.0, "Current Data path (skips date-range step)", DASH)
free_edge(col_x[0]+PW*0.5, row1_y+PH+0.5, col_x[0]+PW*0.5, row1_y+PH+3.0, "", "endArrow=none;html=1;dashed=1;strokeColor=#8B95A1;strokeWidth=1.1;")
free_edge(col_x[2]+PW*0.28, row1_y+PH+0.5, col_x[2]+PW*0.28, row1_y+PH+3.0, "", "endArrow=none;html=1;dashed=1;strokeColor=#8B95A1;strokeWidth=1.1;")

xml = f'''<mxfile host="app.diagrams.net" agent="IoUTWeb-ui-walkthrough-generator" version="24.0">
  <diagram name="IoUTWeb UI Walkthrough" id="ioutweb-ui">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1000" pageHeight="560" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        {"".join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open("/home/claude/iotocean-web/paper/figures/fig_ui_walkthrough.drawio", "w", encoding="utf-8") as f:
    f.write(xml)
print("wrote fig_ui_walkthrough.drawio,", len(cells), "cells")
