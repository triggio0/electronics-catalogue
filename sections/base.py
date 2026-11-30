import curses
import tomllib
from pathlib import Path
from rendering.helpers import draw_2d, safe_addstr
from database import Database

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
    def __init__(self, key: str, database: Database  , pages: Pages):
        self.key = key
        self.database = database
        self.dirty = True
        self.large_word = LARGE_WORDS[key]
        self.component_art = COMPONENTS_ART[key]

        self.rows = []          # list of tuples/dicts from the database
        self.columns = [("id", 5, 1), ("resistance", 12, 3), ("tolerance", 11, 4), ('power', 7, 5), ("bands", 7, 6), ("smd", 6, 7), ("package", 10, 8), ("notes", 20, 9), ("qty", 5, 2)] # (header, min width, priority (1 is highest)) - order is as visualized
        self.selected = 0
        self.scroll = 0

        if key != 'res': return
        try:
            local_column_names = {col[0] for col in self.columns}
            db_column_names = set(database.columns(key))
            if local_column_names != db_column_names:
                raise Exception(f"column names do not correspond to database values for section {key}")
        except KeyError:
            pass

    def draw(self, pages: Pages):
        pages.left.erase()
        pages.right.erase()
        self.draw_title(pages.left)
        self.draw_art(pages.left)
        self.draw_left_extras(pages.left)
        self.draw_table(pages.right)
        self.dirty = False


    def handle_keypress(self, keypress):
        if keypress == ord('n'):
            self.add_component()
        elif keypress == ord('r'):
            self.update_component_count(self.highlited_component, 0)
        elif keypress == ord('+') or keypress == ord('='):
            pass
        elif keypress == ord('-'):
            pass
        elif keypress == curses.KEY_UP:
            pass
        elif keypress == curses.KEY_DOWN:
            pass
        elif keypress == curses.KEY_LEFT:
            pass
        elif keypress == curses.KEY_RIGHT:
            pass
        elif self.key == curses.KEY_BTAB:
            pass


    def draw_title(self, win):
        lage_section_name_lines = self.large_word["text"].splitlines()
        # large_word_h, large_word_w = (len(lage_section_name_lines), len(lage_section_name_lines[0]))
        large_word_y, large_word_x = (1, 1)
        draw_2d(win, large_word_y, large_word_x, lage_section_name_lines)

    def update_component_count(self, highlighted_component, n):
        pass

    def _generate_table_sizing(self, page):
        UPPER_BORDER, LOWER_BORDER, SIDES_BORDER = (4, 2, 3)
        page_h, page_w = page.getmaxyx()
        table_h, table_w = (page_h - (UPPER_BORDER + LOWER_BORDER), page_w - 2*SIDES_BORDER)
        table_y, table_x = (UPPER_BORDER, SIDES_BORDER)
        if table_h % 2 == 1: table_h -= 1
        return (table_h, table_w, table_y, table_x)
    
    # def draw_table(self, win):
    #     h, w = self.table_h, self.table_w
    #     header_h = 2                       # header + separator line
    #     visible = max(0, h - header_h)

    #     if self.selected < self.scroll:
    #         self.scroll = self.selected
    #     elif self.selected >= self.scroll + visible:
    #         self.scroll = self.selected - visible + 1

    #     x = self.table_x
    #     for name, width in self.columns:
    #         safe_addstr(win, self.table_y, x, name.ljust(width))
    #         x += width + 1
    #     safe_addstr(win, self.table_y + 1, self.table_x, "─" * (w - 1))

    #     # rows
    #     attr = ord('B')
    #     for i, row in enumerate(self.rows[self.scroll : self.scroll + visible]):
    #         y = self.table_y + header_h + i

             
    #         if attr == ord('A'): attr = ord('B')
    #         else: attr = ord('A')
    #         if self.scroll + i == self.selected: attr = ord('C')
    #         x = self.table_x

    #         # TODO: fix
    #         for (name, width), cell in zip(self.columns, row):
    #             text = str(cell)[:width].ljust(width, ' ')
    #             safe_addstr(win, y, x, text, attr)
    #             x += width + 1

    #     # scroll indicators
    #     if self.scroll > 0:
    #         safe_addstr(win, header_h, w - 2, "▲")
    #     if self.scroll + visible < len(self.rows):
    #         safe_addstr(win, h - 1, w - 2, "▼")

    def _get_column_distribution(self, table_width):
        order_of_importance = sorted(self.columns, key=lambda x: x[2])

        available_w = table_width + 1
        visualized_columns: list[str] = [] 
        largest_size = 0
        for column in order_of_importance:
            cost = column[1] + 1
            if available_w - cost < 0: continue
            available_w -= cost
            visualized_columns.append(column[0])
            if column[1] > largest_size: largest_size = column[1]

        to_distribute_each = available_w // len(visualized_columns)
        extra = available_w - (to_distribute_each * len(visualized_columns))
        extra_already_assigned = False

        final_ditrib: list[tuple[str, int]] = [] # (name, width)
        for column in self.columns:
            if column[0] not in visualized_columns:
                continue

            if column[1] == largest_size and not extra_already_assigned:
                extra_already_assigned = True
                final_ditrib.append((column[0], column[1] + to_distribute_each + extra))
            else:
                final_ditrib.append((column[0], column[1] + to_distribute_each))

        if not visualized_columns:
            return []
        return final_ditrib

    def _fit(self, text, width, ellipsis="..."):
        text = str(text)
        if len(text) <= width:
            return text.ljust(width)
        if width <= len(ellipsis):
            return text[:width]
        return text[:width - len(ellipsis)] + ellipsis

    def draw_table(self, win):
        t_h, t_w, t_y, t_x = self._generate_table_sizing(win)
        
        header_distrib = self._get_column_distribution(t_w)
        all_entries = self.database.get_entries(self.key)
        all_entries = self.format_entries(all_entries)
        visible_entries = min((t_h - 2), len(all_entries))

        for _ in range (100):
            if self.selected >= self.scroll + visible_entries:
                self.scroll += 1
            elif self.selected < self.scroll:
                self.scroll -= 1
            else: break

        x = t_x
        for name, width in header_distrib:
            safe_addstr(win, t_y, x, name.ljust(width))
            x += width + 1
        safe_addstr(win, t_y + 1, t_x, "─" * t_w)

        color = ord('A') if self.scroll % 2 == 0 else ord('B')
        for i in range(self.scroll, (self.scroll + visible_entries)):
            string = ""
            for col in header_distrib:
                type = col[0]
                content = all_entries[i][type]
                string += self._fit(content, col[1]) + " "
            safe_addstr(win, t_y + 2 + (i - self.scroll), t_x, string, color)
            if color == ord('A'): color = ord('B')
            else: color = ord('A')


    def format_entries(self, entries): return entries
    def handle_section_keypress(self, keypress): return False
    def draw_art(self, win): ...
    def draw_left_extras(self, win): ...
    def add_component(self): ...



    # def _draw_component_art(self):
    #     if not self.component_art_lines: return
    #     component_art_h, component_art_w = (len(self.component_art_lines), len(self.component_art_lines[0]))
    #     component_art_y, component_art_x = (13, (self.win_w - component_art_w)//2 ) # todo: decide spacing
    #     draw_2d(self.l_win, component_art_y, component_art_x, self.component_art_lines)
