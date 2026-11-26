import curses
import tomllib
from pathlib import Path
from rendering.helpers import draw_2d

LARGE_WORDS_PATH = Path(__file__).resolve().parent / "graphics" / "large_words.toml"
COMPONENTS_ART_PATH = Path(__file__).resolve().parent / "graphics" / "components_art.toml"

def load_large_words():
    with open(LARGE_WORDS_PATH, "rb") as f:
        return tomllib.load(f)
LARGE_WORDS = load_large_words()

def load_components_art():
    with open(COMPONENTS_ART_PATH, "rb") as f:
        return tomllib.load(f)
COMPONENTS_ART = load_components_art()

    
class Sections:

    key = None
    l_win = None
    r_win = None


    def __init__(self, section: str):
        self.section = section

        if Sections.l_win is None or Sections.r_win is None:
            raise Exception ("left or right page window not initialized")

        self.lage_section_name_lines = LARGE_WORDS[self.section]["text"].splitlines()
        self.component_art_lines = COMPONENTS_ART[self.section]["text"].splitlines()

    @classmethod
    def set_windows(cls, l_win, r_win):
        cls.l_win, cls.r_win = l_win, r_win
        cls.win_h, cls.win_w = l_win.getmaxyx()
        if (cls.win_h, cls.win_w) != r_win.getmaxyx():
            raise Exception("the two pages must be the same size!")

    def which_section(self):
        return self.section

    def _draw_large_section_name(self):
        if not self.lage_section_name_lines: return
        large_word_h, large_word_w = (len(self.lage_section_name_lines), len(self.lage_section_name_lines[0]))
        large_word_y, large_word_x = (1, 1)
        draw_2d(self.l_win, large_word_y, large_word_x, self.lage_section_name_lines)
        return large_word_y + large_word_h

    

    def generate_table():
        pass

    def draw_scene(self):
            self._draw_large_section_name()
            self._draw_component_art()

    def update(self, keypress):
        pass