#!/usr/bin/env python3
"""
Snoopy Tennis - ASCII Game & Watch Recreation
Fixed version with proper terminal handling
"""

import os
import sys
import time
import random
from enum import Enum
from dataclasses import dataclass
from typing import List

# Check for Windows
if sys.platform == 'win32':
    import msvcrt
else:
    import termios
    import tty
    import select

class Position(Enum):
    TOP = 0
    MIDDLE = 1
    BOTTOM = 2

class BallSender(Enum):
    CHARLIE = "Charlie"
    LUCY = "Lucy"

@dataclass
class Ball:
    x: float
    y: Position
    speed: float
    sender: BallSender
    active: bool = True

class SnoopyTennis:
    def __init__(self):
        # Court dimensions
        self.court_width = 60
        self.court_height = 20
        self.snoopy_x = 50
        self.net_x = 30

        # Position mappings - MUST BE HERE!
        self.position_rows = {
            Position.TOP: 5,
            Position.MIDDLE: 10,
            Position.BOTTOM: 15
        }

        # Player state
        self.snoopy_position = Position.MIDDLE
        self.score = 0
        self.misses = 0
        self.high_score = 0

        # Game state
        self.running = True
        self.game_over = False
        self.chance_time = False
        self.chance_time_end = 0
        self.last_ball_time = time.time()
        self.game_speed = 0.05  # Standard game speed

        # Balls
        self.balls = []

        # Input
        self.hit_pressed = False
        self.old_settings = None

    def setup_terminal(self):
        """Setup terminal for game input"""
        if sys.platform != 'win32':
            self.old_settings = termios.tcgetattr(sys.stdin)

    def restore_terminal(self):
        """Restore terminal settings"""
        if sys.platform != 'win32' and self.old_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.old_settings)

    def get_key_press(self):
        """Get a single keypress with timeout"""
        if sys.platform == 'win32':
            if msvcrt.kbhit():
                key = msvcrt.getch()
                if key in [b'\xe0', b'\x00']:  # Special keys on Windows
                    key = msvcrt.getch()
                    if key == b'H':  # Up arrow
                        return 'UP'
                    elif key == b'P':  # Down arrow
                        return 'DOWN'
                return key.decode('utf-8', errors='ignore')
        else:
            # Unix/Linux/Mac
            fd = sys.stdin.fileno()
            old_settings = termios.tcgetattr(fd)
            try:
                tty.setraw(sys.stdin.fileno())
                # Check for available input with timeout
                if select.select([sys.stdin], [], [], 0.001)[0]:
                    key = sys.stdin.read(1)

                    # Check for escape sequences (arrow keys)
                    if key == '\x1b':
                        if select.select([sys.stdin], [], [], 0.001)[0]:
                            key += sys.stdin.read(1)
                            if key[-1] == '[':
                                if select.select([sys.stdin], [], [], 0.001)[0]:
                                    key += sys.stdin.read(1)
                                    if key[-1] == 'A':
                                        return 'UP'
                                    elif key[-1] == 'B':
                                        return 'DOWN'
                    return key
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return None

    def clear_screen(self):
        """Clear terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')

    def spawn_ball(self):
        """Spawn new tennis ball"""
        current_time = time.time()

        # Control spawn rate
        min_delay = 2.0 - (self.score / 100) * 0.3
        min_delay = max(0.8, min_delay)

        if current_time - self.last_ball_time < min_delay:
            return

        # Lucy appears more with higher score
        lucy_chance = min(0.4, 0.1 + (self.score / 500))
        sender = BallSender.LUCY if random.random() < lucy_chance else BallSender.CHARLIE

        # Random position
        position = random.choice(list(Position))

        # Ball speed
        base_speed = 0.8 if sender == BallSender.CHARLIE else 1.6

        # Create ball
        ball = Ball(
            x=5,
            y=position,
            speed=base_speed,
            sender=sender
        )

        self.balls.append(ball)
        self.last_ball_time = current_time

    def update_balls(self):
        """Update ball positions and check collisions"""
        for ball in self.balls[:]:
            if not ball.active:
                continue

            # Move ball
            ball.x += ball.speed

            # Check hit zone
            if self.snoopy_x - 2 <= ball.x <= self.snoopy_x + 1:
                if ball.y == self.snoopy_position and self.hit_pressed:
                    # Hit!
                    self.score_hit(ball)
                    ball.active = False
                    self.balls.remove(ball)

            # Check miss
            elif ball.x > self.snoopy_x + 2:
                self.misses += 1
                ball.active = False
                self.balls.remove(ball)

    def score_hit(self, ball):
        """Score points for successful hit"""
        if self.chance_time:
            points = 6 if ball.sender == BallSender.LUCY else 5
        else:
            points = 3 if ball.sender == BallSender.LUCY else 2

        self.score += points

        # Check bonus conditions
        score_mod = self.score % 1000
        if score_mod == 200 or score_mod == 500:
            if self.misses == 0:
                # CHANCE TIME!
                self.chance_time = True
                self.chance_time_end = time.time() + random.randint(50, 70)
            else:
                # Clear misses
                self.misses = 0

    def update_chance_time(self):
        """Update chance time status"""
        if self.chance_time and time.time() > self.chance_time_end:
            self.chance_time = False

    def handle_input(self):
        """Process player input"""
        self.hit_pressed = False
        key = self.get_key_press()

        if key:
            if key == 'UP' or key in ['w', 'W']:
                if self.snoopy_position == Position.MIDDLE:
                    self.snoopy_position = Position.TOP
                elif self.snoopy_position == Position.BOTTOM:
                    self.snoopy_position = Position.MIDDLE

            elif key == 'DOWN' or key in ['s', 'S']:
                if self.snoopy_position == Position.TOP:
                    self.snoopy_position = Position.MIDDLE
                elif self.snoopy_position == Position.MIDDLE:
                    self.snoopy_position = Position.BOTTOM

            elif key == ' ':
                self.hit_pressed = True

            elif key in ['q', 'Q']:
                self.running = False

            elif key in ['r', 'R'] and self.game_over:
                self.reset_game()

    def reset_game(self):
        """Reset game to initial state"""
        self.snoopy_position = Position.MIDDLE
        self.score = 0
        self.misses = 0
        self.game_over = False
        self.chance_time = False
        self.chance_time_end = 0
        self.balls = []
        self.last_ball_time = time.time()

    def render(self):
        """Render game display"""
        self.clear_screen()

        # Build display
        display = []

        # Header
        display.append("=" * 70)
        display.append("                    SNOOPY TENNIS - GAME & WATCH")
        display.append("=" * 70)

        # Score
        status = "  [CHANCE TIME!]" if self.chance_time else ""
        display.append(f"  Score: {self.score:04d}  |  Misses: {self.misses}  |  High Score: {self.high_score:04d}{status}")
        display.append("-" * 70)

        # Court
        court = []
        for row in range(self.court_height):
            line = [' '] * self.court_width

            # Net
            if row % 2 == 0:
                line[self.net_x] = '|'

            # Charlie and Lucy
            if row == 8:
                line[2:9] = list("Charlie")
            elif row == 12:
                line[2:6] = list("Lucy")

            # Snoopy
            snoopy_row = self.position_rows[self.snoopy_position]
            if abs(row - snoopy_row) <= 1:
                if row == snoopy_row - 1:
                    line[self.snoopy_x:self.snoopy_x+3] = list("^-^")
                elif row == snoopy_row:
                    line[self.snoopy_x:self.snoopy_x+3] = list("[S]")
                elif row == snoopy_row + 1:
                    line[self.snoopy_x:self.snoopy_x+3] = list("===")

            # Balls
            for ball in self.balls:
                if ball.active:
                    ball_row = self.position_rows[ball.y]
                    if row == ball_row:
                        ball_x = int(ball.x)
                        if 0 <= ball_x < self.court_width:
                            if ball.sender == BallSender.LUCY:
                                line[ball_x] = 'O'
                            else:
                                line[ball_x] = 'o'

            court.append('  |' + ''.join(line) + '|')

        display.extend(court)

        # Footer
        display.append("-" * 70)
        display.append("  Controls: ↑/↓ or W/S = Move  |  SPACE = Hit  |  Q = Quit")

        if self.game_over:
            display.append("")
            display.append("                        GAME OVER!")
            display.append(f"                     Final Score: {self.score}")
            display.append("                    Press R to restart")
        else:
            display.append("  Charlie's balls: 2 pts  |  Lucy's balls: 3 pts (2x speed)")
            display.append("  Bonus at 200/500 pts: Clear misses or CHANCE TIME (5/6 pts)")

        # Print
        print('\n'.join(display))

    def check_game_over(self):
        """Check if game is over"""
        if self.misses >= 5:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score

    def run(self):
        """Main game loop"""
        self.setup_terminal()

        try:
            while self.running:
                if not self.game_over:
                    self.handle_input()
                    self.spawn_ball()
                    self.update_balls()
                    self.update_chance_time()
                    self.check_game_over()
                else:
                    self.handle_input()

                self.render()
                time.sleep(self.game_speed)

        except KeyboardInterrupt:
            pass
        finally:
            self.restore_terminal()
            self.clear_screen()
            print("Thanks for playing Snoopy Tennis!")

def main():
    """Entry point"""
    print("Loading Snoopy Tennis...")
    print("Based on the 1982 Nintendo Game & Watch game")
    print("\nInstructions:")
    print("- Use ↑/↓ arrow keys OR W/S to move Snoopy up and down")
    print("- Press SPACE when the ball reaches Snoopy to hit it back")
    print("- Charlie's balls (o) = 2 points, normal speed")
    print("- Lucy's balls (O) = 3 points, double speed!")
    print("- Reach 200 or 500 points to clear misses")
    print("- If no misses at bonus, enter CHANCE TIME for bonus points!")
    print("\nPress ENTER to start...")
    input()

    game = SnoopyTennis()
    game.run()

if __name__ == "__main__":
    main()