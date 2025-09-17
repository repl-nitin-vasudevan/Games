#!/usr/bin/env python3
"""
ASCII Tic-Tac-Toe Game
A complete, playable two-player Tic-Tac-Toe game with keyboard controls
"""

import os
import sys
import termios
import tty
from typing import List, Tuple, Optional

class TicTacToe:
    def __init__(self):
        self.board = [[' ' for _ in range(3)] for _ in range(3)]
        self.current_player = 'X'
        self.cursor_position = 4  # Start in center (0-8 numbering)
        self.game_over = False
        self.winner = None

    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')

    def display_board(self):
        self.clear_screen()

        print("\n" + "="*40)
        print("         TIC-TAC-TOE GAME")
        print("="*40 + "\n")

        position_number = 0
        for i in range(3):
            row_display = " "
            for j in range(3):
                cell = self.board[i][j]

                if cell == ' ':
                    display_char = str(position_number + 1)
                else:
                    display_char = cell

                if position_number == self.cursor_position:
                    row_display += f"[{display_char}]"
                else:
                    row_display += f" {display_char} "

                if j < 2:
                    row_display += " | "

                position_number += 1

            print(row_display)
            if i < 2:
                print(" " + "-"*17)

        print("\n" + "-"*40)

        if not self.game_over:
            print(f"Current Player: {self.current_player}")
            print(f"Position: {self.cursor_position + 1}")
            print("\nControls:")
            print("  Arrow Keys / WASD: Move cursor")
            print("  Enter: Place symbol")
            print("  Q: Quit game")
        else:
            if self.winner:
                print(f"🎉 Player {self.winner} WINS! 🎉")
            else:
                print("🤝 It's a DRAW! 🤝")
            print("\nPress R to restart or Q to quit")

        print("-"*40)

    def get_key_press(self) -> str:
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            key = sys.stdin.read(1)

            if key == '\x1b':
                key += sys.stdin.read(2)
                if key == '\x1b[A':
                    return 'up'
                elif key == '\x1b[B':
                    return 'down'
                elif key == '\x1b[C':
                    return 'right'
                elif key == '\x1b[D':
                    return 'left'
            elif key.lower() == 'w':
                return 'up'
            elif key.lower() == 's':
                return 'down'
            elif key.lower() == 'a':
                return 'left'
            elif key.lower() == 'd':
                return 'right'
            elif key == '\r' or key == '\n':
                return 'enter'
            elif key.lower() == 'q':
                return 'quit'
            elif key.lower() == 'r':
                return 'restart'

            return key
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

    def move_cursor(self, direction: str):
        row = self.cursor_position // 3
        col = self.cursor_position % 3

        if direction == 'up' and row > 0:
            row -= 1
        elif direction == 'down' and row < 2:
            row += 1
        elif direction == 'left' and col > 0:
            col -= 1
        elif direction == 'right' and col < 2:
            col += 1

        self.cursor_position = row * 3 + col

    def place_symbol(self) -> bool:
        row = self.cursor_position // 3
        col = self.cursor_position % 3

        if self.board[row][col] == ' ':
            self.board[row][col] = self.current_player
            return True
        return False

    def check_winner(self) -> Optional[str]:
        for i in range(3):
            if (self.board[i][0] == self.board[i][1] == self.board[i][2] != ' '):
                return self.board[i][0]

            if (self.board[0][i] == self.board[1][i] == self.board[2][i] != ' '):
                return self.board[0][i]

        if (self.board[0][0] == self.board[1][1] == self.board[2][2] != ' '):
            return self.board[0][0]

        if (self.board[0][2] == self.board[1][1] == self.board[2][0] != ' '):
            return self.board[0][2]

        return None

    def check_draw(self) -> bool:
        for row in self.board:
            if ' ' in row:
                return False
        return True

    def switch_player(self):
        self.current_player = 'O' if self.current_player == 'X' else 'X'

    def reset_game(self):
        self.__init__()

    def run(self):
        self.display_board()

        print("\n" + "="*40)
        print("      WELCOME TO TIC-TAC-TOE!")
        print("="*40)
        print("\nRules:")
        print("• Player X always goes first")
        print("• Get 3 in a row to win!")
        print("• Use arrow keys or WASD to move")
        print("• Press Enter to place your symbol")
        print("\nPress any key to start...")
        self.get_key_press()

        while True:
            self.display_board()

            key = self.get_key_press()

            if key == 'quit':
                print("\nThanks for playing! Goodbye!")
                break

            if self.game_over:
                if key == 'restart':
                    self.reset_game()
                continue

            if key in ['up', 'down', 'left', 'right']:
                self.move_cursor(key)
            elif key == 'enter':
                if self.place_symbol():
                    self.winner = self.check_winner()
                    if self.winner:
                        self.game_over = True
                    elif self.check_draw():
                        self.game_over = True
                    else:
                        self.switch_player()

def main():
    try:
        game = TicTacToe()
        game.run()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Goodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\nAn error occurred: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()