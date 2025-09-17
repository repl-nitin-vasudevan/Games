#!/usr/bin/env python3

import random
import os
import sys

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

    def create_enhanced_board(self):
        # Create a larger display grid for better visuals
        # Each cell is 5x3 characters to allow for connections
        display_rows = 31  # 10 rows * 3 + 1 for borders
        display_cols = 51  # 10 cols * 5 + 1 for borders
        display = [[' ' for _ in range(display_cols)] for _ in range(display_rows)]

        # Draw grid borders and cells
        for i in range(11):
            for j in range(display_cols):
                display[i * 3][j] = '-'

        for j in range(11):
            for i in range(display_rows):
                display[i][j * 5] = '|'

        # Add square numbers
        for square in range(1, 101):
            row, col = self.get_board_position(square)
            display_row = row * 3 + 1
            display_col = col * 5 + 1

            # Format square number
            num_str = f'{square:3d}'
            for k, char in enumerate(num_str):
                display[display_row][display_col + k] = char

        # Draw snakes with visual connections
        for head, tail in self.snakes.items():
            head_row, head_col = self.get_board_position(head)
            tail_row, tail_col = self.get_board_position(tail)

            # Mark snake head with special symbol
            display_row = head_row * 3 + 2
            display_col = head_col * 5 + 2
            display[display_row][display_col] = '●'  # Snake head
            display[display_row][display_col + 1] = '─'
            display[display_row][display_col + 2] = '>'

            # Mark snake tail
            display_row = tail_row * 3 + 2
            display_col = tail_col * 5 + 2
            display[display_row][display_col] = '~'
            display[display_row][display_col + 1] = '~'
            display[display_row][display_col + 2] = '~'

            # Draw connecting line (simplified)
            if head_row < tail_row:
                for r in range(head_row * 3 + 3, tail_row * 3):
                    if display[r][head_col * 5 + 3] == ' ':
                        display[r][head_col * 5 + 3] = '╲' if r % 2 == 0 else '╱'

        # Draw ladders with visual connections
        for bottom, top in self.ladders.items():
            bottom_row, bottom_col = self.get_board_position(bottom)
            top_row, top_col = self.get_board_position(top)

            # Mark ladder bottom
            display_row = bottom_row * 3 + 2
            display_col = bottom_col * 5 + 1
            display[display_row][display_col] = '╬'
            display[display_row][display_col + 1] = '═'
            display[display_row][display_col + 2] = '═'
            display[display_row][display_col + 3] = '╬'

            # Mark ladder top
            display_row = top_row * 3 + 2
            display_col = top_col * 5 + 1
            display[display_row][display_col] = '╔'
            display[display_row][display_col + 1] = '═'
            display[display_row][display_col + 2] = '═'
            display[display_row][display_col + 3] = '╗'

            # Draw ladder rails (simplified vertical lines)
            if top_row < bottom_row:
                for r in range(top_row * 3 + 3, bottom_row * 3):
                    if display[r][bottom_col * 5 + 1] == ' ':
                        display[r][bottom_col * 5 + 1] = '║'
                    if display[r][bottom_col * 5 + 3] == ' ':
                        display[r][bottom_col * 5 + 3] = '║'

        # Add player positions
        for player_id, position in self.players.items():
            if position > 0 and position <= 100:
                row, col = self.get_board_position(position)
                display_row = row * 3 + 1
                display_col = col * 5 + 4
                display[display_row][display_col] = self.player_symbols[player_id]

        return display

    def display_board(self):
        self.clear_screen()
        print("\n" + "="*60)
        print("           SNAKES AND LADDERS GAME")
        print("="*60)
        print("\nPLAYERS:")
        for pid in range(self.num_players):
            pos = self.players[pid]
            print(f"  Player {pid + 1} ({self.player_symbols[pid]}): Square {pos}")

        print("\n" + "="*60)
        print("BOARD:")
        print()

        display = self.create_enhanced_board()
        for row in display:
            print(''.join(row))

        print("\nLEGEND:")
        print("  ●─> = Snake Head (slide down)")
        print("  ~~~ = Snake Tail")
        print("  ╬══╬ = Ladder Bottom (climb up)")
        print("  ╔══╗ = Ladder Top")
        print("\nSNAKES:")
        for head, tail in sorted(self.snakes.items()):
            print(f"  {head} → {tail}")
        print("\nLADDERS:")
        for bottom, top in sorted(self.ladders.items()):
            print(f"  {bottom} → {top}")

        print("\n" + "="*60)

    def roll_dice(self):
        return random.randint(1, 6)

    def move_player(self, player_id, steps):
        current_pos = self.players[player_id]
        new_pos = current_pos + steps

        if new_pos > 100:
            print(f"\n! Roll of {steps} is too high. Need exactly {100 - current_pos} to win.")
            print("  Staying at square {}.".format(current_pos))
            return current_pos, False

        self.players[player_id] = new_pos

        if new_pos in self.snakes:
            tail = self.snakes[new_pos]
            print(f"\n! OH NO! Hit a snake at {new_pos}! Sliding down to {tail}...")
            self.players[player_id] = tail
            return tail, False

        if new_pos in self.ladders:
            top = self.ladders[new_pos]
            print(f"\n! GREAT! Found a ladder at {new_pos}! Climbing up to {top}...")
            self.players[player_id] = top
            return top, False

        if new_pos == 100:
            return new_pos, True

        return new_pos, False

    def play_turn(self):
        player_id = self.current_player
        player_num = player_id + 1
        symbol = self.player_symbols[player_id]

        print(f"\nPlayer {player_num} ({symbol})'s turn!")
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
            print(f"\n🎉 CONGRATULATIONS! Player {player_num} ({symbol}) WINS! 🎉")
            print(f"Reached square 100!")
            return True

        if old_pos != new_pos:
            print(f"  Moved from square {old_pos} to square {new_pos}")

        if roll == 6:
            print("\n⚡ Rolled a 6! Roll again!")
            input("Press ENTER to continue...")
            return False

        self.current_player = (self.current_player + 1) % self.num_players

        input("\nPress ENTER to continue...")
        return False

    def setup_game(self):
        self.clear_screen()
        print("\n" + "="*60)
        print("         WELCOME TO SNAKES AND LADDERS!")
        print("="*60)
        print("\nGAME RULES:")
        print("• Roll dice to move forward")
        print("• Land on ladder bottom (╬══╬) to climb up")
        print("• Land on snake head (●─>) to slide down")
        print("• First to reach square 100 wins!")
        print("• Roll a 6 to get an extra turn")
        print("• Must roll exact number to reach 100")

        print("\nVISUAL INDICATORS:")
        print("• ●─> = Snake Head (avoid these!)")
        print("• ~~~ = Snake Tail (where you land)")
        print("• ╬══╬ = Ladder Bottom (aim for these!)")
        print("• ╔══╗ = Ladder Top (where you climb to)")
        print("• @ # $ % = Player symbols")

        print("\nCONTROLS:")
        print("• Press ENTER to roll dice")
        print("• Type 'q' and ENTER to quit")

        while True:
            try:
                num = input("\nHow many players? (1-4): ").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                else:
                    print("Please enter a number between 1 and 4.")
            except:
                print("Invalid input. Please enter a number between 1 and 4.")

        for i in range(self.num_players):
            self.players[i] = 0

        print(f"\n{self.num_players} players ready!")
        print("\nPlayer symbols:")
        for i in range(self.num_players):
            print(f"  Player {i + 1}: {self.player_symbols[i]}")

        input("\nPress ENTER to start the game...")

    def run(self):
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_board()
            game_over = self.play_turn()

        print("\nGame Over!")
        input("Press ENTER to exit...")

if __name__ == "__main__":
    game = SnakesAndLaddersGame()
    try:
        game.run()
    except KeyboardInterrupt:
        print("\n\nGame interrupted. Goodbye!")
        sys.exit(0)