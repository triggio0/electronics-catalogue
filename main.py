import time
import curses
from state_machine import Application



def main(stdscr):
    try:
        curses.curs_set(0)      # hide cursor
    except curses.error:
        pass

    app = Application(stdscr)
    stdscr.nodelay(True)
    
    

    while True:
        curses.doupdate()

        key = stdscr.getch()
        app.update(key)

        time.sleep(0.01)

    
    

if __name__ == "__main__":
    curses.wrapper(main)