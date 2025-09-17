#!/usr/bin/env python3

import random
import os
import sys
import time
import re

class ASCIIModernSnakesAndLadders:
    def __init__(self):
        self.board_size = 100
        self.players = {}
        self.player_symbols = ['@', '#', '$', '%']
        self.player_names = []
        self.current_player = 0
        self.num_players = 0
        self.last_roll = 0
        self.CELL_WIDTH = 11  # Increased to accommodate multiple players

        # ANSI color codes (ASCII escape sequences)
        self.RESET = '\033[0m'
        self.BOLD = '\033[1m'
        self.DIM = '\033[2m'
        self.ITALIC = '\033[3m'
        self.UNDERLINE = '\033[4m'
        self.BLINK = '\033[5m'
        self.REVERSE = '\033[7m'

        # Colors
        self.BLACK = '\033[30m'
        self.RED = '\033[91m'
        self.GREEN = '\033[92m'
        self.YELLOW = '\033[93m'
        self.BLUE = '\033[94m'
        self.MAGENTA = '\033[95m'
        self.CYAN = '\033[96m'
        self.WHITE = '\033[97m'
        self.GRAY = '\033[90m'

        # Background colors
        self.BG_BLACK = '\033[40m'
        self.BG_RED = '\033[41m'
        self.BG_GREEN = '\033[42m'
        self.BG_YELLOW = '\033[43m'
        self.BG_BLUE = '\033[44m'
        self.BG_MAGENTA = '\033[45m'
        self.BG_CYAN = '\033[46m'
        self.BG_WHITE = '\033[47m'
        self.BG_DEFAULT = '\033[49m'

        # Extended colors for modern look
        self.BG_DARK = '\033[48;5;234m'
        self.BG_DARKER = '\033[48;5;232m'
        self.BG_GRAY = '\033[48;5;236m'
        self.BG_LIGHT = '\033[48;5;238m'

        # Gradient colors
        self.ORANGE = '\033[38;5;208m'
        self.PINK = '\033[38;5;213m'
        self.PURPLE = '\033[38;5;141m'
        self.TEAL = '\033[38;5;51m'
        self.LIME = '\033[38;5;154m'

        # Snakes with ASCII design
        self.snakes = {
            99: {'tail': 54, 'id': 'A', 'color': self.RED, 'symbol': 'S'},
            95: {'tail': 75, 'id': 'B', 'color': self.ORANGE, 'symbol': 'S'},
            87: {'tail': 24, 'id': 'C', 'color': self.PINK, 'symbol': 'S'},
            62: {'tail': 19, 'id': 'D', 'color': self.YELLOW, 'symbol': 'S'},
            48: {'tail': 16, 'id': 'E', 'color': self.PURPLE, 'symbol': 'S'},
            36: {'tail': 6,  'id': 'F', 'color': self.MAGENTA, 'symbol': 'S'},
        }

        # Ladders with ASCII design
        self.ladders = {
            2:  {'top': 38, 'id': '1', 'color': self.GREEN, 'symbol': 'L'},
            7:  {'top': 14, 'id': '2', 'color': self.CYAN, 'symbol': 'L'},
            8:  {'top': 31, 'id': '3', 'color': self.TEAL, 'symbol': 'L'},
            15: {'top': 26, 'id': '4', 'color': self.BLUE, 'symbol': 'L'},
            21: {'top': 42, 'id': '5', 'color': self.LIME, 'symbol': 'L'},
            28: {'top': 84, 'id': '6', 'color': self.GREEN, 'symbol': 'L'},
            51: {'top': 67, 'id': '7', 'color': self.CYAN, 'symbol': 'L'},
            71: {'top': 91, 'id': '8', 'color': self.TEAL, 'symbol': 'L'},
            78: {'top': 98, 'id': '9', 'color': self.BLUE, 'symbol': 'L'},
        }

        # Create reverse mappings
        self.snake_tails = {}
        for head, data in self.snakes.items():
            self.snake_tails[data['tail']] = {'head': head, 'id': data['id'], 'color': data['color']}

        self.ladder_tops = {}
        for bottom, data in self.ladders.items():
            self.ladder_tops[data['top']] = {'bottom': bottom, 'id': data['id'], 'color': data['color']}

    def clear_screen(self):
        os.system('clear' if os.name == 'posix' else 'cls')

    def strip_ansi(self, text):
        """Remove ANSI codes from text"""
        ansi_escape = re.compile(r'\x1b\[[0-9;]*m')
        return ansi_escape.sub('', text)

    def center_text(self, text, width):
        """Center text accounting for ANSI codes"""
        visible_len = len(self.strip_ansi(text))
        padding = (width - visible_len) // 2
        return ' ' * padding + text + ' ' * (width - visible_len - padding)

    def get_position(self, square):
        """Convert square to row, col"""
        if square < 1 or square > 100:
            return None
        square = square - 1
        row = 9 - (square // 10)
        col = square % 10
        if (9 - row) % 2 == 1:
            col = 9 - col
        return (row, col)

    def get_square_number(self, row, col):
        """Get square number from row, col"""
        square = (9 - row) * 10 + 1
        if (9 - row) % 2 == 0:
            square += col
        else:
            square += (9 - col)
        return square

    def create_ascii_dice(self, value):
        """Create ASCII art dice"""
        dice_patterns = {
            1: [
                "+-------+",
                "|       |",
                "|   *   |",
                "|       |",
                "+-------+"
            ],
            2: [
                "+-------+",
                "| *     |",
                "|       |",
                "|     * |",
                "+-------+"
            ],
            3: [
                "+-------+",
                "| *     |",
                "|   *   |",
                "|     * |",
                "+-------+"
            ],
            4: [
                "+-------+",
                "| *   * |",
                "|       |",
                "| *   * |",
                "+-------+"
            ],
            5: [
                "+-------+",
                "| *   * |",
                "|   *   |",
                "| *   * |",
                "+-------+"
            ],
            6: [
                "+-------+",
                "| *   * |",
                "| *   * |",
                "| *   * |",
                "+-------+"
            ]
        }
        return dice_patterns.get(value, dice_patterns[1])

    def create_modern_board(self):
        """Create a modern ASCII board with 3D effect"""
        lines = []

        # Modern ASCII header with shadow effect (adjusted for wider board)
        lines.append(f"\n{self.BG_DARKER}{'  '*57}{self.RESET}")
        lines.append(f"{self.BG_DARKER}{self.BOLD}{self.WHITE}{self.center_text('>>> S N A K E S   &   L A D D E R S <<<', 114)}{self.RESET}")
        lines.append(f"{self.BG_DARKER}{self.DIM}{self.WHITE}{self.center_text('~ Modern ASCII Edition ~', 114)}{self.RESET}")
        lines.append(f"{self.BG_DARKER}{'  '*57}{self.RESET}")

        # 3D effect top shadow (adjusted for wider cells)
        lines.append(f"\n   {self.DIM}{'.'*111}{self.RESET}")
        lines.append(f"  {self.DIM}:{'='*111}:{self.RESET}")

        # Top border with 3D effect (11 chars per cell)
        lines.append(f"  {self.BOLD}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{self.RESET}")

        # Board rows
        for row in range(10):
            # Cell row with 3D effect
            row_line = f"  {self.BOLD}|{self.RESET}"

            for col in range(10):
                square_num = self.get_square_number(row, col)
                cell_content = self.format_modern_cell(square_num)
                row_line += cell_content + f"{self.BOLD}|{self.RESET}"

            # Add 3D shadow on right
            row_line += f"{self.DIM}:{self.RESET}"
            lines.append(row_line)

            # Row separator
            if row < 9:
                lines.append(f"  {self.BOLD}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{self.RESET}{self.DIM}:{self.RESET}")
            else:
                # Bottom border with 3D effect
                lines.append(f"  {self.BOLD}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{'-'*11}+{self.RESET}{self.DIM}:{self.RESET}")

        # Bottom 3D shadow
        lines.append(f"   {self.DIM}:{'.'*111}:{self.RESET}")
        lines.append(f"    {self.DIM}{'`'*111}'{self.RESET}")

        return lines

    def format_modern_cell(self, square_num):
        """Format a cell with modern ASCII styling - supports multiple players"""
        # Check for players
        players_here = []
        for pid, pos in self.players.items():
            if pos == square_num:
                players_here.append(pid)

        # Build player string for all players on this square
        player_str = ""
        if players_here:
            player_colors = [self.CYAN, self.YELLOW, self.MAGENTA, self.GREEN]
            player_parts = []
            for pid in players_here:
                color = player_colors[pid]
                symbol = self.player_symbols[pid]
                player_parts.append(f"{color}{symbol}{self.RESET}")
            player_str = "[" + "".join(player_parts) + "]"

        # Format cell content based on type
        if square_num == 100:
            # Winning square - special ASCII art
            if player_str:
                visible_player = len("[" + "".join([self.player_symbols[p] for p in players_here]) + "]")
                padding_needed = max(0, 5 - visible_player)
                base = f"*100{' '*padding_needed}{player_str}"
            else:
                base = " *=100=*   "
            content = f"{self.BG_YELLOW}{self.BLACK}{self.BOLD}{base}{self.RESET}"

        elif square_num in self.snakes:
            # Snake head - ASCII design
            snake = self.snakes[square_num]
            if player_str:
                visible_player = len("[" + "".join([self.player_symbols[p] for p in players_here]) + "]")
                padding_needed = max(0, 6 - visible_player)
                base = f"S{snake['id']}-{square_num:02d}{' '*padding_needed}{player_str}"
            else:
                base = f" S{snake['id']}-{square_num:02d}     "
            content = f"{self.BG_RED}{self.WHITE}{self.BOLD}{base}{self.RESET}"

        elif square_num in self.snake_tails:
            # Snake tail
            tail_info = self.snake_tails[square_num]
            if player_str:
                visible_player = len("[" + "".join([self.player_symbols[p] for p in players_here]) + "]")
                padding_needed = max(0, 6 - visible_player)
                base = f"v{tail_info['id']}-{square_num:02d}{' '*padding_needed}{player_str}"
            else:
                base = f" v{tail_info['id']}-{square_num:02d}     "
            content = f"{tail_info['color']}{base}{self.RESET}"

        elif square_num in self.ladders:
            # Ladder bottom - ASCII design
            ladder = self.ladders[square_num]
            if player_str:
                visible_player = len("[" + "".join([self.player_symbols[p] for p in players_here]) + "]")
                padding_needed = max(0, 6 - visible_player)
                base = f"L{ladder['id']}-{square_num:02d}{' '*padding_needed}{player_str}"
            else:
                base = f" L{ladder['id']}-{square_num:02d}     "
            content = f"{self.BG_GREEN}{self.WHITE}{self.BOLD}{base}{self.RESET}"

        elif square_num in self.ladder_tops:
            # Ladder top
            top_info = self.ladder_tops[square_num]
            if player_str:
                visible_player = len("[" + "".join([self.player_symbols[p] for p in players_here]) + "]")
                padding_needed = max(0, 6 - visible_player)
                base = f"^{top_info['id']}-{square_num:02d}{' '*padding_needed}{player_str}"
            else:
                base = f" ^{top_info['id']}-{square_num:02d}     "
            content = f"{top_info['color']}{base}{self.RESET}"

        else:
            # Regular square with gradient effect
            if square_num % 2 == 0:
                bg = self.BG_DARK
            else:
                bg = self.BG_GRAY

            if player_str:
                visible_player = len("[" + "".join([self.player_symbols[p] for p in players_here]) + "]")
                padding_needed = max(0, 7 - visible_player)
                base = f"  {square_num:02d}{' '*padding_needed}{player_str}"
            else:
                base = f"    {square_num:02d}     "
            content = f"{bg}{self.WHITE}{base}{self.RESET}"

        # Ensure exactly CELL_WIDTH visible characters
        visible_len = len(self.strip_ansi(content))
        if visible_len < self.CELL_WIDTH:
            padding = ' ' * (self.CELL_WIDTH - visible_len)
            # Find last RESET and add padding before it
            last_reset_idx = content.rfind(self.RESET)
            if last_reset_idx != -1:
                content = content[:last_reset_idx] + padding + content[last_reset_idx:]
            else:
                content = content + padding

        return content

    def display_modern_panels(self):
        """Display info panels with modern ASCII design"""
        lines = []

        # Player status panel with ASCII borders
        lines.append(f"\n  {self.BG_DARK}{self.BOLD}{self.WHITE} [ PLAYER STATUS ] {self.RESET}")
        lines.append(f"  +{'-'*48}+")

        for i in range(self.num_players):
            pos = self.players[i]
            name = self.player_names[i]
            symbol = self.player_symbols[i]
            color = [self.CYAN, self.YELLOW, self.MAGENTA, self.GREEN][i]

            status = ""
            if pos in self.snakes:
                status = f" {self.RED}<!> SNAKE{self.RESET}"
            elif pos in self.ladders:
                status = f" {self.GREEN}<^> LADDER{self.RESET}"
            elif pos == 100:
                status = f" {self.YELLOW}{self.BOLD}*** WINNER ***{self.RESET}"

            current = ">>>" if i == self.current_player else "   "
            lines.append(f"  | {current} {color}{self.BOLD}[{symbol}]{self.RESET} {name:12s} : Square {pos:3d}{status}")

        lines.append(f"  +{'-'*48}+")

        # Connections panel
        lines.append(f"\n  {self.BG_DARK}{self.BOLD}{self.WHITE} [ GAME CONNECTIONS ] {self.RESET}")
        lines.append(f"  .{'-'*48}.")

        lines.append(f"  : {self.RED}{self.BOLD}SNAKES{self.RESET} {self.DIM}(v = slide down){self.RESET}")
        for head, snake in sorted(self.snakes.items(), reverse=True):
            lines.append(f"  :   {snake['color']}S{snake['id']}{self.RESET} {head:02d} --> {snake['tail']:02d} {self.DIM}(-{head-snake['tail']}){self.RESET}")

        lines.append(f"  : {self.GREEN}{self.BOLD}LADDERS{self.RESET} {self.DIM}(^ = climb up){self.RESET}")
        for bottom, ladder in sorted(self.ladders.items()):
            lines.append(f"  :   {ladder['color']}L{ladder['id']}{self.RESET} {bottom:02d} --> {ladder['top']:02d} {self.DIM}(+{ladder['top']-bottom}){self.RESET}")

        lines.append(f"  '{'-'*48}'")

        return lines

    def animate_dice(self):
        """Animate dice roll with ASCII art"""
        print(f"\n  {self.BOLD}{self.YELLOW}Rolling dice...{self.RESET}")

        # Animation frames
        for _ in range(10):
            roll = random.randint(1, 6)
            print(f"\r  {self.BOLD}{self.YELLOW}Rolling dice... [{roll}]{self.RESET}", end="", flush=True)
            time.sleep(0.1)

        # Final roll with ASCII dice
        final = random.randint(1, 6)
        self.last_roll = final

        print(f"\r  {self.BOLD}{self.GREEN}Rolled: {final}{self.RESET}                ")

        # Display ASCII dice
        dice_art = self.create_ascii_dice(final)
        for line in dice_art:
            print(f"  {self.CYAN}{line}{self.RESET}")

        return final

    def animate_movement(self, player_id, start, end):
        """Animate movement with ASCII effects"""
        print(f"\n  {self.CYAN}Moving:{self.RESET}", end="")

        current = start
        while current < end:
            current += 1
            self.players[player_id] = current
            print(f" {self.BOLD}{current}{self.RESET}", end="", flush=True)
            time.sleep(0.2)
        print()

    def display_game(self):
        """Display complete game state"""
        self.clear_screen()

        # Display board
        board_lines = self.create_modern_board()
        for line in board_lines:
            print(line)

        # Display panels
        panel_lines = self.display_modern_panels()
        for line in panel_lines:
            print(line)

    def play_turn(self):
        """Handle a turn"""
        player_id = self.current_player
        name = self.player_names[player_id]
        symbol = self.player_symbols[player_id]
        color = [self.CYAN, self.YELLOW, self.MAGENTA, self.GREEN][player_id]

        print(f"\n  {self.BG_DARK}{color}{self.BOLD} [{symbol}] {name}'s Turn {self.RESET}")
        print(f"  Current position: Square {self.players[player_id]}")

        while True:
            cmd = input(f"\n  {self.DIM}Press ENTER to roll or 'q' to quit:{self.RESET} ").strip().lower()
            if cmd == 'q':
                print(f"\n  {self.YELLOW}Thanks for playing!{self.RESET}")
                return True
            if cmd == '':
                break

        # Roll dice
        roll = self.animate_dice()

        # Calculate movement
        old_pos = self.players[player_id]
        new_pos = old_pos + roll

        # Check for overshoot
        if new_pos > 100:
            print(f"  {self.YELLOW}Need exactly {100-old_pos} to win! Staying at {old_pos}.{self.RESET}")
            time.sleep(1.5)

            # Check if rolled 6 - player gets another turn even if they couldn't move
            if roll == 6:
                print(f"  {self.MAGENTA}{self.BOLD}[6] Rolled 6! Extra turn!{self.RESET}")
                time.sleep(1.5)
                return False  # Stay with same player

            # Otherwise move to next player
            self.current_player = (self.current_player + 1) % self.num_players
            return False

        # Animate movement
        self.animate_movement(player_id, old_pos, new_pos)

        # Check for snakes
        if new_pos in self.snakes:
            snake = self.snakes[new_pos]
            print(f"  {snake['color']}{self.BOLD}~~~ SNAKE {snake['id']}! ~~~ Sliding to {snake['tail']}...{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = snake['tail']

        # Check for ladders
        elif new_pos in self.ladders:
            ladder = self.ladders[new_pos]
            print(f"  {ladder['color']}{self.BOLD}||| LADDER {ladder['id']}! ||| Climbing to {ladder['top']}...{self.RESET}")
            time.sleep(1.5)
            self.players[player_id] = ladder['top']

            if ladder['top'] == 100:
                self.display_game()
                print(f"\n  {self.YELLOW}{self.BOLD}{'*'*50}{self.RESET}")
                print(f"  {self.YELLOW}{self.BOLD}*** {color}[{symbol}] {name} WINS! {self.YELLOW}***{self.RESET}")
                print(f"  {self.YELLOW}{self.BOLD}{'*'*50}{self.RESET}")
                return True

        # Check for win
        elif new_pos == 100:
            self.display_game()
            print(f"\n  {self.YELLOW}{self.BOLD}{'*'*50}{self.RESET}")
            print(f"  {self.YELLOW}{self.BOLD}*** {color}[{symbol}] {name} WINS! {self.YELLOW}***{self.RESET}")
            print(f"  {self.YELLOW}{self.BOLD}{'*'*50}{self.RESET}")
            return True

        # Check for bonus roll
        if roll == 6:
            print(f"  {self.MAGENTA}{self.BOLD}[6] Rolled 6! Extra turn!{self.RESET}")
            time.sleep(1.5)
            return False

        # Next player
        self.current_player = (self.current_player + 1) % self.num_players
        time.sleep(1.5)
        return False

    def setup_game(self):
        """Modern ASCII game setup"""
        self.clear_screen()

        # ASCII art splash screen
        print(f"\n{self.BOLD}{self.YELLOW}")
        print("     _____ _   _   ___   _   __ _____ _____    ___       ")
        print("    /  ___| \\ | | / _ \\ | | / /|  ___/  ___|  ( _ )      ")
        print("    \\ `--.|  \\| |/ /_\\ \\| |/ / | |__ \\ `--.   / _ \\/\\    ")
        print("     `--. \\ . ` ||  _  ||    \\ |  __| `--. \\ | (_>  <    ")
        print("    /\\__/ / |\\  || | | || |\\  \\| |___/\\__/ /  \\___/\\/    ")
        print("    \\____/\\_| \\_/\\_| |_/\\_| \\_/\\____/\\____/              ")
        print("                                                          ")
        print("     _       ___  ____________ ___________  _____        ")
        print("    | |     / _ \\ |  _  \\  _  \\  ___| ___ \\/  ___|       ")
        print("    | |    / /_\\ \\| | | | | | | |__ | |_/ /\\ `--.        ")
        print("    | |    |  _  || | | | | | |  __||    /  `--. \\       ")
        print("    | |____| | | || |/ /| |/ /| |___| |\\ \\ /\\__/ /       ")
        print("    \\_____/\\_| |_/|___/ |___/ \\____/\\_| \\_|\\____/        ")
        print(f"{self.RESET}")

        print(f"\n  {self.BG_DARK}{self.BOLD}{self.WHITE} ASCII Modern Edition {self.RESET}")
        print(f"\n  {self.BOLD}FEATURES:{self.RESET}")
        print(f"  {self.DIM}*{self.RESET} Pure ASCII graphics - no Unicode!")
        print(f"  {self.DIM}*{self.RESET} 3D board effect with shadows")
        print(f"  {self.DIM}*{self.RESET} Color-coded game elements")
        print(f"  {self.DIM}*{self.RESET} Smooth ASCII animations")

        print(f"\n  {self.BOLD}HOW TO PLAY:{self.RESET}")
        print(f"  {self.RED}S{self.RESET} = Snake head (slide down)")
        print(f"  {self.GREEN}L{self.RESET} = Ladder bottom (climb up)")
        print(f"  {self.YELLOW}*{self.RESET} = Reach square 100 to win")
        print(f"  {self.MAGENTA}6{self.RESET} = Roll 6 for extra turn")

        # Get players
        while True:
            try:
                num = input(f"\n  {self.BOLD}Number of players (1-4):{self.RESET} ").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                print(f"  {self.RED}Please enter 1-4{self.RESET}")
            except:
                print(f"  {self.RED}Invalid input{self.RESET}")

        # Get player names
        self.player_names = []
        colors = [self.CYAN, self.YELLOW, self.MAGENTA, self.GREEN]
        for i in range(self.num_players):
            symbol = self.player_symbols[i]
            color = colors[i]
            name = input(f"  {color}[{symbol}]{self.RESET} Player {i+1} name: ").strip()
            if not name:
                name = f"Player {i+1}"
            self.player_names.append(name[:12])
            self.players[i] = 0

        print(f"\n  {self.GREEN}{self.BOLD}>>> Ready to play! <<<{self.RESET}")
        input(f"  {self.DIM}Press ENTER to start...{self.RESET}")

    def run(self):
        """Main game loop"""
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_game()
            game_over = self.play_turn()

        print(f"\n  {self.BOLD}Game Complete!{self.RESET}")
        input(f"  {self.DIM}Press ENTER to exit...{self.RESET}")

if __name__ == "__main__":
    if sys.platform == "win32":
        os.system("color")

    game = ASCIIModernSnakesAndLadders()
    try:
        game.run()
    except KeyboardInterrupt:
        print(f"\n\n  Game interrupted.")
        sys.exit(0)