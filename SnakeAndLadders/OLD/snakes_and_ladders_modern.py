#!/usr/bin/env python3

import random
import os
import sys
import time
import re

class ModernSnakesAndLadders:
    def __init__(self):
        self.board_size = 100
        self.players = {}
        self.player_icons = ['⬢', '⬡', '◈', '◇']  # Modern geometric shapes
        self.player_names = []
        self.current_player = 0
        self.num_players = 0
        self.last_roll = 0
        self.move_history = []

        # Modern color palette
        self.COLORS = {
            'reset': '\033[0m',
            'bold': '\033[1m',
            'dim': '\033[2m',
            'italic': '\033[3m',
            'underline': '\033[4m',
            'blink': '\033[5m',
            'reverse': '\033[7m',
            'hidden': '\033[8m',

            # Foreground colors - Modern palette
            'coral': '\033[38;5;209m',
            'mint': '\033[38;5;121m',
            'sky': '\033[38;5;117m',
            'lavender': '\033[38;5;183m',
            'gold': '\033[38;5;220m',
            'rose': '\033[38;5;211m',
            'teal': '\033[38;5;80m',
            'peach': '\033[38;5;217m',

            # Standard colors
            'white': '\033[97m',
            'gray': '\033[90m',
            'black': '\033[30m',
            'red': '\033[91m',
            'green': '\033[92m',
            'yellow': '\033[93m',
            'blue': '\033[94m',
            'magenta': '\033[95m',
            'cyan': '\033[96m',

            # Backgrounds
            'bg_black': '\033[40m',
            'bg_white': '\033[107m',
            'bg_gray': '\033[100m',
            'bg_dark': '\033[48;5;234m',
            'bg_darker': '\033[48;5;232m',
            'bg_gradient1': '\033[48;5;236m',
            'bg_gradient2': '\033[48;5;237m',
            'bg_gradient3': '\033[48;5;238m',
        }

        # Snakes with modern design
        self.snakes = {
            97: {'tail': 78, 'icon': '⚡', 'color': self.COLORS['coral']},
            93: {'tail': 73, 'icon': '◉', 'color': self.COLORS['rose']},
            87: {'tail': 24, 'icon': '◎', 'color': self.COLORS['gold']},
            62: {'tail': 19, 'icon': '◈', 'color': self.COLORS['peach']},
            54: {'tail': 34, 'icon': '◊', 'color': self.COLORS['lavender']},
            17: {'tail': 7,  'icon': '○', 'color': self.COLORS['sky']},
        }

        # Ladders with modern design
        self.ladders = {
            1:  {'top': 38, 'icon': '▲', 'color': self.COLORS['mint']},
            4:  {'top': 14, 'icon': '△', 'color': self.COLORS['teal']},
            9:  {'top': 31, 'icon': '▴', 'color': self.COLORS['sky']},
            21: {'top': 42, 'icon': '▵', 'color': self.COLORS['lavender']},
            28: {'top': 84, 'icon': '▶', 'color': self.COLORS['gold']},
            51: {'top': 67, 'icon': '▷', 'color': self.COLORS['mint']},
            71: {'top': 91, 'icon': '▸', 'color': self.COLORS['teal']},
        }

        # Player colors
        self.player_colors = [
            self.COLORS['cyan'],
            self.COLORS['yellow'],
            self.COLORS['magenta'],
            self.COLORS['green']
        ]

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

    def create_modern_board(self):
        """Create a modern, visually appealing board"""
        lines = []
        c = self.COLORS

        # Modern header with gradient effect
        lines.append(f"\n{c['bg_darker']}{'  '*45}{c['reset']}")
        header_text = f"{c['bold']}{c['white']}◆ ◇ ◈  SNAKES & LADDERS  ◈ ◇ ◆{c['reset']}"
        lines.append(f"{c['bg_darker']}{self.center_text(header_text, 90)}{c['reset']}")
        lines.append(f"{c['bg_darker']}{'  '*45}{c['reset']}")

        # Create board with modern styling
        lines.append(f"\n  {c['dim']}╭{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}┬{'─'*8}╮{c['reset']}")

        for row in range(10):
            row_line = f"  {c['dim']}│{c['reset']}"

            for col in range(10):
                square_num = self.get_square_number(row, col)
                cell_content = self.format_modern_cell(square_num)
                row_line += cell_content + f"{c['dim']}│{c['reset']}"

            lines.append(row_line)

            # Row separator
            if row < 9:
                lines.append(f"  {c['dim']}├{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┼{'─'*8}┤{c['reset']}")

        lines.append(f"  {c['dim']}╰{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}┴{'─'*8}╯{c['reset']}")

        return lines

    def format_modern_cell(self, square_num):
        """Format a cell with modern styling"""
        c = self.COLORS

        # Check for players
        players_here = []
        for pid, pos in self.players.items():
            if pos == square_num:
                players_here.append(pid)

        # Determine cell type and styling
        cell_bg = c['bg_dark']
        content = ""

        if square_num == 100:
            # Winning square - special design
            cell_bg = c['bg_gradient3']
            content = f"{c['gold']}{c['bold']} ★100★ {c['reset']}"
        elif square_num in self.snakes:
            # Snake head - modern design
            snake = self.snakes[square_num]
            cell_bg = c['bg_gradient2']
            content = f"{snake['color']}{c['bold']}{snake['icon']}{square_num:02d}{snake['icon']} {c['reset']}"
        elif square_num in [s['tail'] for s in self.snakes.values()]:
            # Snake tail
            for head, snake in self.snakes.items():
                if snake['tail'] == square_num:
                    content = f"{snake['color']}{c['dim']}↘{square_num:02d}  {c['reset']}"
                    break
        elif square_num in self.ladders:
            # Ladder bottom - modern design
            ladder = self.ladders[square_num]
            cell_bg = c['bg_gradient1']
            content = f"{ladder['color']}{c['bold']}{ladder['icon']}{square_num:02d}{ladder['icon']} {c['reset']}"
        elif square_num in [l['top'] for l in self.ladders.values()]:
            # Ladder top
            for bottom, ladder in self.ladders.items():
                if ladder['top'] == square_num:
                    content = f"{ladder['color']}{c['dim']}↗{square_num:02d}  {c['reset']}"
                    break
        else:
            # Regular square - clean design
            if square_num % 10 == 0 or square_num % 10 == 1:
                content = f"{c['gray']} {square_num:02d}    {c['reset']}"
            else:
                content = f"{c['dim']}{c['white']} {square_num:02d}    {c['reset']}"

        # Add players with modern icons
        if players_here:
            player_id = players_here[0]
            player_icon = self.player_icons[player_id]
            player_color = self.player_colors[player_id]
            # Overlay player on the right side of cell
            content = content[:len(content)-8] + f"{player_color}{c['bold']}{player_icon}{c['reset']} "

        return f"{cell_bg}{content}"

    def display_modern_status(self):
        """Display status panels with modern design"""
        c = self.COLORS
        lines = []

        # Players panel
        lines.append(f"\n{c['bg_gradient1']}  {c['bold']}{c['white']}PLAYERS{c['reset']}{c['bg_gradient1']}{'  '*41}{c['reset']}")

        for i in range(self.num_players):
            pos = self.players[i]
            name = self.player_names[i]
            icon = self.player_icons[i]
            color = self.player_colors[i]

            # Status indicators
            status = ""
            if pos in self.snakes:
                status = f" {c['coral']}⚡ SNAKE{c['reset']}"
            elif pos in self.ladders:
                status = f" {c['mint']}▲ LADDER{c['reset']}"
            elif pos == 100:
                status = f" {c['gold']}{c['bold']}★ WINNER ★{c['reset']}"

            # Current player indicator
            if i == self.current_player:
                indicator = f"{c['bold']}▶{c['reset']}"
            else:
                indicator = " "

            lines.append(f"  {indicator} {color}{c['bold']}{icon}{c['reset']} {name:12s} │ Square {pos:3d}{status}")

        # Game info panel
        lines.append(f"\n{c['bg_gradient1']}  {c['bold']}{c['white']}CONNECTIONS{c['reset']}{c['bg_gradient1']}{'  '*38}{c['reset']}")

        # Show connections in a modern way
        lines.append(f"  {c['coral']}Snakes{c['reset']} ⚡ {c['dim']}(slide down){c['reset']}")
        for head, snake in sorted(self.snakes.items(), reverse=True):
            lines.append(f"    {snake['color']}{snake['icon']}{c['reset']} {head:2d} → {snake['tail']:2d} {c['dim']}(-{head-snake['tail']}){c['reset']}")

        lines.append(f"  {c['mint']}Ladders{c['reset']} ▲ {c['dim']}(climb up){c['reset']}")
        for bottom, ladder in sorted(self.ladders.items()):
            lines.append(f"    {ladder['color']}{ladder['icon']}{c['reset']} {bottom:2d} → {ladder['top']:2d} {c['dim']}(+{ladder['top']-bottom}){c['reset']}")

        return lines

    def animate_dice_modern(self):
        """Modern dice animation"""
        c = self.COLORS
        frames = ['⚀', '⚁', '⚂', '⚃', '⚄', '⚅']

        print(f"\n  {c['bold']}Rolling...{c['reset']}", end="")

        for _ in range(15):
            roll = random.randint(0, 5)
            print(f"\r  {c['bold']}Rolling... {c['cyan']}{frames[roll]}{c['reset']}", end="", flush=True)
            time.sleep(0.08)

        final = random.randint(1, 6)
        self.last_roll = final
        print(f"\r  {c['bold']}Rolled: {c['gold']}{frames[final-1]} ({final}){c['reset']}    ")
        return final

    def animate_movement(self, player_id, start, end):
        """Animate player movement with modern effects"""
        c = self.COLORS
        path = []
        current = start

        # Build path
        while current < end:
            current += 1
            path.append(current)

        # Animate along path
        print(f"\n  {c['cyan']}Moving:{c['reset']}", end="")
        for pos in path:
            self.players[player_id] = pos
            print(f" {c['bold']}{pos}{c['reset']}", end="", flush=True)
            time.sleep(0.2)
        print()

    def play_turn(self):
        """Handle a turn with modern UI"""
        c = self.COLORS
        player_id = self.current_player
        name = self.player_names[player_id]
        icon = self.player_icons[player_id]
        color = self.player_colors[player_id]

        print(f"\n  {c['bg_gradient2']}{color}{c['bold']} {icon} {name}'s Turn {c['reset']}")
        print(f"  Current position: Square {self.players[player_id]}")

        # Wait for input
        while True:
            cmd = input(f"\n  {c['dim']}Press ENTER to roll or 'q' to quit:{c['reset']} ").strip().lower()
            if cmd == 'q':
                print(f"\n  {c['yellow']}Thanks for playing!{c['reset']}")
                return True
            if cmd == '':
                break

        # Roll dice
        roll = self.animate_dice_modern()

        # Calculate movement
        old_pos = self.players[player_id]
        new_pos = old_pos + roll

        # Check for overshoot
        if new_pos > 100:
            print(f"  {c['yellow']}Need exactly {100-old_pos} to win!{c['reset']}")
            time.sleep(1.5)
            return False

        # Animate movement
        self.animate_movement(player_id, old_pos, new_pos)

        # Check for snakes
        if new_pos in self.snakes:
            snake = self.snakes[new_pos]
            print(f"  {snake['color']}{c['bold']}⚡ SNAKE! Sliding to {snake['tail']}...{c['reset']}")
            time.sleep(1)
            self.players[player_id] = snake['tail']
            self.move_history.append(('snake', player_id, new_pos, snake['tail']))

        # Check for ladders
        elif new_pos in self.ladders:
            ladder = self.ladders[new_pos]
            print(f"  {ladder['color']}{c['bold']}▲ LADDER! Climbing to {ladder['top']}...{c['reset']}")
            time.sleep(1)
            self.players[player_id] = ladder['top']
            self.move_history.append(('ladder', player_id, new_pos, ladder['top']))

            if ladder['top'] == 100:
                self.display_game()
                print(f"\n  {c['gold']}{c['bold']}{'★'*20}{c['reset']}")
                print(f"  {color}{c['bold']}{icon} {name} WINS!{c['reset']}")
                print(f"  {c['gold']}{c['bold']}{'★'*20}{c['reset']}")
                return True

        # Check for win
        elif new_pos == 100:
            self.display_game()
            print(f"\n  {c['gold']}{c['bold']}{'★'*20}{c['reset']}")
            print(f"  {color}{c['bold']}{icon} {name} WINS!{c['reset']}")
            print(f"  {c['gold']}{c['bold']}{'★'*20}{c['reset']}")
            return True

        # Check for bonus roll
        if roll == 6:
            print(f"  {c['magenta']}{c['bold']}⚅ Rolled 6! Extra turn!{c['reset']}")
            time.sleep(1.5)
            return False

        # Next player
        self.current_player = (self.current_player + 1) % self.num_players
        time.sleep(1.5)
        return False

    def display_game(self):
        """Display the complete game state"""
        self.clear_screen()

        # Display board
        board_lines = self.create_modern_board()
        for line in board_lines:
            print(line)

        # Display status
        status_lines = self.display_modern_status()
        for line in status_lines:
            print(line)

    def setup_game(self):
        """Modern game setup"""
        c = self.COLORS
        self.clear_screen()

        # Modern splash screen
        print(f"\n{c['bg_darker']}{'  '*45}{c['reset']}")
        header_text = f"{c['bold']}{c['white']}◆ ◇ ◈  SNAKES & LADDERS  ◈ ◇ ◆{c['reset']}"
        subtitle_text = f"{c['dim']}{c['white']}Modern Edition{c['reset']}"
        print(f"{c['bg_darker']}{self.center_text(header_text, 90)}{c['reset']}")
        print(f"{c['bg_darker']}{self.center_text(subtitle_text, 90)}{c['reset']}")
        print(f"{c['bg_darker']}{'  '*45}{c['reset']}")

        print(f"\n  {c['bold']}GAME FEATURES{c['reset']}")
        print(f"  {c['dim']}├─{c['reset']} Modern minimalist design")
        print(f"  {c['dim']}├─{c['reset']} Smooth animations")
        print(f"  {c['dim']}├─{c['reset']} Color-coded game elements")
        print(f"  {c['dim']}└─{c['reset']} Enhanced visual feedback")

        print(f"\n  {c['bold']}HOW TO PLAY{c['reset']}")
        print(f"  {c['coral']}⚡{c['reset']} Avoid snakes - they slide you down")
        print(f"  {c['mint']}▲{c['reset']} Find ladders - they lift you up")
        print(f"  {c['gold']}★{c['reset']} Reach square 100 to win")
        print(f"  {c['magenta']}⚅{c['reset']} Roll 6 for an extra turn")

        # Get number of players
        while True:
            try:
                num = input(f"\n  {c['bold']}Players (1-4):{c['reset']} ").strip()
                if num in ['1', '2', '3', '4']:
                    self.num_players = int(num)
                    break
                print(f"  {c['red']}Please enter 1-4{c['reset']}")
            except:
                print(f"  {c['red']}Invalid input{c['reset']}")

        # Get player names
        self.player_names = []
        for i in range(self.num_players):
            icon = self.player_icons[i]
            color = self.player_colors[i]
            name = input(f"  {color}{icon}{c['reset']} Player {i+1} name: ").strip()
            if not name:
                name = f"Player {i+1}"
            self.player_names.append(name[:12])
            self.players[i] = 0

        print(f"\n  {c['green']}{c['bold']}✓ Ready to play!{c['reset']}")
        input(f"  {c['dim']}Press ENTER to start...{c['reset']}")

    def run(self):
        """Main game loop"""
        self.setup_game()

        game_over = False
        while not game_over:
            self.display_game()
            game_over = self.play_turn()

        c = self.COLORS
        print(f"\n  {c['bold']}Game Complete!{c['reset']}")
        input(f"  {c['dim']}Press ENTER to exit...{c['reset']}")

if __name__ == "__main__":
    if sys.platform == "win32":
        os.system("color")

    game = ModernSnakesAndLadders()
    try:
        game.run()
    except KeyboardInterrupt:
        print(f"\n\n  Game interrupted.")
        sys.exit(0)