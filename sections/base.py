import curses
import tomllib
from pathlib import Path
from rendering.helpers import draw_2d

LARGE_WORDS_PATH = Path(__file__).resolve().parent.parent / "graphics" / "large_words.toml"
COMPONENTS_ART_PATH = Path(__file__).resolve().parent.parent / "graphics" / "components_art.toml"

def load_large_words():
    with open(LARGE_WORDS_PATH, "rb") as f:
        return tomllib.load(f)
LARGE_WORDS = load_large_words()

def load_components_art():
    with open(COMPONENTS_ART_PATH, "rb") as f:
        return tomllib.load(f)
COMPONENTS_ART = load_components_art()


class Pages:
    def __init__(self, tuple):
        self.left, self.right = tuple
        self.h, self.w = self.left.getmaxyx()


class Section:
    def __init__(self, key, database):
        self.key = key
        self.database = database
        self.dirty = True
        self.large_word = LARGE_WORDS[key]
        self.component_art = COMPONENTS_ART[key]

    def draw(self, pages: Pages):
        pages.left.erase()
        pages.right.erase()
        self.draw_title(pages.left)
        self.draw_art(pages.left)
        self.draw_left_extras(pages.left)
        self.draw_table(pages.right)
        self.dirty = False


    def handle_keypress(self, keypress):
        if keypress == ord(''):
            pass

    def draw_title(self, win):
        lage_section_name_lines = self.large_word["text"].splitlines()
        # large_word_h, large_word_w = (len(lage_section_name_lines), len(lage_section_name_lines[0]))
        large_word_y, large_word_x = (1, 1)
        draw_2d(win, large_word_y, large_word_x, lage_section_name_lines)

    def handle_section_keypress(self, keypress): return False
    def draw_art(self, win): ...
    def draw_left_extras(self, win): ...
    def draw_table(self, win): ...



    # def _draw_component_art(self):
    #     if not self.component_art_lines: return
    #     component_art_h, component_art_w = (len(self.component_art_lines), len(self.component_art_lines[0]))
    #     component_art_y, component_art_x = (13, (self.win_w - component_art_w)//2 ) # todo: decide spacing
    #     draw_2d(self.l_win, component_art_y, component_art_x, self.component_art_lines)