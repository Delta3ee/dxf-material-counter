# DXF Material Counter

Draw a sample MEP drawing with code, then read it back and count the materials automatically. No mouse, no Autodesk subscription.

用程式畫一張水電圖範例，再把圖讀回來自動清點材料。不用滑鼠，不用 Autodesk 訂閱。

![Sample MEP drawing](sample_mep.png)

## What it does

1. Uses the free [ezdxf](https://ezdxf.mozman.at/) library to draw a room (4000 x 3000 mm) with walls, a door, WC, basin, lights, outlets, a valve, and piping. Drawing number: M-101.
2. Reads the DXF back, counts blocks and pipe length, and exports a material list CSV.
3. Every line in the material list carries its source drawing number, so each item can be traced back to the drawing.

## Sample output

| Item | Qty | Unit | Drawing No. |
|---|---|---|---|
| Basin | 1 | set | M-101 |
| Light | 2 | pcs | M-101 |
| Outlet | 3 | pcs | M-101 |
| Valve | 1 | pcs | M-101 |
| WC | 1 | set | M-101 |
| Pipe | 0.8 | m | M-101 |

## Run it

```bash
pip install ezdxf
python draw_and_count.py
```

Outputs: `sample_mep.dxf`, `sample_mep.png` (preview if matplotlib is available), `material_list.csv`.

## Why

Counting symbols by hand is slow and error-prone. The real use case is the reverse of this demo: a client provides finalized drawings, and the program counts blocks, layers, and drawing numbers into a checkable material list. Missing or unclear items go on a separate to-confirm list instead of being guessed.

Dummy data only. No design, no site visit, no licensed sign-off.

## Author

Delta Kanii — construction drawing takeoff and material list organization, fully remote.
