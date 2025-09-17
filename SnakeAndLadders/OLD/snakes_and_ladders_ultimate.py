#!/usr/bin/env python3

import random
import os
import sys
import time

class SnakesAndLaddersGame:
    def __init__(self):
        self.board_size = 100
        self.players = {}
        self.player_symbols = ['⬤', '◆', '▲', '■']
        self.player_colors = ['\033[96m', '\033[93m', '\033[95m', '\033[94m']  # Cyan, Yellow, Magenta, Blue
        self.current_player = 0
        self.num_players = 0
        self.last_roll = 0

        # Snakes: head -> tail
        self.snakes = {
            98: 78,
            95: 75,
            87: 24,
            62: 19,
            54: 17,
            48: 11,
            36: 6,
            32: 10
        }

        # Ladders: bottom -> top
        self.ladders = {
            1: 38,
            4: 14,
            9: 31,
            21: 42,
            28: 84,
            51: 67,
            71: 91,
            80: 100
        }

        # ANSI color codes
        self.RESET = '\033[0m'
        self.BOLD = '\033[1m'
        self.RED = '\033[91m'
        self.GREEN = '\033[92m'
        self.YELLOW = '\033[93m'
        self.BLUE = '\033[94m'
        self.MAGENTA = '\033[95m'
        self.CYAN = '\033[96m'
        self.WHITE = '\033[97m'
        self.BG_RED = '\033[41m'
        self.BG_GREEN = '\033[42m'
        self.BG_YELLOW = '\033[43m'
        self.BG_BLUE = '\033[44m'
        self.BG_MAGENTA = '\033[45m'
        self.BG_CYAN = '\033[46m'
        self.DIM = '\033[2m'

    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')

    def get_board_position(self, square):
        """Convert square number to row, col coordinates"""
        if square < 1 or square > 100:
            return None
        square = square - 1
        row = 9 - (square // 10)
        col = square % 10
        # Zigzag pattern
        if (9 - row) % 2 == 1:
            col = 9 - col
        return (row, col)

    def format_square(self, square_num):
        """Format a square with appropriate colors and symbols"""
        # Check if any players are on this square
        players_here = []
        for pid, pos in self.players.items():
            if pos == square_num:
                players_here.append(pid)

        # Build the square content
        content = f"{square_num:3d}"

        # Color coding based on square type
        if square_num in self.snakes:
            # Snake head - RED background
            bg_color = self.BG_RED
            fg_color = self.WHITE
            symbol = "🐍"  # Snake emoji fallback: S
            content = f"S{square_num:2d}"
        elif square_num in self.snakes.values():
            # Snake tail - Light RED
            bg_color = ''
            fg_color = self.RED
            symbol = "↓"
            tail_num = square_num
            # Find which snake this tail belongs to
            for head, tail in self.snakes.items():
                if tail == square_num:
                    content = f"s{square_num:2d}"
                    break
        elif square_num in self.ladders:
            # Ladder bottom - GREEN background
            bg_color = self.BG_GREEN
            fg_color = self.WHITE
            symbol = "🪜"  # Ladder emoji fallback: L
            content = f"L{square_num:2d}"
        elif square_num in self.ladders.values():
            # Ladder top - Light GREEN
            bg_color = ''
            fg_color = self.GREEN
            symbol = "↑"
            content = f"l{square_num:2d}"
        else:
            # Normal square
            bg_color = ''
            fg_color = self.DIM
            symbol = ""

        # Format the square with colors
        formatted = f"{bg_color}{fg_color}{content}{self.RESET}"

        # Add player symbols if present
        if players_here:
            player_str = ""
            for pid in players_here:
                player_str += f"{self.player_colors[pid]}{self.player_symbols[pid]}{self.RESET}"
            formatted = f"{formatted}{player_str}"

        return formatted

    def create_3d_board(self):
        """Create a 3D-style game board"""
        board_lines = []

        # Title with 3D effect
        board_lines.append(f"\n{self.BOLD}{self.CYAN}╔{'═'*80}╗{self.RESET}")
        board_lines.append(f"{self.BOLD}{self.CYAN}║{self.RESET}                    {self.BOLD}{self.YELLOW}🎲 SNAKES AND LADDERS 3D 🎲{self.RESET}                    {self.BOLD}{self.CYAN}║{self.RESET}")
        board_lines.append(f"{self.BOLD}{self.CYAN}╚{'═'*80}╝{self.RESET}")

        # Board with 3D perspective effect
        board_lines.append(f"\n{self.DIM}     ╱{'─'*69}╲{self.RESET}")

        # Create the game board
        for row_idx in range(10):
            # 3D effect - indentation decreases as we go down
            indent = " " * (4 - row_idx // 3)

            # Top border of row
            if row_idx == 0:
                board_lines.append(f"{indent}{self.DIM}   ╱{'┬──────┬'*10}╲{self.RESET}")
            else:
                board_lines.append(f"{indent}{self.DIM}   ├{'┼──────┼'*10}┤{self.RESET}")

            # Square contents
            row_content = f"{indent}  {self.DIM}│{self.RESET}"
            for col_idx in range(10):
                square_num = self.get_square_number(row_idx, col_idx)
                square_display = self.format_square(square_num)

                # Add spacing for alignment
                row_content += f" {square_display} {self.DIM}│{self.RESET}"

            board_lines.append(row_content)

        # Bottom border with 3D effect
        board_lines.append(f"   {self.DIM}╲{'┴──────┴'*10}╱{self.RESET}")
        board_lines.append(f"{self.DIM}     ╲{'─'*69}╱{self.RESET}\n")

        return board_lines

    def get_square_number(self, row, col):
        """Get square number from row, col coordinates"""
        # Bottom row is 1-10, next is 11-20, etc.
        square = (9 - row) * 10 + 1

        # Handle zigzag pattern
        if (9 - row) % 2 == 0:
            square += col
        else:
            square += (9 - col)

        return square

    def display_game_state(self):
        """Display the complete game state with enhanced visuals"""
        self.clear_screen()

        # Display the 3D board
        board_lines = self.create_3d_board()
        for line in board_lines:
            print(line)

        # Player Status Panel
        print(f"{self.BOLD}{self.BLUE}╔{'═'*35}╦{'═'*43}╗{self.RESET}")
        print(f"{self.BOLD}{self.BLUE}║{self.RESET} {self.BOLD}PLAYER STATUS{self.RESET}                    {self.BOLD}{self.BLUE}║{self.RESET} {self.BOLD}GAME CONNECTIONS{self.RESET}                         {self.BOLD}{self.BLUE}║{self.RESET}")
        print(f"{self.BOLD}{self.BLUE}╠{'═'*35}╬{'═'*43}╣{self.RESET}")

        # Player info and connections side by side
        max_lines = max(self.num_players, max(len(self.snakes), len(self.ladders)) + 1)

        for i in range(max_lines):
            left_content = ""
            right_content = ""

            # Left side - Players
            if i < self.num_players:
                pos = self.players[i]
                status = ""
                if pos in self.snakes:
                    status = f" {self.RED}[ON SNAKE!]{self.RESET}"
                elif pos in self.ladders:
                    status = f" {self.GREEN}[ON LADDER!]{self.RESET}"
                elif pos == 100:
                    status = f" {self.YELLOW}★ WINNER! ★{self.RESET}"

                arrow = "→" if i == self.current_player else " "
                left_content = f" {arrow} Player {i+1} {self.player_colors[i]}{self.player_symbols[i]}{self.RESET}: Square {pos:3d}{status}"

            # Right side - Snakes and Ladders
            if i == 0:
                right_content = f" {self.RED}{self.BOLD}SNAKES (Slide Down):{self.RESET}"
            elif i <= len(self.snakes):
                snake_items = list(self.snakes.items())
                if i-1 < len(snake_items):
                    head, tail = snake_items[i-1]
                    right_content = f"   {self.RED}Square {head:2d} ↘ Square {tail:2d} (-{head-tail}){self.RESET}"
            elif i == len(self.snakes) + 1:
                right_content = f" {self.GREEN}{self.BOLD}LADDERS (Climb Up):{self.RESET}"
            elif i <= len(self.snakes) + len(self.ladders) + 1:
                ladder_idx = i - len(self.snakes) - 2
                ladder_items = list(self.ladders.items())
                if ladder_idx < len(ladder_items):
                    bottom, top = ladder_items[ladder_idx]
                    right_content = f"   {self.GREEN}Square {bottom:2d} ↗ Square {top:2d} (+{top-bottom}){self.RESET}"

            # Format and print the row
            left_content = left_content.ljust(45)[:45]  # Ensure consistent width
            right_content = right_content.ljust(53)[:53]
            print(f"{self.BOLD}{self.BLUE}║{self.RESET}{left_content[:35]}{self.BOLD}{self.BLUE}║{self.RESET}{right_content[:43]}{self.BOLD}{self.BLUE}║{self.RESET}")

        print(f"{self.BOLD}{self.BLUE}╚{'═'*35}╩{'═'*43}╝{self.RESET}")

        # Dice display
        if self.last_roll > 0:
            self.display_dice(self.last_roll)

    def display_dice(self, value):
        """Display a fancy ASCII dice"""
        dice_faces = {
            1: ["┌─────┐", "│     │", "│  ●  │", "│     │", "└─────┘"],
            2: ["┌─────┐", "│ ●   │", "│     │", "│   ● │", "└─────┘"],
            3: ["┌─────┐", "│ ●   │", "│  ●  │", "│   ● │", "└─────┘"],
            4: ["┌─────┐", "│ ● ● │", "│     │", "│ ● ● │", "└─────┘"],
            5: ["┌─────┐", "│ ● ● │", "│  ●  │", "│ ● ● │", "└─────┘"],
            6: ["┌─────┐", "│ ● ● │", "│ ● ● │", "│ ● ● │", "└─────┘"]
        }

        print(f"\n{self.YELLOW}Last Roll:{self.RESET}")
        for line in dice_faces[value]:
            print(f"  {self.BOLD}{line}{self.RESET}")

    def animate_dice_roll(self):
        """Animate dice rolling"""
        print(f"\n{self.YELLOW}Rolling dice...{self.RESET}")
        for _ in range(10):
            temp_roll = random.randint(1, 6)
            print(f"\r  {self.BOLD}[ {temp_roll} ]{self.RESET}", end="", flush=True)
            time.sleep(0.1)

        final_roll = self.roll_dice()
        self.last_roll = final_roll
        print(f"\r  {self.BOLD}{self.GREEN}[ {final_roll} ]{self.RESET}")
        time.sleep(0.5)
        return final_roll

    def roll_dice(self):
        return random.randint(1, 6)

    def move_player(self, player_id, steps):
        current_pos = self.players[player_id]
        new_pos = current_pos + steps

        if new_pos > 100:
            print(f"\n{self.YELLOW}⚠ Need exactly {100 - current_pos} to win. Staying at {current_pos}.{self.RESET}")
            time.sleep(2)
            return current_pos, False

        # Animate movement
        print(f"\n{self.CYAN}Moving: {self.RESET}", end="")
        for i in range(1, steps + 1):
            self.players[player_id] = current_pos + i
            print(f"{current_pos + i} ", end="", flush=True)
            time.sleep(0.3)
        print()

        self.players[player_id] = new_pos

        # Check for snakes
        if new_pos in self.snakes:
            tail = self.snakes[new_pos]
            print(f"\n{self.RED}🐍 OH NO! Snake at {new_pos}! Sliding down to {tail}...{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = tail
            return tail, False

        # Check for ladders
        if new_pos in self.ladders:
            top = self.ladders[new_pos]
            print(f"\n{self.GREEN}🪜 EXCELLENT! Ladder at {new_pos}! Climbing up to {top}...{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = top
            return top, False

        # Check for win
        if new_pos == 100:
            return new_pos, True

        return new_pos, False

    def play_turn(self):
        player_id = self.current_player
        player_num = player_id + 1
        symbol = self.player_symbols[player_id]
        color = self.player_colors[player_id]

        print(f"\n{self.BOLD}════════════════════════════════════════{self.RESET}")
        print(f"{color}{self.BOLD}Player {player_num} {symbol}'s Turn!{self.RESET}")
        print(f"Current position: Square {self.players[player_id]}")

        while True:
            command = input(f"\n{self.CYAN}Press ENTER to roll dice (or 'q' to quit): {self.RESET}").strip().lower()

            if command == 'q':
                print(f"\n{self.YELLOW}Thanks for playing!{self.RESET}")
                return True

            if command == '':
                break

        roll = self.animate_dice_roll()

        old_pos = self.players[player_id]
        new_pos, won = self.move_player(player_id, roll)

        if won:
            self.display_game_state()
            print(f"\n{self.YELLOW}{'🎊'*20}{self.RESET}")
            print(f"{self.BOLD}{self.YELLOW}🏆 CONGRATULATIONS! Player {player_num} {color}{symbol}{self.RESET} {self.BOLD}{self.YELLOW}WINS! 🏆{self.RESET}")
            print(f"{self.YELLOW}{'🎊'*20}{self.RESET}")
            return True

        if roll == 6:
            print(f"\n{self.MAGENTA}⚡ Rolled a 6! Get another turn!{self.RESET}")
            time.sleep(1.5)
            return False

        self.current_player = (self.current_player + 1) % self.num_players
        time.sleep(1.5)
        return False

    def setup_game(self):
        self.clear_screen()

        print(f"\n{self.BOLD}{self.CYAN}{'═'*60}{self.RESET}")
        print(f"{self.BOLD}{self.YELLOW}         🎲 WELCOME TO ULTIMATE SNAKES & LADDERS 🎲{self.RESET}")
        print(f"{self.BOLD}{self.CYAN}{'═'*60}{self.RESET}\n")

        print(f"{self.BOLD}📖 GAME RULES:{self.RESET}")
        print(f"  • Roll dice (1-6) to move forward")
        print(f"  • {self.GREEN}Green squares{self.RESET} = Ladder bottom (climb UP)")
        print(f"  • {self.RED}Red squares{self.RESET} = Snake head (slide DOWN)")
        print(f"  • First to reach square 100 wins!")
        print(f"  • Rolling 6 = extra turn")
        print(f"  • Must roll exact number for square 100")

        print(f"\n{self.BOLD}🎮 VISUAL GUIDE:{self.RESET}")
        print(f"  {self.BG_RED}{self.WHITE} S## {self.RESET} = Snake Head (numbered)")
        print(f"  {self.RED}s##{self.RESET} = Snake Tail (where you end)")
        print(f"  {self.BG_GREEN}{self.WHITE} L## {self.RESET} = Ladder Bottom (numbered)")
        print(f"  {self.GREEN}l##{self.RESET} = Ladder Top (where you climb)")

        while True:
            try:
                num = input(f"\n{self.CYAN}How many players? (1-4): {self.RESET}").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                print(f"{self.RED}Please enter 1-4.{self.RESET}")
            except:
                print(f"{self.RED}Invalid input.{self.RESET}")

        for i in range(self.num_players):
            self.players[i] = 0

        print(f"\n{self.GREEN}✅ {self.num_players} players ready!{self.RESET}")
        print(f"\n{self.BOLD}Player Symbols:{self.RESET}")
        for i in range(self.num_players):
            print(f"  Player {i + 1}: {self.player_colors[i]}{self.player_symbols[i]}{self.RESET}")

        input(f"\n{self.CYAN}Press ENTER to start...{self.RESET}")

    def run(self):
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_game_state()
            game_over = self.play_turn()

        print(f"\n{self.BOLD}{self.YELLOW}🎮 Game Over!{self.RESET}")
        input(f"{self.CYAN}Press ENTER to exit...{self.RESET}")

if __name__ == "__main__":
    # Enable ANSI colors on Windows
    if sys.platform == "win32":
        os.system("color")

    game = SnakesAndLaddersGame()
    try:
        game.run()
    except KeyboardInterrupt:
        print(f"\n\n{game.RED}Game interrupted. Goodbye!{game.RESET}")
        sys.exit(0)