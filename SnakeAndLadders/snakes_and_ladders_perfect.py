#!/usr/bin/env python3

import random
import os
import sys
import time

class SnakesAndLaddersGame:
    def __init__(self):
        self.board_size = 100
        self.players = {}
        self.player_symbols = ['◆', '▲', '●', '■']
        self.player_names = []
        self.current_player = 0
        self.num_players = 0
        self.last_roll = 0

        # Fixed cell width for uniform grid
        self.CELL_WIDTH = 8  # Total width including padding

        # Define snakes with unique IDs and colors
        self.snakes = {
            98: {'tail': 78, 'id': 'A', 'color': '\033[91m'},    # Bright Red
            95: {'tail': 75, 'id': 'B', 'color': '\033[95m'},    # Bright Magenta
            87: {'tail': 24, 'id': 'C', 'color': '\033[93m'},    # Bright Yellow
            62: {'tail': 19, 'id': 'D', 'color': '\033[96m'},    # Bright Cyan
            54: {'tail': 17, 'id': 'E', 'color': '\033[92m'},    # Bright Green
            36: {'tail': 6,  'id': 'F', 'color': '\033[94m'},    # Bright Blue
        }

        # Define ladders with unique IDs and colors
        self.ladders = {
            1:  {'top': 38, 'id': '1', 'color': '\033[92m'},     # Bright Green
            4:  {'top': 14, 'id': '2', 'color': '\033[96m'},     # Bright Cyan
            9:  {'top': 31, 'id': '3', 'color': '\033[94m'},     # Bright Blue
            21: {'top': 42, 'id': '4', 'color': '\033[93m'},     # Bright Yellow
            28: {'top': 84, 'id': '5', 'color': '\033[95m'},     # Bright Magenta
            51: {'top': 67, 'id': '6', 'color': '\033[91m'},     # Bright Red
            80: {'top': 100,'id': '7', 'color': '\033[97m'},     # White
        }

        # Create reverse mappings
        self.snake_tails = {}
        for head, data in self.snakes.items():
            self.snake_tails[data['tail']] = {'head': head, 'id': data['id'], 'color': data['color']}

        self.ladder_tops = {}
        for bottom, data in self.ladders.items():
            self.ladder_tops[data['top']] = {'bottom': bottom, 'id': data['id'], 'color': data['color']}

        # ANSI codes
        self.RESET = '\033[0m'
        self.BOLD = '\033[1m'
        self.DIM = '\033[2m'
        self.UNDERLINE = '\033[4m'
        self.BLINK = '\033[5m'
        self.REVERSE = '\033[7m'
        self.WHITE = '\033[97m'
        self.BLACK = '\033[30m'
        self.GRAY = '\033[90m'
        self.BG_BLACK = '\033[40m'
        self.BG_WHITE = '\033[47m'
        self.BG_GRAY = '\033[100m'
        self.BG_RED = '\033[41m'
        self.BG_GREEN = '\033[42m'
        self.BG_DEFAULT = '\033[49m'

    def strip_ansi(self, text):
        """Remove ANSI escape codes from text for length calculation"""
        import re
        ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
        return ansi_escape.sub('', text)

    def pad_with_ansi(self, text, width):
        """Pad text to width accounting for ANSI codes"""
        visible_length = len(self.strip_ansi(text))
        padding_needed = width - visible_length
        if padding_needed > 0:
            return text + ' ' * padding_needed
        return text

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

    def get_square_number(self, row, col):
        """Get square number from row, col coordinates"""
        square = (9 - row) * 10 + 1
        if (9 - row) % 2 == 0:
            square += col
        else:
            square += (9 - col)
        return square

    def format_cell_content(self, square_num):
        """Format the content of a cell with exactly CELL_WIDTH visible characters"""
        # Check for players
        players_here = []
        for pid, pos in self.players.items():
            if pos == square_num:
                players_here.append(pid)

        # Determine cell type and create content
        is_special = False
        cell_color = self.WHITE
        cell_id = ""

        if square_num in self.snakes:
            # Snake head
            snake_data = self.snakes[square_num]
            cell_color = snake_data['color']
            cell_id = f"S{snake_data['id']}"
            is_special = True
        elif square_num in self.snake_tails:
            # Snake tail
            tail_data = self.snake_tails[square_num]
            cell_color = tail_data['color']
            cell_id = f"↓{tail_data['id']}"
            is_special = True
        elif square_num in self.ladders:
            # Ladder bottom
            ladder_data = self.ladders[square_num]
            cell_color = ladder_data['color']
            cell_id = f"L{ladder_data['id']}"
            is_special = True
        elif square_num in self.ladder_tops:
            # Ladder top
            top_data = self.ladder_tops[square_num]
            cell_color = top_data['color']
            cell_id = f"↑{top_data['id']}"
            is_special = True

        # Build the content string
        if is_special:
            # Special square: show ID and number
            if players_here:
                # Format: [ID:## P]
                player_sym = self.player_symbols[players_here[0]]
                content = f"{cell_id}:{square_num:02d}{player_sym}"
            else:
                # Format: [ID:##  ]
                content = f"{cell_id}:{square_num:02d}  "
        else:
            # Normal square
            if players_here:
                # Format: [  ## P ]
                player_sym = self.player_symbols[players_here[0]]
                content = f"  {square_num:02d} {player_sym} "
            else:
                # Format: [  ##   ]
                content = f"  {square_num:02d}   "

        # Ensure exactly CELL_WIDTH characters
        content = content[:self.CELL_WIDTH].ljust(self.CELL_WIDTH)

        # Apply colors
        if is_special:
            # Special squares get colored text on black background
            formatted = f"{self.BG_BLACK}{cell_color}{self.BOLD}{content}{self.RESET}"
        else:
            # Normal squares get white text on dark gray background
            formatted = f"{self.BG_GRAY}{self.WHITE}{content}{self.RESET}"

        return formatted

    def create_board_display(self):
        """Create the game board with perfect grid alignment"""
        lines = []

        # Calculate total width
        board_width = (self.CELL_WIDTH + 1) * 10 + 1  # cells + separators + borders

        # Title with consistent grid style (emojis take 2 chars width each)
        title = "SNAKES AND LADDERS"  # Removed emojis for alignment
        title_with_decoration = f"[[ {title} ]]"
        title_width = board_width - 2  # Subtract 2 for the left and right borders
        padding_left = (title_width - len(title_with_decoration)) // 2
        padding_right = title_width - len(title_with_decoration) - padding_left
        lines.append(f"\n┌{'─'*(board_width-2)}┐")
        lines.append(f"│{self.BOLD}{' '*padding_left}{title_with_decoration}{' '*padding_right}{self.RESET}│")
        lines.append(f"└{'─'*(board_width-2)}┘\n")

        # Top border
        top_border = "┌"
        for i in range(10):
            top_border += "─" * self.CELL_WIDTH
            if i < 9:
                top_border += "┬"
            else:
                top_border += "┐"
        lines.append(top_border)

        # Board rows
        for row in range(10):
            # Content row
            row_line = "│"
            for col in range(10):
                square_num = self.get_square_number(row, col)
                cell_content = self.format_cell_content(square_num)
                row_line += cell_content + "│"
            lines.append(row_line)

            # Separator or bottom border
            if row < 9:
                # Middle separator
                sep_line = "├"
                for i in range(10):
                    sep_line += "─" * self.CELL_WIDTH
                    if i < 9:
                        sep_line += "┼"
                    else:
                        sep_line += "┤"
                lines.append(sep_line)

        # Bottom border
        bottom_border = "└"
        for i in range(10):
            bottom_border += "─" * self.CELL_WIDTH
            if i < 9:
                bottom_border += "┴"
            else:
                bottom_border += "┘"
        lines.append(bottom_border)

        return lines

    def display_legend(self):
        """Display the legend showing connections"""
        lines = []

        # Legend box with proper grid formatting
        lines.append(f"\n┌{'─'*45}┬{'─'*45}┐")
        lines.append(f"│{self.BOLD} {'SNAKES (Slide Down)':^43} {self.RESET}│{self.BOLD} {'LADDERS (Climb Up)':^43} {self.RESET}│")
        lines.append(f"├{'─'*45}┼{'─'*45}┤")

        # Prepare snake and ladder info
        snake_info = []
        for head, data in sorted(self.snakes.items(), reverse=True):
            color = data['color']
            text = f"  {color}{self.BOLD}S{data['id']}{self.RESET}: {head:3d} → {data['tail']:3d} {self.DIM}(down {head-data['tail']:2d}){self.RESET}"
            snake_info.append(text)

        ladder_info = []
        for bottom, data in sorted(self.ladders.items()):
            color = data['color']
            text = f"  {color}{self.BOLD}L{data['id']}{self.RESET}: {bottom:3d} → {data['top']:3d} {self.DIM}(up {data['top']-bottom:2d}){self.RESET}"
            ladder_info.append(text)

        # Display in columns with proper alignment
        max_rows = max(len(snake_info), len(ladder_info))
        for i in range(max_rows):
            left = snake_info[i] if i < len(snake_info) else ""
            right = ladder_info[i] if i < len(ladder_info) else ""
            # Pad to exactly 45 visible characters
            left_padded = self.pad_with_ansi(left, 45)
            right_padded = self.pad_with_ansi(right, 45)
            lines.append(f"│{left_padded}│{right_padded}│")

        lines.append(f"└{'─'*45}┴{'─'*45}┘")

        # Symbol key
        lines.append(f"\n{self.UNDERLINE}Symbol Key:{self.RESET}")
        lines.append(f"  {self.BG_BLACK}{self.BOLD}{self.WHITE} SX:## {self.RESET} = Snake X head at square ##")
        lines.append(f"  {self.BG_BLACK}{self.BOLD}{self.WHITE} ↓X:## {self.RESET} = Snake X tail at square ##")
        lines.append(f"  {self.BG_BLACK}{self.BOLD}{self.WHITE} LX:## {self.RESET} = Ladder X bottom at square ##")
        lines.append(f"  {self.BG_BLACK}{self.BOLD}{self.WHITE} ↑X:## {self.RESET} = Ladder X top at square ##")
        lines.append(f"  {self.BG_GRAY}{self.WHITE}  ##   {self.RESET} = Normal square")

        return lines

    def display_players(self):
        """Display player status"""
        lines = []
        lines.append(f"\n┌{'─'*50}┐")
        lines.append(f"│{self.BOLD} {'PLAYER STATUS':^48} {self.RESET}│")
        lines.append(f"├{'─'*50}┤")

        for i in range(self.num_players):
            pos = self.players[i]
            name = self.player_names[i] if self.player_names else f"Player {i+1}"

            # Check position status
            status = ""
            if pos in self.snakes:
                snake = self.snakes[pos]
                status = f" {snake['color']}[SNAKE {snake['id']}!]{self.RESET}"
            elif pos in self.ladders:
                ladder = self.ladders[pos]
                status = f" {ladder['color']}[LADDER {ladder['id']}!]{self.RESET}"
            elif pos == 100:
                status = f" {self.BLINK}{self.BOLD}★ WINNER! ★{self.RESET}"

            arrow = "→" if i == self.current_player else " "
            line = f" {arrow} {self.player_symbols[i]} {name:12s}: Square {pos:3d}{status}"
            # Pad to exactly 50 visible characters
            line_padded = self.pad_with_ansi(line, 50)
            lines.append(f"│{line_padded}│")

        # Add empty rows if less than 4 players for consistent height
        for i in range(self.num_players, 4):
            lines.append(f"│{' '*50}│")

        lines.append(f"└{'─'*50}┘")
        return lines

    def display_dice(self, value):
        """Display dice"""
        dice = {
            1: ["┌───────┐", "│       │", "│   ●   │", "│       │", "└───────┘"],
            2: ["┌───────┐", "│ ●     │", "│       │", "│     ● │", "└───────┘"],
            3: ["┌───────┐", "│ ●     │", "│   ●   │", "│     ● │", "└───────┘"],
            4: ["┌───────┐", "│ ●   ● │", "│       │", "│ ●   ● │", "└───────┘"],
            5: ["┌───────┐", "│ ●   ● │", "│   ●   │", "│ ●   ● │", "└───────┘"],
            6: ["┌───────┐", "│ ●   ● │", "│ ●   ● │", "│ ●   ● │", "└───────┘"]
        }

        print(f"\n{self.BOLD}Dice Roll:{self.RESET}")
        for line in dice[value]:
            print(f"  {line}")

    def animate_roll(self):
        """Animate dice rolling"""
        print(f"\nRolling...", end="")
        for _ in range(8):
            roll = random.randint(1, 6)
            print(f"\rRolling... [{roll}]", end="", flush=True)
            time.sleep(0.1)

        final = self.roll_dice()
        self.last_roll = final
        print(f"\r{self.BOLD}Rolled: [{final}]{self.RESET}      ")
        return final

    def roll_dice(self):
        return random.randint(1, 6)

    def move_player(self, player_id, steps):
        current = self.players[player_id]
        new_pos = current + steps

        if new_pos > 100:
            print(f"\nNeed exactly {100-current} to win. Staying at {current}.")
            time.sleep(1.5)
            # Don't move but indicate turn should continue to next player
            return current, False

        print(f"\nMoving: ", end="")
        for i in range(1, steps + 1):
            self.players[player_id] = current + i
            print(f"{current + i} ", end="", flush=True)
            time.sleep(0.2)

        self.players[player_id] = new_pos

        if new_pos in self.snakes:
            snake = self.snakes[new_pos]
            print(f"\n{snake['color']}{self.BOLD}🐍 SNAKE {snake['id']}! Down from {new_pos} to {snake['tail']}!{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = snake['tail']
            return snake['tail'], False

        if new_pos in self.ladders:
            ladder = self.ladders[new_pos]
            print(f"\n{ladder['color']}{self.BOLD}🪜 LADDER {ladder['id']}! Up from {new_pos} to {ladder['top']}!{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = ladder['top']
            if ladder['top'] == 100:
                return ladder['top'], True
            return ladder['top'], False

        if new_pos == 100:
            return new_pos, True

        return new_pos, False

    def display_game_state(self):
        """Display complete game state"""
        self.clear_screen()

        # Display board
        board_lines = self.create_board_display()
        for line in board_lines:
            print(line)

        # Display legend
        legend_lines = self.display_legend()
        for line in legend_lines:
            print(line)

        # Display players
        player_lines = self.display_players()
        for line in player_lines:
            print(line)

        # Display dice if available
        if self.last_roll > 0:
            self.display_dice(self.last_roll)

    def play_turn(self):
        """Handle a player's turn"""
        player_id = self.current_player
        name = self.player_names[player_id] if self.player_names else f"Player {player_id + 1}"

        print(f"\n{self.BOLD}{'='*50}{self.RESET}")
        print(f"{self.BOLD}{self.player_symbols[player_id]} {name}'s Turn!{self.RESET}")
        print(f"Current position: Square {self.players[player_id]}")

        while True:
            cmd = input(f"\nPress ENTER to roll (or 'q' to quit): ").strip().lower()
            if cmd == 'q':
                print(f"\nThanks for playing!")
                return True
            if cmd == '':
                break

        roll = self.animate_roll()
        old_pos = self.players[player_id]
        new_pos, won = self.move_player(player_id, roll)

        if won:
            self.display_game_state()
            print(f"\n{'🎉'*25}")
            print(f"{self.BLINK}{self.BOLD}🏆 {name} WINS! 🏆{self.RESET}")
            print(f"{'🎉'*25}")
            return True

        # Always check for rolling 6 first - gives extra turn regardless of movement
        if roll == 6:
            print(f"\n{self.BOLD}⚡ Rolled 6! Extra turn!{self.RESET}")
            time.sleep(1.5)
            return False

        # If player couldn't move (overshooted 100), pass turn to next player
        if new_pos == old_pos:
            # Player couldn't move due to overshoot, pass turn to next player
            self.current_player = (self.current_player + 1) % self.num_players
            time.sleep(1.5)
            return False

        # Normal case - move to next player
        self.current_player = (self.current_player + 1) % self.num_players
        time.sleep(1.5)
        return False

    def setup_game(self):
        """Initialize the game"""
        self.clear_screen()

        print(f"\n{self.BOLD}{'='*60}{self.RESET}")
        print(f"{self.BOLD}           🎲 SNAKES & LADDERS 🎲{self.RESET}")
        print(f"{self.BOLD}{'='*60}{self.RESET}\n")

        print(f"{self.BOLD}HOW TO PLAY:{self.RESET}")
        print(f"  • All squares have {self.BG_GRAY}gray background{self.RESET} for visibility")
        print(f"  • Special squares have {self.BG_BLACK}black background{self.RESET} with colored text")
        print(f"  • Each snake/ladder has unique color and ID for easy tracking")
        print(f"  • Roll 6 = extra turn")
        print(f"  • Reach square 100 exactly to win!")

        while True:
            try:
                num = input(f"\nNumber of players (1-4): ").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                print(f"Please enter 1-4.")
            except:
                print(f"Invalid input.")

        self.player_names = []
        for i in range(self.num_players):
            name = input(f"Name for {self.player_symbols[i]} (or ENTER for Player {i+1}): ").strip()
            if not name:
                name = f"Player {i+1}"
            self.player_names.append(name[:12])
            self.players[i] = 0

        print(f"\n{self.BOLD}✅ Ready to play!{self.RESET}")
        for i in range(self.num_players):
            print(f"  {self.player_symbols[i]} {self.player_names[i]}")

        input(f"\nPress ENTER to start...")

    def run(self):
        """Main game loop"""
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_game_state()
            game_over = self.play_turn()

        print(f"\n{self.BOLD}Game Over!{self.RESET}")
        input(f"Press ENTER to exit...")

if __name__ == "__main__":
    if sys.platform == "win32":
        os.system("color")

    game = SnakesAndLaddersGame()
    try:
        game.run()
    except KeyboardInterrupt:
        print(f"\n\nGame interrupted.")
        sys.exit(0)