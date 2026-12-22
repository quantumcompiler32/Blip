"""Low-material ring retaining the enclosure's exact PCB seat and guide geometry."""
from blip import CASE_DEPTH, CASE_WIDTH, PCB_TOP, base, labeled, round_box

RING_WIDTH = 11.0

def gen_step():
    height_limit = round_box(CASE_WIDTH + 2, CASE_DEPTH + 2, 4, -1, PCB_TOP)
    middle = round_box(CASE_WIDTH - 2*RING_WIDTH, CASE_DEPTH - 2*RING_WIDTH,
                       3, -1, PCB_TOP + 1)
    return labeled((base() & height_limit) - middle, "Blip perimeter fit gauge",
                   (0.15, 0.22, 0.29))
