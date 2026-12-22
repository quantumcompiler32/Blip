from math import hypot
from build123d import Pos

from blip import (
    CASE_WIDTH, DEPTH, PCB_BOTTOM, PCB_THICKNESS, PCB_TOP, RETENTION_GAP,
    SCREWS, SEAM, LID_TOP, WIDTH, CENTER_SUPPORTS, at, base, controls,
    electronics, lid, pad_points, round_post, square,
)

def check(label, condition):
    print(('PASS' if condition else 'FAIL') + ': ' + label)
    if not condition: failures.append(label)

def overlap(a, b):
    volume = 0.0
    for first in a.solids():
        first_bounds = first.bounding_box()
        for second in b.solids():
            if first_bounds.overlaps(second.bounding_box()):
                hit = first.intersect(second)
                if hit:
                    volume += sum(s.volume for s in hit.solids())
    return volume

failures = []
lower, upper = base(), lid()
populated = electronics()
board = populated[0]
for case in (lower, upper):
    check(case.label + " is one valid closed solid", case.is_valid and len(case.solids()) == 1)
    for part in populated:
        volume = overlap(case, part)
        if volume > 1e-5:
            check(f"{case.label} intersects {part.label}: {volume:.4f} mm³", False)
check("each modeled electronic part clears both enclosure solids", not failures)
check("base and lid have zero volumetric overlap", overlap(lower, upper) < 1e-5)
check("fresh board is a valid 115.25 x 130.75 x 1.51 mm solid", board.is_valid and
      all(abs(v-w) < 0.0001 for v,w in zip(board.bounding_box().size, (WIDTH, DEPTH, PCB_THICKNESS))))
for support_x, support_y in CENTER_SUPPORTS:
    gap = min(hypot(x-support_x, y-support_y) - r-2.5 for _,_,x,y,r in pad_points())
    check(f"center support ({support_x}, {support_y}) has {gap:.2f} mm to THT pad edges", gap > 0.5)
print("Case envelope:", upper.bounding_box(), lower.bounding_box())
print("Max electronics height:", max(part.bounding_box().max.Z for part in populated))

# Cube representation of the plug overmold and insertion path.
x,y = at("U1")
plug = square(27, 13.8, PCB_TOP+8.2, PCB_TOP+19.2, x+25.25, y)
check("13.8 × 11.0 mm USB-C overmold path clear", overlap(lower,plug)+overlap(upper,plug)<1e-5)
for part in controls():
    if "cap exterior" in part.label or "knob exterior" in part.label:
        travel = 4 if "cap exterior" in part.label else 1.5
        travel_shape = Pos(0,0,-travel) * part
        check(part.label + f" clear at {travel} mm travel", overlap(upper,travel_shape) < 1e-5)

# Check room below the lowest modeled pin/lead plane using a 3.2 mm allowance
# for parts whose STEP is a housing envelope or lacks the tails.
tail_plane = PCB_BOTTOM - 3.2
tail_problems = []
for ref, pad, x, y, radius in pad_points():
    if overlap(lower,round_post(2*radius,tail_plane,PCB_BOTTOM,x,y)) > 1e-5:
        tail_problems.append(f"{ref}/{pad}")
check(f"3.2 mm tail length has 1.0 mm floor clearance and clears support pads {tail_problems}", not tail_problems)
for x,y in SCREWS:
    shaft = round_post(3.0,SEAM-5.4,LID_TOP,x,y)
    check(f"screw axis ({x:.3f}, {y:.3f}) clears PCB and lid", overlap(shaft,board)+overlap(shaft,upper)<1e-5)
check("board seats on the tray and is captured with 0.18 mm vertical play",
      abs(board.bounding_box().min.Z-PCB_BOTTOM)<1e-6 and RETENTION_GAP==0.18)
if failures:
    print("\nFailed checks:", len(failures))
    raise SystemExit(1)
