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

    def create_board_display(self):
        board = []
        for i in range(10):
            board.append([])
            for j in range(10):
                board[i].append('   ')

        for square in range(1, 101):
            row, col = self.get_board_position(square)
            board[row][col] = f'{square:3d}'

        for player_id, position in self.players.items():
            if position > 0 and position <= 100:
                row, col = self.get_board_position(position)
                symbol = self.player_symbols[player_id]
                current = board[row][col].strip()
                if current.isdigit():
                    board[row][col] = f'{symbol}{current[1:]}'
                else:
                    board[row][col] = f'{symbol}{board[row][col][1:]}'

        return board

    def display_board(self):
        self.clear_screen()
        print("\n" + "="*50)
        print("         SNAKES AND LADDERS GAME")
        print("="*50)
        print("\nPLAYERS:")
        for pid in range(self.num_players):
            pos = self.players[pid]
            print(f"  Player {pid + 1} ({self.player_symbols[pid]}): Square {pos}")

        print("\n" + "-"*43)

        board = self.create_board_display()

        for row in board:
            print("|", end="")
            for cell in row:
                if cell.strip().isdigit():
                    num = int(cell.strip())
                    if num in self.snakes:
                        print(f"S{cell[1:]}", end="|")
                    elif num in self.ladders:
                        print(f"L{cell[1:]}", end="|")
                    else:
                        print(cell, end="|")
                else:
                    print(cell, end="|")
            print()
            print("-"*43)

        print("\nSNAKES (S):")
        for head, tail in sorted(self.snakes.items()):
            print(f"  {head} → {tail}")

        print("\nLADDERS (L):")
        for bottom, top in sorted(self.ladders.items()):
            print(f"  {bottom} → {top}")

        print("\n" + "="*50)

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
        print("\n" + "="*50)
        print("      WELCOME TO SNAKES AND LADDERS!")
        print("="*50)
        print("\nGAME RULES:")
        print("• Roll dice to move forward")
        print("• Land on ladder bottom (L) to climb up")
        print("• Land on snake head (S) to slide down")
        print("• First to reach square 100 wins!")
        print("• Roll a 6 to get an extra turn")
        print("• Must roll exact number to reach 100")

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