"""
Generates a native draw.io (.drawio / mxGraph XML) source file for the
IoUTWeb architecture diagram, geometrically matching fig_architecture.png.
Coordinate transform: mpl canvas was xlim(0,172), ylim(0,150), y-up.
drawio uses y-down pixel coordinates; S is the px-per-unit scale factor.
"""
S = 7.2
CANVAS_H = 150

_id = [1000]
def nid():
    _id[0] += 1
    return f"c{_id[0]}"

cells = []  # list of xml strings
edges = []

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
             .replace('"', "&quot;"))

def T(x, y, w, h):
    """mpl bottom-left rect (x,y,w,h) -> drawio top-left (X,Y,W,H)."""
    X = x * S
    Y = (CANVAS_H - (y + h)) * S
    return X, Y, w * S, h * S

def vertex(x, y, w, h, label, style, cid=None):
    cid = cid or nid()
    X, Y, W, H = T(x, y, w, h)
    cells.append(
        f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" vertex="1" parent="1">'
        f'<mxGeometry x="{X:.1f}" y="{Y:.1f}" width="{W:.1f}" height="{H:.1f}" as="geometry"/></mxCell>'
    )
    return cid

def edge(src, tgt, label="", style="", cid=None):
    cid = cid or nid()
    cells.append(
        f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" edge="1" parent="1" source="{src}" target="{tgt}">'
        f'<mxGeometry relative="1" as="geometry"/></mxCell>'
    )
    return cid

def free_edge(x1, y1, x2, y2, label="", style="", cid=None):
    cid = cid or nid()
    X1, Y1 = x1 * S, (CANVAS_H - y1) * S
    X2, Y2 = x2 * S, (CANVAS_H - y2) * S
    cells.append(
        f'<mxCell id="{cid}" value="{esc(label)}" style="{style}" edge="1" parent="1">'
        f'<mxGeometry relative="1" as="geometry">'
        f'<mxPoint x="{X1:.1f}" y="{Y1:.1f}" as="sourcePoint"/>'
        f'<mxPoint x="{X2:.1f}" y="{Y2:.1f}" as="targetPoint"/>'
        f'</mxGeometry></mxCell>'
    )
    return cid

BOX = "rounded=0;whiteSpace=wrap;html=1;align=center;verticalAlign=top;fontSize=11;spacingTop=4;"
BOX_B = BOX + "fontStyle=1;"
PLAIN_TEXT = "text;html=1;align=center;verticalAlign=middle;fontSize=10;"
STEREO_TEXT = "text;html=1;align=center;verticalAlign=middle;fontSize=10;fontStyle=2;"
PORT = "rounded=0;whiteSpace=wrap;html=1;fillColor=#ffffff;strokeColor=#000000;"
FLOW_EDGE = "endArrow=block;html=1;fontStyle=2;fontSize=10;strokeWidth=1.6;"
ASSEMBLE_EDGE = "endArrow=box;endFill=1;endSize=6;startArrow=oval;startFill=0;startSize=6;html=1;fontStyle=2;fontSize=10;strokeWidth=1.4;"
REALIZE_EDGE = "endArrow=open;dashed=1;html=1;fontStyle=2;fontSize=10;strokeWidth=1.4;"
INNER_ARROW = "endArrow=block;html=1;strokeWidth=1.3;"

def html(*lines_bold_then_plain):
    return "<br>".join(lines_bold_then_plain)

def stereo(s):
    return f"&#171;{s}&#187;"

# =========================================================================
# ROW 1 — three «component» boxes
# =========================================================================
row1_y, row1_h = 108, 37
comps = [
    dict(x=2,   w=53, title=["Legacy Interface Recovery"]),
    dict(x=60,  w=53, title=["Web Architecture", "Analysis &amp; Design"]),
    dict(x=118, w=52, title=["Web Engineering", "Implementation Planning"]),
]

def component(c, subboxes):
    x, w = c["x"], c["w"]
    label = f'<i>{stereo("component")}</i><br><b>' + "<br>".join(c["title"]) + "</b>"
    cid = vertex(x, row1_y, w, row1_h, label, BOX + "fontSize=12;spacingTop=6;verticalAlign=top;")
    # port icon top-right
    vertex(x + w - 4.4, row1_y + row1_h - 4.4, 2.4, 2.4, "", PORT)
    for sb in subboxes:
        lbl = f'<b>{esc(sb["title"])}</b><br>' + "<br>".join(sb["lines"])
        vertex(x + sb["x"], row1_y + sb["y"], sb["w"], sb["h"], lbl,
               BOX + "fontSize=10;verticalAlign=top;spacingTop=3;")
    return cid

c1 = component(comps[0], [
    {"x":2.2,"y":15.5,"w":23.5,"h":10.5,"title":"Legacy Source Artifact",
     "lines":["Dashboard mockup","(Fig. 7, Razzaq et al. 2023)"]},
    {"x":27.0,"y":15.5,"w":23.8,"h":10.5,"title":"Legacy Data Model",
     "lines":["7 sensors &#215; 2 locations","(Table 2)"]},
    {"x":2.2,"y":2.2,"w":48.6,"h":11.5,"title":"Legacy Architecture Description",
     "lines":["Single &#8220;Interface Layer&#8221; box &#8212; no API,","no client-server contract, no","concurrency model specified"]},
])

c2 = component(comps[1], [
    {"x":2.2,"y":15.5,"w":23.8,"h":10.5,"title":"Component Identification",
     "lines":["Client Tier &#183; API Tier","&#183; Data Tier"]},
    {"x":27.2,"y":15.5,"w":23.6,"h":10.5,"title":"Bottleneck Identification",
     "lines":["Sync DB call blocks event loop;","N round trips / correlation query"]},
    {"x":2.2,"y":2.2,"w":48.6,"h":11.5,"title":"Migration Target Selection",
     "lines":["REST + WebSocket API &#183; TTL cache &#183;","batched correlation &#183; push fan-out"]},
])

c3 = component(comps[2], [
    {"x":2.2,"y":15.5,"w":23.3,"h":10.5,"title":"Technology Feasibility",
     "lines":["FastAPI (async) &#183;","SQLAlchemy ORM"]},
    {"x":26.7,"y":15.5,"w":23.3,"h":10.5,"title":"Concurrency Requirements",
     "lines":["1&#8211;100 simulated clients;","cache TTL = 30 s"]},
    {"x":2.2,"y":2.2,"w":47.6,"h":11.5,"title":"Deployment Strategy",
     "lines":["Dockerizable API + static dashboard;","SQLite testbed / MS SQL Server target"]},
])

conn_y = row1_y + row1_h*0.55
free_edge(comps[0]["x"]+comps[0]["w"], conn_y, comps[1]["x"], conn_y, stereo("assemble"), ASSEMBLE_EDGE)
free_edge(comps[1]["x"]+comps[1]["w"], conn_y, comps[2]["x"], conn_y, stereo("assemble"), ASSEMBLE_EDGE)

# flow row1 -> row2 (elbow via waypoints using an edge with exitX/entryX not needed; use free edge with points)
join_x = comps[2]["x"] + 9
join_y = row1_y - 6.0
eid = nid()
X1, Y1 = join_x*S, (CANVAS_H-row1_y)*S
Xm, Ym = join_x*S, (CANVAS_H-join_y)*S
X2, Y2 = 86*S, (CANVAS_H-join_y)*S
X3, Y3 = 86*S, (CANVAS_H-(row1_y-9.5))*S
cells.append(
    f'<mxCell id="{eid}" value="{stereo("flow")}" style="endArrow=block;html=1;fontStyle=2;fontSize=10;strokeWidth=1.6;" edge="1" parent="1">'
    f'<mxGeometry relative="1" as="geometry">'
    f'<mxPoint x="{X1:.1f}" y="{Y1:.1f}" as="sourcePoint"/>'
    f'<mxPoint x="{X3:.1f}" y="{Y3:.1f}" as="targetPoint"/>'
    f'<Array as="points"><mxPoint x="{Xm:.1f}" y="{Ym:.1f}"/><mxPoint x="{X2:.1f}" y="{Y2:.1f}"/></Array>'
    f'</mxGeometry></mxCell>'
)

# =========================================================================
# ROW 2 — «subsystem» Web Architecture Transformation Layers
# =========================================================================
sub2_y, sub2_h = 58, 44
sub2_label = f'<i>{stereo("subsystem")}</i><br><b>Web Architecture Transformation Layers</b>'
vertex(2, sub2_y, 168, sub2_h, sub2_label, BOX + "fontSize=13;verticalAlign=top;spacingTop=6;")

panel_y, panel_h = sub2_y+2.2, sub2_h-11.5
panels = [
    dict(x=5,   w=52.5, title="Client Tier Layer",
         before=["Legacy Dashboard","(qualitative)"],
         after=["<b>Browser Dashboard</b>","(HTML5/JS, Chart.js)","+ WebSocket Client"],
         rel="property-preservation", rel_label="Parameter-Selection Interaction Preserved",
         port="ClientAPIPort"),
    dict(x=59.5, w=52.5, title="API Tier Layer",
         before=["Single-Query","Pattern"],
         after=["<b>REST + Batched</b>", "Correlate (W-Alg. 2)", "+ WS Push (W-Alg. 3)"],
         rel="conformance", rel_label="Resource-Oriented (REST) Conformance",
         port="CacheServicePort (W-Alg. 1)"),
    dict(x=114, w=52.5, title="Data Tier Layer",
         before=["Undefined","Storage"],
         after=["<b>Relational Schema</b>","(6 tables, T-SQL DDL)"],
         rel="conformance", rel_label="MS SQL Server Schema Conformance",
         port="DataAccessPort"),
]
for p in panels:
    top = panel_y + panel_h
    plabel = f'<b>{esc(p["title"])}</b><br><i>{stereo("transform")}</i>'
    vertex(p["x"], panel_y, p["w"], panel_h, plabel, BOX + "fontSize=11;verticalAlign=top;spacingTop=3;")

    box_h = 11.0
    box_y = top - 20.5
    bx, bw = p["x"]+3.0, 15.5
    b1 = vertex(bx, box_y, bw, box_h, "<br>".join(p["before"]), PLAIN_TEXT.replace("text;", "rounded=0;whiteSpace=wrap;html=1;") )
    ax2 = p["x"]+p["w"]-3.0-24.0
    b2 = vertex(ax2, box_y, 24.0, box_h, "<br>".join(p["after"]), BOX + "fontSize=10;")
    edge(b1, b2, "", INNER_ARROW)

    rel_y = box_y - 4.2
    vertex(p["x"], rel_y-2.0, p["w"], 4.0, f'<i>{stereo(p["rel"])}</i>', PLAIN_TEXT)
    vertex(p["x"], rel_y-5.6, p["w"], 3.6, f'<i>{esc(p["rel_label"])}</i>', PLAIN_TEXT+"fontSize=8.5;")
    vertex(p["x"], panel_y+0.6, p["w"], 3.6, f'<b>{esc(p["port"])}</b>', PLAIN_TEXT+"fontSize=9;")

free_edge(86, sub2_y-0.3, 86, sub2_y-6.4, stereo("flow"), FLOW_EDGE)

# =========================================================================
# ROW 3 — «subsystem» Implementation and Evaluation Process
# =========================================================================
sub3_y, sub3_h = 32, 19.5
sub3_label = f'<i>{stereo("subsystem")}</i><br><b>Implementation and Evaluation Process</b>'
vertex(2, sub3_y, 168, sub3_h, sub3_label, BOX + "fontSize=13;verticalAlign=top;spacingTop=6;")

acts = [["Design", "Schema"], ["Implement", "W-Algorithms"], ["Build", "Dashboard"],
        ["Seed", "Testbed"], ["Load-Test and", "Evaluate"]]
n = len(acts)
a_w, gap = 28.0, 5.5
total_w = n*a_w + (n-1)*gap
a_x0 = 86 - total_w/2
a_y, a_h = sub3_y+2.2, 7.4
act_ids = []
for i, lines in enumerate(acts):
    axx = a_x0 + i*(a_w+gap)
    lbl = f'<i>{stereo("activity")}</i><br>' + "<br>".join(lines)
    aid = vertex(axx, a_y, a_w, a_h, lbl, BOX + "fontSize=10;verticalAlign=middle;spacingTop=0;align=center;")
    act_ids.append(aid)
for i in range(n-1):
    edge(act_ids[i], act_ids[i+1], "", INNER_ARROW)
vertex(a_x0, sub3_y+0.2, total_w, 2.6, f'<i>{stereo("realize")}</i> EvaluationWorkflowInterface',
       PLAIN_TEXT+"fontSize=8.5;")

# =========================================================================
# Output artifact + realize edge
# =========================================================================
out_y, out_h = 2, 15.0
stem_x = a_x0 + a_w/2
free_edge(stem_x, sub3_y, stem_x, out_y+out_h, stereo("realize"), REALIZE_EDGE)

out_label = f'<i>{stereo("output artifact")}</i><br><b>IoUTWeb System</b><br>Three-Tier Web Architecture +<br>Three Concurrency-Aware Web-Tier Algorithms'
vertex(2, out_y, 100, out_h, out_label, BOX + "fontSize=12;verticalAlign=top;spacingTop=6;")

# =========================================================================
# Legend
# =========================================================================
lg_x, lg_y, lg_w, lg_h = 106, out_y, 64, out_h
vertex(lg_x, lg_y, lg_w, lg_h, "<b>Legend</b>", BOX + "fontSize=12;verticalAlign=top;spacingTop=4;")

def legend_item(x, y, label, fill="#ffffff"):
    vertex(x, y-1.7, 3.4, 3.4, "", f"rounded=0;whiteSpace=wrap;html=1;fillColor={fill};strokeColor=#000000;")
    vertex(x+4.2, y-1.9, 26, 3.8, esc(label), PLAIN_TEXT+"align=left;fontSize=8.5;")

legend_item(lg_x+2.2,  lg_y+lg_h-6.6, "Component / Layer")
legend_item(lg_x+33.5, lg_y+lg_h-6.6, "Transformation panel")
legend_item(lg_x+2.2,  lg_y+lg_h-10.2, "Subsystem", fill="#E9E9E9")
legend_item(lg_x+33.5, lg_y+lg_h-10.2, "Output artifact")
legend_item(lg_x+2.2,  lg_y+2.6, "Activity")
vertex(lg_x+33.5, lg_y+0.8, 28, 3.8, "&#9675;&#8212;&#9633; &#171;assemble&#187; connector", PLAIN_TEXT+"align=left;fontSize=8;")

# =========================================================================
# Write .drawio file
# =========================================================================
xml = f'''<mxfile host="app.diagrams.net" agent="IoUTWeb-figure-generator" version="24.0">
  <diagram name="IoUTWeb Architecture" id="ioutweb-arch">
    <mxGraphModel dx="1400" dy="900" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1240" pageHeight="1080" math="0" shadow="0">
      <root>
        <mxCell id="0"/>
        <mxCell id="1" parent="0"/>
        {"".join(cells)}
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>'''

with open("/home/claude/iotocean-web/paper/figures/fig_architecture.drawio", "w", encoding="utf-8") as f:
    f.write(xml)
print("wrote fig_architecture.drawio,", len(cells), "cells")
