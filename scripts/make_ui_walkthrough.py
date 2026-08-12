import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyBboxPatch, Circle
import matplotlib.lines as mlines
import matplotlib.patches as mpatches

fig, ax = plt.subplots(figsize=(16, 10.5))
ax.set_xlim(0, 158)
ax.set_ylim(0, 104)
ax.axis("off")
ax.set_aspect("equal")

SIDEBAR = "#2B3A4C"
BG      = "#F3F4F6"
WHITE   = "#FFFFFF"
BORDER  = "#D6D9DD"
RED     = "#E24A5F"
BLUE    = "#2E7BDB"
BLUEBG  = "#EAF2FD"
TEXT    = "#26313F"
TEXTLT  = "#8B95A1"
GREEN   = "#3FBF8F"

def rect(x, y, w, h, fc="white", ec=BORDER, lw=1.0, z=1, radius=0.0):
    if radius > 0:
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0,rounding_size={radius}",
                                     facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))
    else:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor=ec, linewidth=lw, zorder=z))

def text(x, y, s, fs=6.0, weight="normal", ha="left", va="center", color=TEXT, style="normal", z=6):
    ax.text(x, y, s, fontsize=fs, fontweight=weight, ha=ha, va=va, color=color, fontstyle=style, zorder=z)

def checkbox(x, y, s=1.15, checked=False, fc_checked=BLUE, z=9.4):
    if checked:
        rect(x, y, s, s, fc=fc_checked, ec=fc_checked, lw=0.8, z=z)
        ax.plot([x+0.22*s, x+0.42*s, x+0.85*s], [y+0.5*s, y+0.22*s, y+0.8*s],
                color="white", linewidth=1.1, zorder=z+0.1)
    else:
        rect(x, y, s, s, fc="white", ec=TEXTLT, lw=0.8, z=z)

def chevron(x, y, s=1.0, color=TEXTLT):
    ax.plot([x, x+s*0.5, x+s], [y+s*0.5, y, y+s*0.5], color=color, linewidth=1.1, zorder=7)

def radio(x, y, r=0.55, selected=False, color=BLUE):
    ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor=TEXTLT, linewidth=0.9, zorder=7))
    if selected:
        ax.add_patch(Circle((x, y), r*0.5, facecolor=color, edgecolor=color, linewidth=0, zorder=8))

def panel_frame(x, y, w, h):
    rect(x, y, w, h, fc=BG, ec=BORDER, lw=1.1, z=1)
    sb_w = w * 0.16
    rect(x, y, sb_w, h, fc=SIDEBAR, ec=SIDEBAR, lw=0, z=2)
    text(x+sb_w*0.22, y+h-h*0.10, "\u2302 Dashboard", fs=4.6, color="white", z=3)
    text(x+sb_w*0.22, y+h-h*0.19, "\u25D4 Charts", fs=4.6, color="#B7C0CC", z=3)
    body_x = x + sb_w + w*0.02
    body_w = w - sb_w - w*0.04
    body_y = y + h*0.06
    body_h = h - h*0.16
    rect(body_x, body_y, body_w, body_h, fc="white", ec=BORDER, lw=0.9, z=2)
    header_h = body_h*0.14
    text(body_x+body_w*0.03, body_y+body_h-header_h*0.55, "Perform Data Analytics", fs=5.6, weight="bold", color=TEXTLT, z=4)
    text(body_x+body_w-body_w*0.03, body_y+body_h-header_h*0.55, "Data Analytics", fs=4.6, ha="right", color=TEXTLT, z=4)
    ax.add_line(mlines.Line2D([body_x, body_x+body_w], [body_y+body_h-header_h, body_y+body_h-header_h],
                               color=BORDER, linewidth=0.8, zorder=3))
    return body_x, body_y, body_w, body_h, header_h

def field(x, y, w, h, label, fc="white", ec=BORDER, chev=True, label_color=TEXTLT, lw=0.9):
    rect(x, y, w, h, fc=fc, ec=ec, lw=lw, z=5)
    text(x+w*0.04, y+h/2, label, fs=4.9, color=label_color, z=6)
    if chev:
        chevron(x+w-w*0.07, y+h/2-0.35, s=0.9, color=label_color)

def button(x, y, w, h, label, fc=RED, active=True):
    rect(x, y, w, h, fc=fc if active else "#F3B7BE", ec=fc if active else "#F3B7BE", lw=0, z=5)
    text(x+w/2, y+h/2, label, fs=5.2, ha="center", color="white", weight="bold", z=6)

def dropdown_list(x, y, w, items, checked_idx=set(), highlight_idx=None, note_idx=set(), item_h=1.55):
    n = len(items) + 1  # + "Select all"
    h = n*item_h + 0.6
    rect(x, y-h, w, h, fc="white", ec=BORDER, lw=0.9, z=9)
    yy = y - 0.5
    checkbox(x+0.5, yy-item_h+0.25, s=0.9)
    text(x+2.0, yy-item_h*0.5, "Select all", fs=4.6, color="#C9CDD2", z=10)
    yy -= item_h
    for i, it in enumerate(items):
        row_y = yy - item_h
        if i in note_idx:
            rect(x+0.15, row_y+0.1, w-0.3, item_h-0.2, fc="#FFF6B0", ec="none", lw=0, z=9.1)
        if highlight_idx is not None and i == highlight_idx:
            rect(x+0.15, row_y+0.1, w-0.3, item_h-0.2, fc=BLUE, ec=BLUE, lw=0, z=9.2)
            checkbox(x+0.5, row_y+item_h*0.28, s=0.9, checked=True, fc_checked="white", z=9.5)
            text(x+2.0, row_y+item_h*0.5, it, fs=4.6, color="white", weight="bold", z=10.5)
        elif i in checked_idx:
            checkbox(x+0.5, row_y+item_h*0.28, s=0.9, checked=True)
            text(x+2.0, row_y+item_h*0.5, it, fs=4.6, color=TEXT, z=10)
        else:
            checkbox(x+0.5, row_y+item_h*0.28, s=0.9, checked=False)
            text(x+2.0, row_y+item_h*0.5, it, fs=4.6, color=TEXT, z=10)
        yy = row_y
    return h

def step_badge(x, y, n):
    ax.add_patch(Circle((x, y), 1.7, facecolor=TEXT, edgecolor=TEXT, linewidth=0, zorder=20))
    text(x, y, str(n), fs=7.5, ha="center", color="white", weight="bold", z=21)

def caption(x, y, w, s):
    text(x+w/2, y, s, fs=6.6, ha="center", weight="bold", color=TEXT, z=6)

SENSORS = ["Temperature", "Dissolved Oxygen (DO)", "pH", "Salinity", "Turbidity", "Chlorophyll", "Sea Level"]

PW, PH = 45, 40
gapx, gapy = 6, 14
row1_y = 58
row2_y = 58 - PH - gapy
col_x = [4, 4+PW+gapx, 4+2*(PW+gapx)]

# ---------------- Panel 1: mode selection ----------------
x, y = col_x[0], row1_y
bx, by, bw, bh, hh = panel_frame(x, y, PW, PH)
cy = by+bh-hh-2.6
radio(bx+2.2, cy, selected=True); text(bx+4.0, cy, "Current Data", fs=5.0)
radio(bx+2.2, cy-2.4, selected=False); text(bx+4.0, cy-2.4, "Historical Data", fs=5.0, color=TEXTLT)
field(bx+1.5, cy-6.0, bw-3, 2.6, "None selected")
field(bx+1.5, cy-9.2, bw-3, 2.6, "None selected")
button(bx+1.5, cy-13.2, bw-3, 2.8, "View Analytics", active=False)
step_badge(x-0.5, y+PH+1.0, 1)
caption(x, y-3.0, PW, "Select analytics mode")

# ---------------- Panel 2: historical date range ----------------
x, y = col_x[1], row1_y
bx, by, bw, bh, hh = panel_frame(x, y, PW, PH)
cy = by+bh-hh-2.6
radio(bx+2.2, cy, selected=False); text(bx+4.0, cy, "Current Data", fs=5.0, color=TEXTLT)
radio(bx+2.2, cy-2.4, selected=True, color=GREEN); text(bx+4.0, cy-2.4, "Historical Data", fs=5.0, weight="bold")
field(bx+1.5, cy-6.0, bw-3, 2.6, "4/08 05:00 PM \u2013 5/25 01:00 AM", ec=BLUE, chev=False, label_color=TEXT, lw=1.2)
# mini calendar
calx, caly, calw, calh = bx+1.5, cy-6.4, bw-3, 13.0
rect(calx, caly-calh, calw, calh, fc="white", ec=BORDER, lw=0.9, z=9)
text(calx+calw*0.28, caly-1.6, "Apr 2021", fs=4.6, ha="center", weight="bold", z=10)
text(calx+calw*0.74, caly-1.6, "May 2021", fs=4.6, ha="center", weight="bold", z=10)
days = ["Su","Mo","Tu","We","Th","Fr","Sa"]
for gi, gx0 in enumerate([calx+1.0, calx+calw*0.5]):
    for di, d in enumerate(days):
        text(gx0+di*1.55, caly-3.0, d, fs=3.6, ha="center", color=TEXTLT, z=10)
    for r in range(4):
        for c in range(7):
            val = r*7+c+1
            if val > 30: continue
            cxp, cyp = gx0+c*1.55, caly-4.3-r*1.7
            if (gi==0 and val==8) or (gi==1 and val==25):
                ax.add_patch(Circle((cxp, cyp), 0.65, facecolor=BLUE, edgecolor=BLUE, zorder=10))
                text(cxp, cyp, str(val), fs=3.4, ha="center", color="white", z=11)
            else:
                text(cxp, cyp, str(val), fs=3.4, ha="center", color=TEXT, z=10)
button(bx+bw-1.5-8.0, caly-calh+0.6, 8.0, 2.2, "Apply", active=True)
step_badge(x-0.5, y+PH+1.0, 2)
caption(x, y-3.0, PW, "Choose date/time range (historical)")

# ---------------- Panel 3: primary sensor select ----------------
x, y = col_x[2], row1_y
bx, by, bw, bh, hh = panel_frame(x, y, PW, PH)
cy = by+bh-hh-2.6
radio(bx+2.2, cy, selected=False); text(bx+4.0, cy, "Current Data", fs=5.0, color=TEXTLT)
radio(bx+2.2, cy-2.4, selected=True, color=GREEN); text(bx+4.0, cy-2.4, "Historical Data", fs=5.0, weight="bold")
field(bx+1.5, cy-6.0, bw-3, 2.6, "4/08 05:00 PM \u2013 5/25 01:00 AM", chev=False, label_color=TEXT)
field(bx+1.5, cy-9.2, bw-3, 2.6, "None selected", fc=BG)
dropdown_list(bx+1.5, cy-9.2, bw-3, SENSORS, checked_idx=set(), highlight_idx=0, item_h=1.35)
step_badge(x-0.5, y+PH+1.0, 3)
caption(x, y-3.0, PW, "Select primary sensor(s)")

# ---------------- Panel 4: correlated sensor select ----------------
x, y = col_x[0], row2_y
bx, by, bw, bh, hh = panel_frame(x, y, PW, PH)
cy = by+bh-hh-2.6
radio(bx+2.2, cy, selected=False); text(bx+4.0, cy, "Current Data", fs=5.0, color=TEXTLT)
radio(bx+2.2, cy-2.4, selected=True, color=GREEN); text(bx+4.0, cy-2.4, "Historical Data", fs=5.0, weight="bold")
field(bx+1.5, cy-6.0, bw-3, 2.6, "4/08 05:00 PM \u2013 5/25 01:00 AM", chev=False, label_color=TEXT)
field(bx+1.5, cy-9.2, bw-3, 2.6, "pH, Salinity", chev=True, label_color=TEXT)
field(bx+1.5, cy-12.4, bw-3, 2.6, "None selected", fc=BG)
dropdown_list(bx+1.5, cy-12.4, bw-3, SENSORS, checked_idx={5}, highlight_idx=None,
              note_idx={2, 3}, item_h=1.35)
step_badge(x-0.5, y+PH+1.0, 4)
caption(x, y-3.0, PW, "Select correlated sensor(s)")

# ---------------- Panel 5: location select ----------------
x, y = col_x[1], row2_y
bx, by, bw, bh, hh = panel_frame(x, y, PW, PH)
cy = by+bh-hh-2.6
field(bx+1.5, cy-0.2, bw-3, 2.6, "4/08 05:00 PM \u2013 5/25 01:00 AM", chev=False, label_color=TEXT)
field(bx+1.5, cy-3.4, (bw-3)/2-0.4, 2.6, "pH, Salinity", label_color=TEXT)
field(bx+1.5+(bw-3)/2+0.4, cy-3.4, (bw-3)/2-0.4, 2.6, "DO, Chlorophyll", label_color=TEXT)
field(bx+1.5, cy-6.6, bw-3, 2.6, "None selected", fc=BG)
LOCS = ["Zhoushan", "Shinghai", "Biejang"]
dropdown_list(bx+1.5, cy-6.6, bw-3, LOCS, checked_idx={1,2}, highlight_idx=None, item_h=1.6)
step_badge(x-0.5, y+PH+1.0, 5)
caption(x, y-3.0, PW, "Select location(s)")

# ---------------- Panel 6: run analytics / result ----------------
x, y = col_x[2], row2_y
bx, by, bw, bh, hh = panel_frame(x, y, PW, PH)
cy = by+bh-hh-2.6
field(bx+1.5, cy-0.2, bw-3, 2.6, "4/08 05:00 PM \u2013 5/25 01:00 AM", chev=False, label_color=TEXT)
field(bx+1.5, cy-3.4, (bw-3)/2-0.4, 2.6, "pH, Salinity", label_color=TEXT)
field(bx+1.5+(bw-3)/2+0.4, cy-3.4, (bw-3)/2-0.4, 2.6, "DO, Chlorophyll", label_color=TEXT)
field(bx+1.5, cy-6.6, bw-3, 2.6, "Shinghai, Biejang", chev=True, label_color=TEXT)
button(bx+1.5, cy-10.4, bw-3, 2.9, "View Analytics", active=True)
# small result glyph
rx, ry, rw, rh = bx+bw*0.18, cy-17.5, bw*0.64, 4.6
rect(rx, ry, rw, rh, fc=BLUEBG, ec=BLUE, lw=0.8, z=6)
bar_xs = [rx+rw*0.12, rx+rw*0.30, rx+rw*0.48, rx+rw*0.66, rx+rw*0.84]
bar_hs = [1.4, 2.6, 1.9, 3.4, 2.2]
for bxp, bhp in zip(bar_xs, bar_hs):
    rect(bxp, ry+0.4, rw*0.10, bhp, fc=BLUE, ec=BLUE, lw=0, z=7)
ax.annotate("", xy=(rx+rw/2, ry+rh+0.3), xytext=(bx+bw/2, cy-11.0),
            arrowprops=dict(arrowstyle="-|>", color=TEXTLT, linewidth=1.0), zorder=7)
step_badge(x-0.5, y+PH+1.0, 6)
caption(x, y-3.0, PW, "Run analytics & view result")

# ---------------- Flow arrows ----------------
def flow_arrow(x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="-|>", color=TEXT, linewidth=1.6,
                                 connectionstyle="arc3,rad=0.0"), zorder=15)

mid1 = row1_y + PH/2
mid2 = row2_y + PH/2
flow_arrow(col_x[0]+PW+0.4, mid1, col_x[1]-0.4, mid1)
flow_arrow(col_x[1]+PW+0.4, mid1, col_x[2]-0.4, mid1)
# S-curve down from panel 3 to panel 4
ax.annotate("", xy=(col_x[0]+PW*0.5, row2_y+PH+0.4), xytext=(col_x[2]+PW*0.5, row1_y-0.4),
            arrowprops=dict(arrowstyle="-|>", color=TEXT, linewidth=1.6,
                             connectionstyle="arc3,rad=0.25"), zorder=15)
flow_arrow(col_x[0]+PW+0.4, mid2, col_x[1]-0.4, mid2)
flow_arrow(col_x[1]+PW+0.4, mid2, col_x[2]-0.4, mid2)

# branch: Current Data path skips date range (panel1 -> panel3 directly)
ax.annotate("", xy=(col_x[2]+PW*0.28, row1_y+PH+3.6), xytext=(col_x[0]+PW*0.5, row1_y+PH+3.6),
            arrowprops=dict(arrowstyle="-|>", color=TEXTLT, linewidth=1.1, linestyle=(0,(3,2))),
            zorder=15)
ax.annotate("", xy=(col_x[2]+PW*0.28, row1_y+PH+0.6), xytext=(col_x[2]+PW*0.28, row1_y+PH+3.4),
            arrowprops=dict(arrowstyle="-", color=TEXTLT, linewidth=1.1, linestyle=(0,(3,2))), zorder=15)
ax.annotate("", xy=(col_x[0]+PW*0.5, row1_y+PH+0.6), xytext=(col_x[0]+PW*0.5, row1_y+PH+3.4),
            arrowprops=dict(arrowstyle="-", color=TEXTLT, linewidth=1.1, linestyle=(0,(3,2))), zorder=15)
text((col_x[0]+PW*0.5+col_x[2]+PW*0.28)/2, row1_y+PH+4.6,
     "Current Data path (skips date-range step)", fs=5.4, ha="center", color=TEXTLT, style="italic")

fig.savefig("/home/claude/iotocean-web/paper/figures/fig_ui_walkthrough.png",
            dpi=210, facecolor="white", bbox_inches="tight", pad_inches=0.15)
print("saved")
