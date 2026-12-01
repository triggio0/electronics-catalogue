import curses
from enum import IntEnum


class Color(IntEnum):
    ROW_EVEN        = 1
    ROW_ODD         = 2
    ROW_SELECTED    = 3
    HEADER          = 4
    HEADER_SELECTED = 5
    SEARCH_TEXT     = 6
    SEARCH_HINT     = 7

_PALETTE = {
    Color.ROW_EVEN:        (-1,  238),
    Color.ROW_ODD:         (-1,  -1),
    Color.ROW_SELECTED:    (235, 252),
    Color.HEADER:          (-1,  -1),
    Color.HEADER_SELECTED: (235, 252),
    Color.SEARCH_TEXT:     (-1,  238),
    Color.SEARCH_HINT:     (240, -1),
}


def init_colors():
    curses.start_color()
    curses.use_default_colors()
    for color, (fg, bg) in _PALETTE.items():
        curses.init_pair(color.value, fg, bg)