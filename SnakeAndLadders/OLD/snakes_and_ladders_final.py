#!/usr/bin/env python3

import random
import os
import sys
import time

class SnakesAndLaddersGame:
    def __init__(self):
        self.board_size = 100
        self.players = {}
        self.player_symbols = ['♦', '♠', '♥', '♣']
        self.player_names = []
        self.current_player = 0
        self.num_players = 0
        self.last_roll = 0

        # Define snakes with unique IDs and colors
        self.snakes = {
            98: {'tail': 78, 'id': 'A', 'color': '\033[91m'},    # Red
            95: {'tail': 75, 'id': 'B', 'color': '\033[35m'},    # Purple
            87: {'tail': 24, 'id': 'C', 'color': '\033[31m'},    # Dark Red
            62: {'tail': 19, 'id': 'D', 'color': '\033[95m'},    # Magenta
            54: {'tail': 17, 'id': 'E', 'color': '\033[33m'},    # Orange
            36: {'tail': 6,  'id': 'F', 'color': '\033[90m'},    # Gray
        }

        # Define ladders with unique IDs and colors
        self.ladders = {
            1:  {'top': 38, 'id': '1', 'color': '\033[92m'},     # Green
            4:  {'top': 14, 'id': '2', 'color': '\033[96m'},     # Cyan
            9:  {'top': 31, 'id': '3', 'color': '\033[94m'},     # Blue
            21: {'top': 42, 'id': '4', 'color': '\033[32m'},     # Dark Green
            28: {'top': 84, 'id': '5', 'color': '\033[36m'},     # Dark Cyan
            51: {'top': 67, 'id': '6', 'color': '\033[34m'},     # Dark Blue
            80: {'top': 100,'id': '7', 'color': '\033[93m'},     # Yellow
        }

        # Create reverse mappings for quick lookup
        self.snake_tails = {}
        for head, data in self.snakes.items():
            self.snake_tails[data['tail']] = {'head': head, 'id': data['id'], 'color': data['color']}

        self.ladder_tops = {}
        for bottom, data in self.ladders.items():
            self.ladder_tops[data['top']] = {'bottom': bottom, 'id': data['id'], 'color': data['color']}

        # ANSI codes
        self.RESET = '\033[0m'
        self.BOLD = '\033[1m'
        self.UNDERLINE = '\033[4m'
        self.BLINK = '\033[5m'
        self.REVERSE = '\033[7m'
        self.WHITE = '\033[97m'
        self.BLACK = '\033[30m'
        self.BG_WHITE = '\033[47m'
        self.BG_BLACK = '\033[40m'
        self.DIM = '\033[2m'

        # Player colors
        self.PLAYER_COLORS = [
            '\033[96m',  # Cyan
            '\033[93m',  # Yellow
            '\033[95m',  # Magenta
            '\033[97m',  # White
        ]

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

    def get_square_number(self, row, col):
        square = (9 - row) * 10 + 1
        if (9 - row) % 2 == 0:
            square += col
        else:
            square += (9 - col)
        return square

    def format_cell(self, square_num):
        """Format a cell with uniform width - always returns same visible width"""
        # Check for players
        players_here = []
        for pid, pos in self.players.items():
            if pos == square_num:
                players_here.append(pid)

        # Build cell content
        cell_bg = ""
        cell_fg = self.WHITE

        # Check what type of square this is and create base content
        if square_num in self.snakes:
            # Snake head
            snake_data = self.snakes[square_num]
            cell_bg = self.BG_BLACK
            cell_fg = snake_data['color']
            id_part = f"S{snake_data['id']}"
            num_part = f"{square_num:02d}"
        elif square_num in self.snake_tails:
            # Snake tail
            tail_data = self.snake_tails[square_num]
            cell_bg = ""
            cell_fg = tail_data['color']
            id_part = f"s{tail_data['id']}"
            num_part = f"{square_num:02d}"
        elif square_num in self.ladders:
            # Ladder bottom
            ladder_data = self.ladders[square_num]
            cell_bg = self.BG_WHITE
            cell_fg = ladder_data['color']
            id_part = f"L{ladder_data['id']}"
            num_part = f"{square_num:02d}"
        elif square_num in self.ladder_tops:
            # Ladder top
            top_data = self.ladder_tops[square_num]
            cell_bg = ""
            cell_fg = top_data['color']
            id_part = f"T{top_data['id']}"
            num_part = f"{square_num:02d}"
        else:
            # Normal square
            cell_bg = ""
            cell_fg = self.DIM
            id_part = "  "
            num_part = f"{square_num:02d}"

        # Create the base content (ID + number)
        if players_here:
            # If player is present, show: ID-## P
            player_symbol = self.player_symbols[players_here[0]]
            player_color = self.PLAYER_COLORS[players_here[0]]
            if id_part.strip():  # Special square
                content = f" {id_part}-{num_part}{player_color}{player_symbol}{self.RESET} "
            else:  # Normal square
                content = f"  {num_part} {player_color}{player_symbol}{self.RESET}  "
        else:
            # No player: show ID-## or just ##
            if id_part.strip():  # Special square
                content = f" {id_part}-{num_part} "
            else:  # Normal square
                content = f"   {num_part}   "

        # Apply colors and ensure exactly 7 visible chars
        formatted = f"{cell_bg}{cell_fg}{self.BOLD}{content}{self.RESET}"

        return formatted

    def create_board_display(self):
        """Create the game board with uniform square sizes"""
        lines = []

        # Title
        lines.append(f"\n{self.BOLD}{self.PLAYER_COLORS[0]}╔{'═'*92}╗{self.RESET}")
        lines.append(f"{self.BOLD}{self.PLAYER_COLORS[0]}║{self.RESET}                {self.BOLD}{self.WHITE}🎲  ULTIMATE SNAKES AND LADDERS - COLOR CODED  🎲{self.RESET}                {self.BOLD}{self.PLAYER_COLORS[0]}║{self.RESET}")
        lines.append(f"{self.BOLD}{self.PLAYER_COLORS[0]}╚{'═'*92}╝{self.RESET}\n")

        # Board header - each cell is 7 chars wide
        lines.append(f"  {self.DIM}╔{'═════════╤'*9}═════════╗{self.RESET}")

        # Create board rows
        for row in range(10):
            # Cell row
            row_line = f"  {self.DIM}║{self.RESET} "
            for col in range(10):
                square_num = self.get_square_number(row, col)
                cell = self.format_cell(square_num)
                # Ensure uniform spacing
                row_line += f"{cell} {self.DIM}│{self.RESET} "
            row_line = row_line[:-2] + f"{self.DIM}║{self.RESET}"
            lines.append(row_line)

            # Separator row with uniform width
            if row < 9:
                lines.append(f"  {self.DIM}╟{'─────────┼'*9}─────────╢{self.RESET}")

        # Board footer
        lines.append(f"  {self.DIM}╚{'═════════╧'*9}═════════╝{self.RESET}\n")

        return lines

    def display_legend(self):
        """Display the legend showing all connections"""
        lines = []

        # Create two columns for snakes and ladders
        lines.append(f"{self.BOLD}╔{'═'*40}╦{'═'*40}╗{self.RESET}")
        lines.append(f"{self.BOLD}║{self.RESET} {'SNAKES (Slide Down)':^38} {self.BOLD}║{self.RESET} {'LADDERS (Climb Up)':^38} {self.BOLD}║{self.RESET}")
        lines.append(f"{self.BOLD}╠{'═'*40}╬{'═'*40}╣{self.RESET}")

        # Prepare snake and ladder info
        snake_info = []
        for head, data in sorted(self.snakes.items(), reverse=True):
            color = data['color']
            info = f" {color}{self.BOLD}[S{data['id']}]{self.RESET} Square {head:2d} {color}━━━▶{self.RESET} {color}[s{data['id']}]{self.RESET} Square {data['tail']:2d} {self.DIM}(-{head-data['tail']}){self.RESET}"
            snake_info.append(info)

        ladder_info = []
        for bottom, data in sorted(self.ladders.items()):
            color = data['color']
            info = f" {color}{self.BOLD}[L{data['id']}]{self.RESET} Square {bottom:2d} {color}━━━▶{self.RESET} {color}[T{data['id']}]{self.RESET} Square {data['top']:2d} {self.DIM}(+{data['top']-bottom}){self.RESET}"
            ladder_info.append(info)

        # Display in columns
        max_rows = max(len(snake_info), len(ladder_info))
        for i in range(max_rows):
            left = snake_info[i] if i < len(snake_info) else ""
            right = ladder_info[i] if i < len(ladder_info) else ""
            # Pad to fixed width (accounting for ANSI codes)
            lines.append(f"{self.BOLD}║{self.RESET}{left:<60}{self.BOLD}║{self.RESET}{right:<60}{self.BOLD}║{self.RESET}")

        lines.append(f"{self.BOLD}╚{'═'*40}╩{'═'*40}╝{self.RESET}")

        # Key explanation
        lines.append(f"\n{self.BOLD}{self.UNDERLINE}KEY:{self.RESET}")
        lines.append(f"  {self.BG_BLACK}{self.WHITE}{self.BOLD} SX {self.RESET} = Snake Head (ID: X)    {self.DIM}sX{self.RESET} = Snake Tail (ID: X)")
        lines.append(f"  {self.BG_WHITE}{self.BLACK}{self.BOLD} LX {self.RESET} = Ladder Bottom (ID: X) {self.DIM}TX{self.RESET} = Ladder Top (ID: X)")
        lines.append(f"  {self.BOLD}Matching IDs{self.RESET} = Same snake/ladder connection")
        lines.append(f"  {self.BOLD}Matching Colors{self.RESET} = Visual connection indicator")

        return lines

    def display_players(self):
        """Display player status"""
        lines = []
        lines.append(f"\n{self.BOLD}╔{'═'*50}╗{self.RESET}")
        lines.append(f"{self.BOLD}║{self.RESET} {'PLAYER STATUS':^48} {self.BOLD}║{self.RESET}")
        lines.append(f"{self.BOLD}╠{'═'*50}╣{self.RESET}")

        for i in range(self.num_players):
            pos = self.players[i]
            name = self.player_names[i] if self.player_names else f"Player {i+1}"

            # Check position status
            status = ""
            if pos in self.snakes:
                snake_data = self.snakes[pos]
                status = f" {snake_data['color']}[ON SNAKE {snake_data['id']}!]{self.RESET}"
            elif pos in self.ladders:
                ladder_data = self.ladders[pos]
                status = f" {ladder_data['color']}[ON LADDER {ladder_data['id']}!]{self.RESET}"
            elif pos == 100:
                status = f" {self.BLINK}{self.PLAYER_COLORS[1]}★ WINNER! ★{self.RESET}"

            arrow = "▶" if i == self.current_player else " "
            line = f"{self.BOLD}║{self.RESET} {arrow} {self.PLAYER_COLORS[i]}{self.BOLD}{self.player_symbols[i]}{self.RESET} {name:12s}: Square {pos:3d}{status}"
            lines.append(f"{line:<65}{self.BOLD}║{self.RESET}")

        lines.append(f"{self.BOLD}╚{'═'*50}╝{self.RESET}")
        return lines

    def display_dice(self, value):
        """Display animated dice"""
        dice = {
            1: ["╔═══════╗", "║       ║", "║   ●   ║", "║       ║", "╚═══════╝"],
            2: ["╔═══════╗", "║ ●     ║", "║       ║", "║     ● ║", "╚═══════╝"],
            3: ["╔═══════╗", "║ ●     ║", "║   ●   ║", "║     ● ║", "╚═══════╝"],
            4: ["╔═══════╗", "║ ●   ● ║", "║       ║", "║ ●   ● ║", "╚═══════╝"],
            5: ["╔═══════╗", "║ ●   ● ║", "║   ●   ║", "║ ●   ● ║", "╚═══════╝"],
            6: ["╔═══════╗", "║ ● ● ● ║", "║       ║", "║ ● ● ● ║", "╚═══════╝"]
        }

        print(f"\n{self.PLAYER_COLORS[1]}{self.BOLD}Dice Roll:{self.RESET}")
        for line in dice[value]:
            print(f"  {self.BOLD}{line}{self.RESET}")

    def animate_roll(self):
        """Animate dice rolling"""
        print(f"\n{self.PLAYER_COLORS[2]}Rolling...{self.RESET}", end="")
        for _ in range(8):
            roll = random.randint(1, 6)
            print(f"\r{self.PLAYER_COLORS[2]}Rolling... {self.BOLD}[{roll}]{self.RESET}", end="", flush=True)
            time.sleep(0.1)

        final = self.roll_dice()
        self.last_roll = final
        print(f"\r{self.PLAYER_COLORS[1]}{self.BOLD}Rolled: [{final}]{self.RESET}      ")
        return final

    def roll_dice(self):
        return random.randint(1, 6)

    def move_player(self, player_id, steps):
        current = self.players[player_id]
        new_pos = current + steps

        # Check for overshoot
        if new_pos > 100:
            print(f"\n{self.PLAYER_COLORS[3]}Need exactly {100-current} to win. Staying at {current}.{self.RESET}")
            time.sleep(1.5)
            return current, False

        # Animate movement
        print(f"\n{self.PLAYER_COLORS[0]}Moving:{self.RESET} ", end="")
        for i in range(1, steps + 1):
            self.players[player_id] = current + i
            print(f"{current + i} ", end="", flush=True)
            time.sleep(0.2)

        self.players[player_id] = new_pos

        # Check for snake
        if new_pos in self.snakes:
            snake = self.snakes[new_pos]
            print(f"\n{snake['color']}{self.BOLD}🐍 SNAKE {snake['id']}! Sliding from {new_pos} down to {snake['tail']}...{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = snake['tail']
            return snake['tail'], False

        # Check for ladder
        if new_pos in self.ladders:
            ladder = self.ladders[new_pos]
            print(f"\n{ladder['color']}{self.BOLD}🪜 LADDER {ladder['id']}! Climbing from {new_pos} up to {ladder['top']}!{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = ladder['top']

            # Check if landed on 100 via ladder
            if ladder['top'] == 100:
                return ladder['top'], True
            return ladder['top'], False

        # Check for win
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

        # Display last dice roll if available
        if self.last_roll > 0:
            self.display_dice(self.last_roll)

    def play_turn(self):
        """Handle a player's turn"""
        player_id = self.current_player
        name = self.player_names[player_id] if self.player_names else f"Player {player_id + 1}"

        print(f"\n{self.BOLD}{'='*50}{self.RESET}")
        print(f"{self.PLAYER_COLORS[player_id]}{self.BOLD}{self.player_symbols[player_id]} {name}'s Turn!{self.RESET}")
        print(f"Current position: Square {self.players[player_id]}")

        # Get input
        while True:
            cmd = input(f"\n{self.PLAYER_COLORS[0]}Press ENTER to roll (or 'q' to quit): {self.RESET}").strip().lower()
            if cmd == 'q':
                print(f"\n{self.PLAYER_COLORS[1]}Thanks for playing!{self.RESET}")
                return True
            if cmd == '':
                break

        # Roll and move
        roll = self.animate_roll()
        old_pos = self.players[player_id]
        new_pos, won = self.move_player(player_id, roll)

        # Check for win
        if won:
            self.display_game_state()
            print(f"\n{self.PLAYER_COLORS[1]}{'🎉'*25}{self.RESET}")
            print(f"{self.BLINK}{self.PLAYER_COLORS[player_id]}{self.BOLD}🏆 {name} WINS! 🏆{self.RESET}")
            print(f"{self.PLAYER_COLORS[1]}{'🎉'*25}{self.RESET}")
            return True

        # Check for bonus turn
        if roll == 6:
            print(f"\n{self.PLAYER_COLORS[2]}{self.BOLD}⚡ Rolled 6! Extra turn!{self.RESET}")
            time.sleep(1.5)
            return False

        # Next player
        self.current_player = (self.current_player + 1) % self.num_players
        time.sleep(1.5)
        return False

    def setup_game(self):
        """Initialize the game"""
        self.clear_screen()

        print(f"\n{self.BOLD}{self.PLAYER_COLORS[0]}{'='*60}{self.RESET}")
        print(f"{self.BOLD}{self.WHITE}     🎲 SNAKES & LADDERS - COLOR CODED EDITION 🎲{self.RESET}")
        print(f"{self.BOLD}{self.PLAYER_COLORS[0]}{'='*60}{self.RESET}\n")

        print(f"{self.BOLD}📖 HOW TO PLAY:{self.RESET}")
        print(f"  • Each snake and ladder has a {self.BOLD}unique color{self.RESET} and {self.BOLD}ID{self.RESET}")
        print(f"  • {self.BOLD}Matching colors/IDs{self.RESET} show connected squares")
        print(f"  • {self.BG_BLACK}{self.WHITE} SX {self.RESET} = Snake X head ➔ {self.DIM}sX{self.RESET} = Snake X tail")
        print(f"  • {self.BG_WHITE}{self.BLACK} LX {self.RESET} = Ladder X bottom ➔ {self.DIM}TX{self.RESET} = Ladder X top")
        print(f"  • Roll 6 = extra turn")
        print(f"  • Reach square 100 exactly to win!")

        # Get players
        while True:
            try:
                num = input(f"\n{self.PLAYER_COLORS[0]}Number of players (1-4): {self.RESET}").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                print(f"{self.PLAYER_COLORS[3]}Please enter 1-4.{self.RESET}")
            except:
                print(f"{self.PLAYER_COLORS[3]}Invalid input.{self.RESET}")

        # Get player names (optional)
        self.player_names = []
        for i in range(self.num_players):
            name = input(f"{self.PLAYER_COLORS[i]}Name for {self.player_symbols[i]} (or ENTER for Player {i+1}): {self.RESET}").strip()
            if not name:
                name = f"Player {i+1}"
            self.player_names.append(name[:12])  # Limit name length
            self.players[i] = 0

        print(f"\n{self.PLAYER_COLORS[1]}{self.BOLD}✅ Ready to play!{self.RESET}")
        for i in range(self.num_players):
            print(f"  {self.PLAYER_COLORS[i]}{self.player_symbols[i]}{self.RESET} {self.player_names[i]}")

        input(f"\n{self.PLAYER_COLORS[0]}Press ENTER to start...{self.RESET}")

    def run(self):
        """Main game loop"""
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_game_state()
            game_over = self.play_turn()

        print(f"\n{self.BOLD}{self.PLAYER_COLORS[1]}Game Over!{self.RESET}")
        input(f"{self.PLAYER_COLORS[0]}Press ENTER to exit...{self.RESET}")

if __name__ == "__main__":
    # Enable colors on Windows
    if sys.platform == "win32":
        os.system("color")

    game = SnakesAndLaddersGame()
    try:
        game.run()
    except KeyboardInterrupt:
        print(f"\n\n{game.PLAYER_COLORS[3]}Game interrupted.{game.RESET}")
        sys.exit(0)