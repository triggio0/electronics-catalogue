import curses



def init_colors():
    curses.start_color()
    curses.use_default_colors()

    curses.init_pair(ord('A'), -1 , 238)    # light grey background
    curses.init_pair(ord('B'), -1 , -1)    # dark grey background