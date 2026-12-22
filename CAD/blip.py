"""Blip case and fit references, millimeters. PCB coordinates come from KiCad."""
from functools import lru_cache
from math import cos, radians, sin
from pathlib import Path

from build123d import (
    Align, Box, Color, Compound, Cylinder, Pos, RectangleRounded, Rot,
    extrude, import_step,
)

from layout import nodes, parse, val

HERE = Path(__file__).resolve().parent
REFERENCE = HERE / "Reference"
BOARD = parse(HERE.parent / "PCB" / "Hackpad.kicad_pcb")
FOOTPRINTS = {
    next(prop[2] for prop in nodes(fp, "property") if prop[1] == "Reference"): fp
    for fp in nodes(BOARD, "footprint")
}
OUTLINE, = [item for item in nodes(BOARD, "gr_rect") if val(item, "layer") == ["Edge.Cuts"]]
WEST, NORTH = map(float, val(OUTLINE, "start"))
EAST, SOUTH = map(float, val(OUTLINE, "end"))
CX, CY = (WEST + EAST) / 2, (NORTH + SOUTH) / 2
WIDTH, DEPTH = EAST - WEST, SOUTH - NORTH

FLOOR = 2.4
PCB_BOTTOM = 6.6
PCB_THICKNESS = 1.51  # Fresh KiCad STEP stackup.
PCB_TOP = PCB_BOTTOM + PCB_THICKNESS
LID_THICKNESS = 2.6
LID_TOP = PCB_TOP + 10.2
SEAM = LID_TOP - LID_THICKNESS
EDGE_GAP = 0.35
RETENTION_GAP = 0.18
MARGIN = 7.0
WALL = 2.4
CASE_WIDTH, CASE_DEPTH = WIDTH + 2 * MARGIN, DEPTH + 2 * MARGIN
SCREWS = [(sx * (WIDTH / 2 + 3.45), sy * (DEPTH / 2 + 3.45))
          for sx in (-1, 1) for sy in (-1, 1)]
SIDE_GUIDE_Y = (43.0, 24.0, -17.0, -52.0)
END_GUIDE_X = (-32.0, 32.0)
CENTER_SUPPORTS = ((-15, -30), (15, 31))
SOCKET_HEIGHT = 8.51
PIN_HEADER_CARRIER = 2.54
ENCODER_DIAMETER = 7.6

MIN_Z = (Align.CENTER, Align.CENTER, Align.MIN)


def xy(kicad_x, kicad_y):
    return kicad_x - CX, CY - kicad_y


def at(ref):
    return xy(*map(float, val(FOOTPRINTS[ref], "at")[:2]))


def pad_points():
    for ref, fp in FOOTPRINTS.items():
        fx, fy, *angle = map(float, val(fp, "at"))
        theta = radians(angle[0] if angle else 0)
        for pad in nodes(fp, "pad"):
            if not nodes(pad, "drill"):
                continue
            px, py, *_ = map(float, val(pad, "at"))
            yield ref, pad[1], *xy(
                fx + px*cos(theta) + py*sin(theta),
                fy - px*sin(theta) + py*cos(theta),
            ), max(map(float, val(pad, "size")))/2


def square(width, depth, low, high, x=0, y=0):
    return Pos(x, y, low) * Box(width, depth, high-low, align=MIN_Z)


def round_box(width, depth, radius, low, high, x=0, y=0):
    return Pos(x, y, low) * extrude(RectangleRounded(width, depth, radius), amount=high-low)


def round_post(diameter, low, high, x, y):
    return Pos(x, y, low) * Cylinder(diameter/2, high-low, align=MIN_Z)


def labeled(shape, name, color):
    shape.label = name
    shape.color = Color(*color)
    return shape


def edge_blocks(low, high, overlap, width, guide):
    """Blocks extend outward to the wall or stop just inside it."""
    inner_x, inner_y = WIDTH/2 - overlap, DEPTH/2 - overlap
    outer_x = CASE_WIDTH/2 - WALL + (0.35 if guide else -0.35)
    outer_y = CASE_DEPTH/2 - WALL + (0.35 if guide else -0.35)
    for side in (-1, 1):
        for y in SIDE_GUIDE_Y:
            yield square(outer_x-inner_x, width, low, high,
                         side*(inner_x+outer_x)/2, y)
        for x in END_GUIDE_X:
            yield square(width, outer_y-inner_y, low, high,
                         x, side*(inner_y+outer_y)/2)


def base():
    tray = round_box(CASE_WIDTH, CASE_DEPTH, 4, 0, SEAM)
    cavity = round_box(CASE_WIDTH-2*WALL, CASE_DEPTH-2*WALL, 2, FLOOR, SEAM+1)
    tray -= cavity
    tray += list(edge_blocks(FLOOR-0.2, PCB_BOTTOM, 1.9, 7.0, True))
    tray += list(edge_blocks(FLOOR-0.2, PCB_TOP-0.05, -EDGE_GAP, 7.0, True))
    tray += [round_post(5, FLOOR-0.2, PCB_BOTTOM, x, y) for x, y in CENTER_SUPPORTS]
    tray += [round_post(6.8, FLOOR-0.2, SEAM, x, y) for x, y in SCREWS]
    tray -= [round_post(2.65, SEAM-7.5, SEAM+1, x, y) for x, y in SCREWS]

    # Open-top USB-C entry allows the overmold to pass without a printed bridge.
    _, port_y = at("U1")
    tray -= square(10, 15.6, PCB_TOP+6.8, SEAM+1, CASE_WIDTH/2, port_y)
    return labeled(tray, "Lower tray with PCB seats and screw bosses", (0.15, 0.22, 0.29))


def key_bank():
    key_centers = [at(f"SW{n}") for n in range(1, 13)]
    xs, ys = zip(*key_centers)
    return (max(xs)-min(xs)+19.6, max(ys)-min(ys)+19.6,
            (max(xs)+min(xs))/2, (max(ys)+min(ys))/2)


def openings():
    low, high = SEAM-0.2, LID_TOP+1
    w, d, x, y = key_bank()
    yield round_box(w, d, 1.0, low, high, x, y)
    yield square(93.4, 32.9, low, high, *at("DS1"))
    gx, gy = at("U2")
    yield square(11.8, 4.0, low, high, gx, gy+11.5)
    x, y = at("U1")
    yield round_box(24.8, 19.3, 1, low, high, x, y)
    yield square(24, 15.6, low, high, x + 12.5, y)
    for ref in ("SW13", "SW14"):
        x, y = at(ref)
        yield round_post(ENCODER_DIAMETER, low, high, x+7.5, y-2.5)


def lid():
    panel = round_box(CASE_WIDTH, CASE_DEPTH, 4, SEAM, LID_TOP)
    # Four locating stops and four edge-side stops keep the PCB captive.
    panel += list(edge_blocks(PCB_TOP+RETENTION_GAP, SEAM+0.15, 1.9, 6, False))
    panel -= list(openings())
    panel -= [round_post(3.45, SEAM-0.3, LID_TOP+1, x, y) for x, y in SCREWS]
    return labeled(panel, "Removable control deck", (0.28, 0.43, 0.52))


@lru_cache(maxsize=1)
def kicad_components():
    source = import_step(REFERENCE / "KiCad-PCB-and-stock-models.step")
    shift = Pos(-CX, CY, PCB_BOTTOM)
    board = next(item for item in source.children if item.label.endswith("_PCB"))
    pcb = labeled(shift * board, "Blip PCB — KiCad revision one", (0.10, 0.41, 0.31))
    stock = []
    for item in source.children:
        if item is board:
            continue
        part = shift * item
        if item.label.startswith("DIP"):
            part = Pos(0, 0, 3.71) * part
        stock.append(part)
    return pcb, stock


def character_display():
    model = import_step(REFERENCE / "Character.step")
    x, y = at("DS1")
    return labeled(Pos(x, y, PCB_TOP+SOCKET_HEIGHT+PIN_HEADER_CARRIER) *
                   Rot(90, 0, 0) * model, "DS1 — Newhaven OLED STEP", (0.12, 0.32, 0.28))


def graphic_display():
    model = import_step(REFERENCE / "Graphic.step")
    x, y = at("U2")
    return labeled(Pos(x, y, PCB_TOP+SOCKET_HEIGHT) * Rot(90, 0, 0) * model,
                   "U2 — DisplayModule graphical OLED STEP", (0.11, 0.35, 0.30))


def controller():
    # Center the supplier model on its PCB, orient the plug towards the KiCad USB-C arrow.
    model = import_step(REFERENCE / "XIAO.step")
    x, y = at("U1")
    return labeled(Pos(x, y, PCB_TOP+SOCKET_HEIGHT+PIN_HEADER_CARRIER) *
                   Rot(90, 0, 0) * Pos(-1.8041587, 0.25, 6.1114) * model,
                   "U1 — Seeed XIAO ESP32-S3 supplier STEP", (0.16, 0.35, 0.30))


def sockets():
    dark = (0.16, 0.18, 0.20)
    x, y = at("U1")
    for offset in (-7.62, 7.62):
        yield labeled(square(18.3, 2.5, PCB_TOP, PCB_TOP+SOCKET_HEIGHT,
                             x, y+offset), "XIAO socket envelope", dark)
    for ref, length, offset in (("DS1", 51.35, 14.25), ("U2", 10.67, 11.5)):
        x, y = at(ref)
        yield labeled(square(length, 2.5, PCB_TOP, PCB_TOP+SOCKET_HEIGHT,
                             x, y+offset), f"{ref} socket envelope", dark)
    x, y = xy(139.5, 70.495)
    yield labeled(square(35.5, 10.1, PCB_TOP, PCB_TOP+3.71, x, y),
                  "U3 narrow 7.62 mm DIP socket envelope", dark)


def controls():
    for n in range(1, 13):
        x, y = at(f"SW{n}")
        housing = square(15.6, 15.6, PCB_TOP, PCB_TOP+10.3, x, y)
        stem = round_post(5.6, PCB_TOP+10.2, PCB_TOP+14, x, y)
        yield labeled(housing+stem, f"SW{n} — MX keyswitch envelope", (0.25, 0.26, 0.28))
        yield labeled(round_box(18.1, 18.1, 1.3, PCB_TOP+10.8, PCB_TOP+17.8, x, y),
                      f"Key {n} — nominal 1u cap exterior", (0.78, 0.81, 0.80))
    for ref in ("SW13", "SW14"):
        x, y = at(ref)
        x, y = x+7.5, y-2.5
        body = square(12.0, 11.7, PCB_TOP, PCB_TOP+4.5, x, y)
        bushing = round_post(7, PCB_TOP+4.3, PCB_TOP+11.5, x, y)
        shaft = round_post(6, PCB_TOP+11.3, PCB_TOP+24.5, x, y)
        yield labeled(body+bushing+shaft, f"{ref} — EC11E encoder envelope", (0.55, 0.57, 0.58))
        yield labeled(round_post(18, PCB_TOP+14.3, PCB_TOP+27, x, y),
                      f"{ref} — nominal 18 mm knob exterior", (0.80, 0.50, 0.25))


def electronics():
    pcb, stock = kicad_components()
    return [pcb, *stock, *sockets(), character_display(), graphic_display(), controller(), *controls()]


def assembly():
    return Compound(
        label="Blip Hackpad — enclosure fit assembly",
        children=[base(), lid(), Compound(label="Revision-one electronics", children=electronics())],
    )


def print_lid():
    return Pos(0, 0, LID_TOP) * Rot(180, 0, 0) * lid()
