#!/usr/bin/env python3

import random
import os
import sys
import math

class SnakesAndLaddersGame:
    def __init__(self):
        self.board_size = 100
        self.players = {}
        self.player_symbols = ['@', '#', '$', '%']
        self.current_player = 0
        self.num_players = 0

        self.snakes = {
            98: 78,
            87: 24,
            62: 19,
            54: 17,
            44: 5,
            31: 9
        }

        self.ladders = {
            3: 22,
            8: 30,
            28: 84,
            58: 77,
            72: 91,
            80: 99,
            15: 44
        }

    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')

    def get_board_position(self, square):
        if square < 1 or square > 100:
            return None
        square = square - 1
        row = 9 - (square // 10)
        col = square % 10
        if (9 - row) % 2 == 1:
            col = 9 - col
        return (row, col)

    def get_display_coords(self, square):
        """Get the center coordinates of a square in the display grid"""
        row, col = self.get_board_position(square)
        # Each cell is 7x5 characters
        display_row = row * 5 + 2
        display_col = col * 7 + 3
        return display_row, display_col

    def draw_path(self, display, start_square, end_square, path_type='snake'):
        """Draw a path between two squares"""
        start_row, start_col = self.get_display_coords(start_square)
        end_row, end_col = self.get_display_coords(end_square)

        if path_type == 'snake':
            # Draw snake body with curves
            if abs(start_row - end_row) > 1:
                # Vertical snake
                step = 1 if end_row > start_row else -1
                current_row = start_row + step

                # Create a wavy pattern for snake body
                wave = 0
                while current_row != end_row:
                    col_offset = wave % 3 - 1  # Creates -1, 0, 1 pattern
                    draw_col = start_col + col_offset

                    if 0 <= draw_col < len(display[0]):
                        if display[current_row][draw_col] == ' ':
                            display[current_row][draw_col] = '~'

                    current_row += step
                    wave += 1

            # Connect horizontally if needed
            if abs(start_col - end_col) > 1:
                step = 1 if end_col > start_col else -1
                current_col = start_col
                while current_col != end_col:
                    if display[end_row][current_col] == ' ':
                        display[end_row][current_col] = '~'
                    current_col += step

        else:  # ladder
            # Draw ladder rungs
            if abs(start_row - end_row) > 1:
                # Determine ladder column positions for rails
                left_rail = min(start_col, end_col) - 1
                right_rail = min(start_col, end_col) + 1

                # Draw vertical rails
                for r in range(min(start_row, end_row), max(start_row, end_row) + 1):
                    if 0 <= left_rail < len(display[0]):
                        if display[r][left_rail] == ' ':
                            display[r][left_rail] = '│'
                    if 0 <= right_rail < len(display[0]):
                        if display[r][right_rail] == ' ':
                            display[r][right_rail] = '│'

                # Draw rungs every 2 rows
                for r in range(min(start_row, end_row) + 1, max(start_row, end_row), 2):
                    for c in range(left_rail + 1, right_rail):
                        if 0 <= c < len(display[0]):
                            if display[r][c] == ' ':
                                display[r][c] = '─'

    def create_enhanced_board(self):
        # Create a larger display grid
        # Each cell is 7 characters wide and 5 characters tall
        display_rows = 51  # 10 rows * 5 + 1
        display_cols = 71  # 10 cols * 7 + 1
        display = [[' ' for _ in range(display_cols)] for _ in range(display_rows)]

        # Draw grid borders
        for i in range(11):
            for j in range(display_cols):
                display[i * 5][j] = '─'

        for j in range(11):
            for i in range(display_rows):
                display[i][j * 7] = '│'

        # Draw intersections
        for i in range(11):
            for j in range(11):
                display[i * 5][j * 7] = '+'

        # Add square numbers
        for square in range(1, 101):
            row, col = self.get_board_position(square)
            display_row = row * 5 + 1
            display_col = col * 7 + 1

            num_str = f'{square:3d}'
            for k, char in enumerate(num_str):
                display[display_row][display_col + k] = char

        # Draw snakes first (so ladders can overlay if needed)
        for head, tail in self.snakes.items():
            # Draw the snake path
            self.draw_path(display, head, tail, 'snake')

            # Mark snake head
            head_row, head_col = self.get_display_coords(head)
            display[head_row][head_col - 1] = '('
            display[head_row][head_col] = '●'
            display[head_row][head_col + 1] = ')'
            display[head_row + 1][head_col] = '▼'  # Arrow pointing down

            # Mark snake tail
            tail_row, tail_col = self.get_display_coords(tail)
            display[tail_row][tail_col] = '⌒'
            display[tail_row - 1][tail_col - 1] = '\\'
            display[tail_row - 1][tail_col + 1] = '/'

        # Draw ladders
        for bottom, top in self.ladders.items():
            # Draw the ladder path
            self.draw_path(display, bottom, top, 'ladder')

            # Mark ladder bottom
            bottom_row, bottom_col = self.get_display_coords(bottom)
            display[bottom_row][bottom_col - 2] = '['
            display[bottom_row][bottom_col - 1] = '═'
            display[bottom_row][bottom_col] = '╬'
            display[bottom_row][bottom_col + 1] = '═'
            display[bottom_row][bottom_col + 2] = ']'
            display[bottom_row - 1][bottom_col] = '▲'  # Arrow pointing up

            # Mark ladder top
            top_row, top_col = self.get_display_coords(top)
            display[top_row][top_col - 2] = '╔'
            display[top_row][top_col - 1] = '═'
            display[top_row][top_col] = '◊'
            display[top_row][top_col + 1] = '═'
            display[top_row][top_col + 2] = '╗'
            display[top_row + 1][top_col] = '★'  # Star at top

        # Add player positions
        for player_id, position in self.players.items():
            if position > 0 and position <= 100:
                row, col = self.get_board_position(position)
                display_row = row * 5 + 3
                display_col = col * 7 + 3

                # Place player symbol
                display[display_row][display_col] = self.player_symbols[player_id]
                # Add brackets around player
                if display[display_row][display_col - 1] == ' ':
                    display[display_row][display_col - 1] = '['
                if display[display_row][display_col + 1] == ' ':
                    display[display_row][display_col + 1] = ']'

        return display

    def display_board(self):
        self.clear_screen()
        print("\n" + "="*71)
        print("                    SNAKES AND LADDERS GAME")
        print("="*71)

        print("\nPLAYERS:")
        for pid in range(self.num_players):
            pos = self.players[pid]
            status = ""
            if pos in self.snakes:
                status = " (ON SNAKE HEAD!)"
            elif pos in self.ladders:
                status = " (ON LADDER!)"
            print(f"  Player {pid + 1} [{self.player_symbols[pid]}]: Square {pos}{status}")

        print("\n" + "="*71)
        print("GAME BOARD:")
        print()

        display = self.create_enhanced_board()
        for row in display:
            print(''.join(row))

        print("\n" + "="*71)
        print("LEGEND:")
        print("  SNAKES:                      LADDERS:")
        print("  (●) + ▼ = Snake Head         [═╬═] + ▲ = Ladder Bottom")
        print("  ~~~ = Snake Body             │ ─ │ = Ladder Rungs")
        print("  \\⌒/ = Snake Tail            ╔═◊═╗ + ★ = Ladder Top")
        print("  Players: [@] [#] [$] [%]")

        print("\nSNAKE PATHS (Head→Tail):")
        for head, tail in sorted(self.snakes.items(), reverse=True):
            print(f"  {head:3d} ──→ {tail:3d}")

        print("\nLADDER PATHS (Bottom→Top):")
        for bottom, top in sorted(self.ladders.items()):
            print(f"  {bottom:3d} ──→ {top:3d}")

        print("\n" + "="*71)

    def roll_dice(self):
        return random.randint(1, 6)

    def move_player(self, player_id, steps):
        current_pos = self.players[player_id]
        new_pos = current_pos + steps

        if new_pos > 100:
            print(f"\n⚠ Roll of {steps} is too high. Need exactly {100 - current_pos} to win.")
            print(f"  Staying at square {current_pos}.")
            return current_pos, False

        self.players[player_id] = new_pos

        if new_pos in self.snakes:
            tail = self.snakes[new_pos]
            print(f"\n🐍 OH NO! Hit a snake head at {new_pos}!")
            print(f"   Sliding down to tail at {tail}...")
            self.players[player_id] = tail
            return tail, False

        if new_pos in self.ladders:
            top = self.ladders[new_pos]
            print(f"\n🪜 EXCELLENT! Found a ladder at {new_pos}!")
            print(f"   Climbing up to {top}...")
            self.players[player_id] = top
            return top, False

        if new_pos == 100:
            return new_pos, True

        return new_pos, False

    def play_turn(self):
        player_id = self.current_player
        player_num = player_id + 1
        symbol = self.player_symbols[player_id]

        print(f"\nPlayer {player_num} [{symbol}]'s turn!")
        print(f"Current position: Square {self.players[player_id]}")

        while True:
            command = input("\nPress ENTER to roll dice (or 'q' to quit): ").strip().lower()

            if command == 'q':
                print("\nThanks for playing!")
                return True

            if command == '':
                break
            else:
                print("Invalid input. Press ENTER to roll dice.")

        roll = self.roll_dice()
        print(f"\n🎲 Rolled: {roll}")

        old_pos = self.players[player_id]
        new_pos, won = self.move_player(player_id, roll)

        if won:
            self.display_board()
            print(f"\n🏆 CONGRATULATIONS! Player {player_num} [{symbol}] WINS! 🏆")
            print(f"   Successfully reached square 100!")
            return True

        if old_pos != new_pos:
            print(f"   Moved from square {old_pos} to square {new_pos}")

        if roll == 6:
            print("\n⚡ Rolled a 6! Get another turn!")
            input("Press ENTER to continue...")
            return False

        self.current_player = (self.current_player + 1) % self.num_players

        input("\nPress ENTER to continue...")
        return False

    def setup_game(self):
        self.clear_screen()
        print("\n" + "="*71)
        print("                WELCOME TO SNAKES AND LADDERS!")
        print("="*71)

        print("\n📖 GAME RULES:")
        print("  • Roll dice (1-6) to move forward")
        print("  • Land on a ladder bottom [═╬═] to climb UP to the top")
        print("  • Land on a snake head (●) to slide DOWN to its tail")
        print("  • First player to reach EXACTLY square 100 wins!")
        print("  • Rolling a 6 gives you an extra turn")
        print("  • If your roll exceeds 100, you stay in place")

        print("\n🎮 VISUAL GUIDE:")
        print("  SNAKES - Avoid the heads!")
        print("    (●) with ▼ = Snake Head (where you land)")
        print("    ~~~ = Snake body showing the path down")
        print("    \\⌒/ = Snake Tail (where you end up)")

        print("\n  LADDERS - Aim for the bottoms!")
        print("    [═╬═] with ▲ = Ladder Bottom (where you land)")
        print("    │─│ = Ladder rungs showing the path up")
        print("    ╔═◊═╗ with ★ = Ladder Top (where you end up)")

        print("\n⌨️  CONTROLS:")
        print("  • Press ENTER to roll dice")
        print("  • Type 'q' and ENTER to quit")

        while True:
            try:
                num = input("\n👥 How many players? (1-4): ").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                else:
                    print("Please enter a number between 1 and 4.")
            except:
                print("Invalid input. Please enter a number between 1 and 4.")

        for i in range(self.num_players):
            self.players[i] = 0

        print(f"\n✅ {self.num_players} players ready!")
        print("\nPlayer symbols:")
        for i in range(self.num_players):
            print(f"  Player {i + 1}: [{self.player_symbols[i]}]")

        input("\n🎯 Press ENTER to start the game...")

    def run(self):
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_board()
            game_over = self.play_turn()

        print("\n🎮 Game Over!")
        input("Press ENTER to exit...")

if __name__ == "__main__":
    game = SnakesAndLaddersGame()
    try:
        game.run()
    except KeyboardInterrupt:
        print("\n\n🛑 Game interrupted. Goodbye!")
        sys.exit(0)