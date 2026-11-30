import curses

def main(stdscr):
    curses.start_color()
    curses.use_default_colors()

    height, width = stdscr.getmaxyx()

    # Each box is 4 characters wide
    box_width = 4
    cols = min(16, width // box_width)

    # Define color pairs
    max_pairs = min(256, curses.COLOR_PAIRS - 1)

    for i in range(max_pairs):
        curses.init_pair(i + 1, i, -1)

    for i in range(256):
        y = i // 16
        x = (i % 16) * box_width

        if y >= height:
            break

        if i >= max_pairs:
            continue

        color = curses.color_pair(i + 1)

        # Draw colored box
        stdscr.addstr(y, x, f" {i:03} ", color | curses.A_REVERSE)

    stdscr.refresh()
    stdscr.getch()


curses.wrapper(main)