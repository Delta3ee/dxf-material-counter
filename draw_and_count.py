"""
不用滑鼠畫圖 + 自動清點 — Delta Kanii 小範例
執行: python draw_and_count.py
產出: sample_mep.dxf / sample_mep.png / material_list.csv
重點: 圖是程式畫的，清單是程式從圖裡數出來的，每一筆都對得回圖號 M-101。
"""
import csv
from collections import Counter
import ezdxf

doc = ezdxf.new("R2010")
doc.units = ezdxf.units.MM
msp = doc.modelspace()

# 圖層: 建築 / 水電分開，跟業界習慣一樣
for name, color in [("A-WALL", 250), ("A-DOOR", 3), ("P-PIPE", 5),
                    ("E-LIGHT", 2), ("E-POWER", 1), ("A-TEXT", 250)]:
    doc.layers.add(name, color=color)

# --- 建築圖: 一間 4000 x 3000 的房間 (單位 mm) ---
msp.add_lwpolyline([(0, 0), (4000, 0), (4000, 3000), (0, 3000)],
                   close=True, dxfattribs={"layer": "A-WALL"})
# 門: 900 寬 + 開啟弧線
msp.add_line((500, 0), (1400, 0), dxfattribs={"layer": "A-DOOR"})
msp.add_arc((500, 0), radius=900, start_angle=0, end_angle=90,
            dxfattribs={"layer": "A-DOOR"})

# --- 水電圖塊: 先定義一次，之後重複放 ---
def make_block(name, draw):
    blk = doc.blocks.new(name)
    draw(blk)
    return blk

make_block("WC", lambda b: b.add_circle((0, 0), 200))
make_block("BASIN", lambda b: b.add_lwpolyline(
    [(-250, -200), (250, -200), (250, 200), (-250, 200)], close=True))
make_block("LIGHT", lambda b: (b.add_circle((0, 0), 150),
                               b.add_line((-150, -150), (150, 150)),
                               b.add_line((-150, 150), (150, -150))))
make_block("OUTLET", lambda b: b.add_circle((0, 0), 80))
make_block("VALVE", lambda b: (b.add_line((-120, -120), (120, 120)),
                               b.add_line((-120, 120), (120, -120))))

placements = [  # (圖塊, 位置, 圖層)
    ("WC", (3500, 2500), "P-PIPE"), ("BASIN", (2800, 2600), "P-PIPE"),
    ("LIGHT", (1000, 1500), "E-LIGHT"), ("LIGHT", (3000, 1500), "E-LIGHT"),
    ("OUTLET", (200, 1000), "E-POWER"), ("OUTLET", (3800, 1000), "E-POWER"),
    ("OUTLET", (3800, 2000), "E-POWER"), ("VALVE", (3200, 2200), "P-PIPE"),
]
for name, pos, layer in placements:
    msp.add_blockref(name, pos, dxfattribs={"layer": layer})

# 給排水管線: 從馬桶/面盆接到牆邊
pipe = msp.add_lwpolyline([(3500, 2500), (3500, 2200), (4000, 2200)],
                          dxfattribs={"layer": "P-PIPE"})
msp.add_text("M-101  Sample Room (Demo Data)", height=180,
             dxfattribs={"layer": "A-TEXT"}).set_placement((100, 3200))

doc.saveas("sample_mep.dxf")

# --- 自動清點: 讀回圖面，數圖塊、量管長 ---
counts = Counter(e.dxf.name for e in msp.query("INSERT"))
pts = list(pipe.get_points())
pipe_len = sum(((x2-x1)**2 + (y2-y1)**2) ** 0.5
               for (x1, y1, *_), (x2, y2, *_) in zip(pts, pts[1:]))

names = {"WC": "馬桶 WC", "BASIN": "面盆 Basin", "LIGHT": "燈具 Light",
         "OUTLET": "插座 Outlet", "VALVE": "閥門 Valve"}
rows = [(names[k], v, "set" if k in ("WC", "BASIN") else "pcs", "M-101")
        for k, v in sorted(counts.items())]
rows.append(("給排水管 Pipe", round(pipe_len / 1000, 2), "m", "M-101"))

with open("material_list.csv", "w", newline="", encoding="utf-8-sig") as f:
    w = csv.writer(f)
    w.writerow(["品項 Item", "數量 Qty", "單位 Unit", "圖號 Drawing No."])
    w.writerows(rows)

# --- 輸出預覽圖 PNG ---
from ezdxf.addons.drawing import RenderContext, Frontend
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig = plt.figure(figsize=(10, 7.5), dpi=150)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_axis_off()
Frontend(RenderContext(doc), MatplotlibBackend(ax)).draw_layout(msp, finalize=True)
fig.savefig("sample_mep.png", facecolor="white")
print("Done:", rows)
