#!/usr/bin/env python3
"""Test curses input"""

import curses

def test(stdscr):
    # Setup
    curses.curs_set(0)
    stdscr.nodelay(1)
    stdscr.keypad(1)

    stdscr.addstr(0, 0, "Curses Input Test")
    stdscr.addstr(2, 0, "Press keys to test (Q to quit):")
    stdscr.addstr(4, 0, "Waiting for input...")

    y = 6
    while True:
        key = stdscr.getch()

        if key != -1:
            stdscr.move(y, 0)
            stdscr.clrtoeol()

            if key == curses.KEY_UP:
                stdscr.addstr(y, 0, "UP ARROW pressed!")
            elif key == curses.KEY_DOWN:
                stdscr.addstr(y, 0, "DOWN ARROW pressed!")
            elif key == ord(' '):
                stdscr.addstr(y, 0, "SPACE pressed!")
            elif key == ord('q') or key == ord('Q'):
                stdscr.addstr(y, 0, "Q pressed - Exiting...")
                stdscr.refresh()
                break
            elif key == ord('r') or key == ord('R'):
                stdscr.addstr(y, 0, "R pressed!")
            else:
                stdscr.addstr(y, 0, f"Key code: {key} (char: {chr(key) if 32 <= key < 127 else '?'})")

            y += 1
            if y > 20:
                y = 6

        stdscr.refresh()

if __name__ == "__main__":
    print("Testing curses input...")
    print("This will open a new screen.")
    print("Press ENTER to continue...")
    input()

    curses.wrapper(test)
    print("\nTest complete! Curses is working properly.")