import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import matplotlib.lines as mlines

fig, ax = plt.subplots(figsize=(18, 15))
ax.set_xlim(0, 172)
ax.set_ylim(0, 150)
ax.axis("off")
ax.set_aspect("equal")

BLACK = "#111111"
GRAY  = "#E9E9E9"

def rect(x, y, w, h, fc="white", ec=BLACK, lw=1.3, z=1):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))

def text(x, y, s, fs=8.6, weight="normal", style="normal", ha="center", va="center", color=BLACK, z=5):
    ax.text(x, y, s, fontsize=fs, fontweight=weight, fontstyle=style, ha=ha, va=va, color=color, zorder=z)

def stereotype(x, y, s, fs=8.2, ha="center"):
    text(x, y, f"\u00ab{s}\u00bb", fs=fs, style="italic", ha=ha)

def port_icon(x, y, size=2.0):
    rect(x - size/2, y - size/2, size, size, fc="white", ec=BLACK, lw=1.1, z=6)

def arrow(x1, y1, x2, y2, lw=1.4):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=BLACK, linewidth=lw), zorder=4)

def hline(x1, x2, y, lw=1.4):
    ax.add_line(mlines.Line2D([x1, x2], [y, y], color=BLACK, linewidth=lw, zorder=4))

def vline(x, y1, y2, lw=1.4):
    ax.add_line(mlines.Line2D([x, x], [y1, y2], color=BLACK, linewidth=lw, zorder=4))

# =========================================================================
# ROW 1: three top-level «component» boxes  (y: 108 -> 145,  h = 37)
# =========================================================================
row1_y, row1_h = 108, 37
cols = [
    dict(x=2,   w=53),
    dict(x=60,  w=53),
    dict(x=118, w=52),
]

def component_box(x, w, title_lines, subboxes):
    y, h = row1_y, row1_h
    rect(x, y, w, h, fc="white", ec=BLACK, lw=1.7, z=2)
    stereotype(x + w/2, y + h - 3.0, "component", fs=8.6)
    ty = y + h - 6.4
    for i, tl in enumerate(title_lines):
        text(x + w/2, ty - i*3.6, tl, fs=9.6, weight="bold")
    port_icon(x + w - 2.4, y + h - 2.4, size=2.2)
    # subbox region starts below title block
    title_bottom = ty - (len(title_lines)-1)*3.6 - 4.0
    for sb in subboxes:
        bx, by, bw, bh = sb["x"], sb["y"], sb["w"], sb["h"]
        rect(x + bx, y + by, bw, bh, fc="white", ec=BLACK, lw=1.0, z=3)
        tty = y + by + bh - 3.0
        text(x + bx + bw/2, tty, sb["title"], fs=8.0, weight="bold")
        for i, line in enumerate(sb["lines"]):
            text(x + bx + bw/2, tty - 3.3 - i*3.3, line, fs=7.3)
    return title_bottom

component_box(cols[0]["x"], cols[0]["w"],
    ["Legacy Interface Recovery"],
    subboxes=[
        {"x":2.2,"y":15.5,"w":23.5,"h":10.5,"title":"Legacy Source Artifact",
         "lines":["Dashboard mockup","(Fig. 7, Razzaq et al. 2023)"]},
        {"x":27.0,"y":15.5,"w":23.8,"h":10.5,"title":"Legacy Data Model",
         "lines":["7 sensors \u00d7 2 locations","(Table 2)"]},
        {"x":2.2,"y":2.2,"w":48.6,"h":11.5,"title":"Legacy Architecture Description",
         "lines":["Single \u201cInterface Layer\u201d box \u2014 no API,","no client-server contract, no","concurrency model specified"]},
    ])

component_box(cols[1]["x"], cols[1]["w"],
    ["Web Architecture", "Analysis & Design"],
    subboxes=[
        {"x":2.2,"y":15.5,"w":23.8,"h":10.5,"title":"Component Identification",
         "lines":["Client Tier \u00b7 API Tier", "\u00b7 Data Tier"]},
        {"x":27.2,"y":15.5,"w":23.6,"h":10.5,"title":"Bottleneck Identification",
         "lines":["Sync DB call blocks event loop;", "N round trips / correlation query"]},
        {"x":2.2,"y":2.2,"w":48.6,"h":11.5,"title":"Migration Target Selection",
         "lines":["REST + WebSocket API \u00b7 TTL cache \u00b7", "batched correlation \u00b7 push fan-out"]},
    ])

component_box(cols[2]["x"], cols[2]["w"],
    ["Web Engineering", "Implementation Planning"],
    subboxes=[
        {"x":2.2,"y":15.5,"w":23.3,"h":10.5,"title":"Technology Feasibility",
         "lines":["FastAPI (async) \u00b7", "SQLAlchemy ORM"]},
        {"x":26.7,"y":15.5,"w":23.3,"h":10.5,"title":"Concurrency Requirements",
         "lines":["1\u2013100 simulated clients;", "cache TTL = 30\u2009s"]},
        {"x":2.2,"y":2.2,"w":47.6,"h":11.5,"title":"Deployment Strategy",
         "lines":["Dockerizable API + static dashboard;", "SQLite testbed / MS SQL Server target"]},
    ])

# assemble connectors between the three components
def assemble_connector(x1, y, x2):
    mid = (x1 + x2) / 2
    hline(x1, mid-1.7, y)
    ax.add_patch(plt.Circle((x1+1.0, y), 0.6, facecolor="white", edgecolor=BLACK, linewidth=1.1, zorder=5))
    arrow(mid-1.7, y, mid-0.3, y)
    rect(mid-0.3, y-1.0, 2.0, 2.0, fc="white", ec=BLACK, lw=1.1, z=5)
    hline(mid+1.7, x2, y)
    stereotype(mid, y+3.0, "assemble", fs=7.6)

conn_y = row1_y + row1_h*0.55
assemble_connector(cols[0]["x"]+cols[0]["w"], conn_y, cols[1]["x"])
assemble_connector(cols[1]["x"]+cols[1]["w"], conn_y, cols[2]["x"])

# flow from row1 down into subsystem row2
join_x = cols[2]["x"] + 9
join_y = row1_y - 6.0
vline(join_x, row1_y, join_y)
hline(join_x, 86, join_y)
arrow(86, join_y, 86, row1_y-9.5)
stereotype(98, join_y+1.6, "flow", fs=8.4)

# =========================================================================
# ROW 2: «subsystem» Web Architecture Transformation Layers (y: 58 -> 102, h=44)
# =========================================================================
sub2_y, sub2_h = 58, 44
rect(2, sub2_y, 168, sub2_h, fc="white", ec=BLACK, lw=1.7, z=1)
stereotype(86, sub2_y+sub2_h-3.2, "subsystem", fs=9.2)
text(86, sub2_y+sub2_h-6.6, "Web Architecture Transformation Layers", fs=11.4, weight="bold")

panel_y, panel_h = sub2_y+2.2, sub2_h-11.5
panels = [
    dict(x=5,   w=52.5, title="Client Tier Layer",
         before=["Legacy Dashboard","(qualitative)"],
         after=["Browser Dashboard","(HTML5/JS, Chart.js)","+ WebSocket Client"],
         rel="property-preservation", rel_label="Parameter-Selection Interaction Preserved",
         port="ClientAPIPort"),
    dict(x=59.5, w=52.5, title="API Tier Layer",
         before=["Single-Query","Pattern"],
         after=["REST + Batched", "Correlate (W-Alg.\\,2)", "+ WS Push (W-Alg.\\,3)"],
         rel="conformance", rel_label="Resource-Oriented (REST) Conformance",
         port="CacheServicePort (W-Alg.\\,1)"),
    dict(x=114, w=52.5, title="Data Tier Layer",
         before=["Undefined","Storage"],
         after=["Relational Schema","(6 tables, T-SQL DDL)"],
         rel="conformance", rel_label="MS SQL Server Schema Conformance",
         port="DataAccessPort"),
]
for p in panels:
    rect(p["x"], panel_y, p["w"], panel_h, fc="white", ec=BLACK, lw=1.2, z=2)
    top = panel_y + panel_h
    text(p["x"]+p["w"]/2, top-2.8, p["title"], fs=9.8, weight="bold")
    stereotype(p["x"]+p["w"]/2, top-6.2, "transform", fs=7.6)

    box_h = 11.0
    box_y = top - 20.5
    bx, bw = p["x"]+3.0, 15.5
    rect(bx, box_y, bw, box_h, fc="white", ec=BLACK, lw=1.0, z=3)
    for i, line in enumerate(p["before"]):
        text(bx+bw/2, box_y+box_h-3.2-i*3.2, line.replace("\\,"," "), fs=7.1)

    ax2 = p["x"]+p["w"]-3.0-24.0
    rect(ax2, box_y, 24.0, box_h, fc="white", ec=BLACK, lw=1.3, z=3)
    for i, line in enumerate(p["after"]):
        text(ax2+12.0, box_y+box_h-3.0-i*3.1, line.replace("\\,"," "), fs=6.9,
             weight="bold" if i==0 else "normal")

    arrow(bx+bw+0.8, box_y+box_h/2, ax2-0.8, box_y+box_h/2)

    rel_y = box_y - 4.2
    text(p["x"]+p["w"]/2, rel_y, f"\u00ab{p['rel']}\u00bb", fs=7.0, style="italic")
    text(p["x"]+p["w"]/2, rel_y-3.2, p["rel_label"], fs=6.8, style="italic")
    text(p["x"]+p["w"]/2, panel_y+2.2, p["port"].replace("\\,"," "), fs=7.6, weight="bold")

# flow arrow row2 -> row3
arrow(86, sub2_y-0.3, 86, sub2_y-6.4)
stereotype(98, sub2_y-3.0, "flow", fs=8.4)

# =========================================================================
# ROW 3: «subsystem» Implementation & Evaluation Process  (y: 32 -> 51.5, h=19.5)
# =========================================================================
sub3_y, sub3_h = 32, 19.5
rect(2, sub3_y, 168, sub3_h, fc="white", ec=BLACK, lw=1.7, z=1)
stereotype(86, sub3_y+sub3_h-3.0, "subsystem", fs=9.2)
text(86, sub3_y+sub3_h-6.2, "Implementation and Evaluation Process", fs=11.2, weight="bold")

acts = [["Design", "Schema"], ["Implement", "W-Algorithms"], ["Build", "Dashboard"],
        ["Seed", "Testbed"], ["Load-Test and", "Evaluate"]]
n = len(acts)
a_w, gap = 28.0, 5.5
total_w = n*a_w + (n-1)*gap
a_x0 = 86 - total_w/2
a_y, a_h = sub3_y+2.2, 7.4
centers = []
for i, lines in enumerate(acts):
    axx = a_x0 + i*(a_w+gap)
    rect(axx, a_y, a_w, a_h, fc="white", ec=BLACK, lw=1.2, z=2)
    stereotype(axx+a_w/2, a_y+a_h-1.8, "activity", fs=7.2)
    for j, ln in enumerate(lines):
        text(axx+a_w/2, a_y+a_h/2-1.6-j*3.0+ (1.5 if len(lines)==2 else 0), ln, fs=7.6)
    centers.append((axx, axx+a_w, a_y+a_h/2))
for i in range(n-1):
    x1 = centers[i][1]; x2 = centers[i+1][0]; y = centers[i][2]
    arrow(x1, y, x2, y, lw=1.3)
text(86, sub3_y+1.2, "\u00abrealize\u00bb  EvaluationWorkflowInterface", fs=7.8, style="italic")

# =========================================================================
# Output artifact + realize arrow  (y: 2 -> 17, h=15)
# =========================================================================
out_y, out_h = 2, 15.0
stem_x = a_x0 + a_w/2
vline(stem_x, sub3_y, out_y+out_h+3.5)
arrow(stem_x, out_y+out_h+3.5, stem_x, out_y+out_h)
stereotype(stem_x-9, out_y+out_h+4.8, "realize", fs=7.8)

rect(2, out_y, 100, out_h, fc="white", ec=BLACK, lw=1.7, z=2)
stereotype(52, out_y+out_h-3.0, "output artifact", fs=8.6)
text(52, out_y+out_h-6.8, "IoUTWeb System", fs=10.6, weight="bold")
text(52, out_y+4.5, "Three-Tier Web Architecture +", fs=8.2)
text(52, out_y+1.6, "Three Concurrency-Aware Web-Tier Algorithms", fs=8.2)

# =========================================================================
# Legend  (y: 2 -> 17, x: 106 -> 170)
# =========================================================================
lg_x, lg_y, lg_w, lg_h = 106, out_y, 64, out_h
rect(lg_x, lg_y, lg_w, lg_h, fc="white", ec=BLACK, lw=1.4, z=2)
text(lg_x+lg_w/2, lg_y+lg_h-2.6, "Legend", fs=9.6, weight="bold")

def legend_item(x, y, label, fc="white"):
    rect(x, y-1.4, 3.4, 3.4, fc=fc, ec=BLACK, lw=1.1, z=3)
    text(x+4.8, y-0.05, label, fs=6.9, ha="left")

legend_item(lg_x+2.2,  lg_y+lg_h-6.6, "Component / Layer")
legend_item(lg_x+33.5, lg_y+lg_h-6.6, "Transformation panel")
legend_item(lg_x+2.2,  lg_y+lg_h-10.2, "Subsystem", fc=GRAY)
legend_item(lg_x+33.5, lg_y+lg_h-10.2, "Output artifact")
legend_item(lg_x+2.2,  lg_y+2.4, "Activity")
text(lg_x+33.5, lg_y+3.4, "\u25CB\u2014\u25A1  \u00abassemble\u00bb connector", fs=6.6, ha="left")

fig.savefig("/home/claude/iotocean-web/paper/figures/fig_architecture.png",
            dpi=200, facecolor="white", bbox_inches="tight", pad_inches=0.15)
print("saved")
