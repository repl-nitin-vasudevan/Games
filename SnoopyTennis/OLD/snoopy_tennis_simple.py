#!/usr/bin/env python3
"""
Snoopy Tennis - ASCII Game & Watch Recreation (Simplified Input Version)
Uses simpler keyboard controls for better compatibility
"""

import os
import sys
import time
import random
from enum import Enum
from dataclasses import dataclass
from typing import List
import termios
import tty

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
        # Game settings
        self.court_width = 60
        self.court_height = 20
        self.snoopy_x = 50
        self.net_x = 30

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
        self.game_speed = 0.03  # Faster game loop for responsive controls

        # Balls in play
        self.balls: List[Ball] = []

        # Input state
        self.hit_pressed = False

    def getch(self):
        """Get a single character from standard input."""
        fd = sys.stdin.fileno()
        old_settings = termios.tcgetattr(fd)
        try:
            tty.setraw(sys.stdin.fileno())
            # Set a very short timeout
            ch = None
            import select
            if select.select([sys.stdin], [], [], 0.001)[0]:
                ch = sys.stdin.read(1)
        finally:
            termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        return ch

    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')

    def spawn_ball(self):
        """Spawn a new ball from Charlie or Lucy"""
        current_time = time.time()

        # Control spawn rate
        min_delay = 2.0 - (self.score / 100) * 0.3  # Gets faster with score
        min_delay = max(0.8, min_delay)

        if current_time - self.last_ball_time < min_delay:
            return

        # Chance of Lucy appearing increases with score
        lucy_chance = min(0.4, 0.1 + (self.score / 500))
        sender = BallSender.LUCY if random.random() < lucy_chance else BallSender.CHARLIE

        # Random position
        position = random.choice([Position.TOP, Position.MIDDLE, Position.BOTTOM])

        # Ball speed (adjusted for faster game loop)
        base_speed = 0.5 if sender == BallSender.CHARLIE else 1.0  # Lucy is 2x faster

        # Create ball
        ball = Ball(
            x=5,  # Start from left side
            y=position,
            speed=base_speed,
            sender=sender
        )

        self.balls.append(ball)
        self.last_ball_time = current_time

    def update_balls(self):
        """Update ball positions"""
        for ball in self.balls[:]:
            if not ball.active:
                continue

            # Move ball
            ball.x += ball.speed

            # Check if ball reached Snoopy's hitting zone
            if self.snoopy_x - 2 <= ball.x <= self.snoopy_x + 1:
                # Ball is in hitting range
                if ball.y == self.snoopy_position and self.hit_pressed:
                    # Successfully hit!
                    self.score_hit(ball)
                    ball.active = False
                    self.balls.remove(ball)

            # Check if ball passed Snoopy (miss)
            elif ball.x > self.snoopy_x + 2:
                self.misses += 1
                ball.active = False
                self.balls.remove(ball)

    def score_hit(self, ball: Ball):
        """Score points for hitting a ball"""
        if self.chance_time:
            points = 6 if ball.sender == BallSender.LUCY else 5
        else:
            points = 3 if ball.sender == BallSender.LUCY else 2

        self.score += points

        # Check for bonus conditions
        score_mod = self.score % 1000
        if score_mod == 200 or score_mod == 500:
            if self.misses == 0:
                # Activate CHANCE TIME!
                self.chance_time = True
                self.chance_time_end = time.time() + random.randint(50, 70)
            else:
                # Clear all misses
                self.misses = 0

    def update_chance_time(self):
        """Update chance time status"""
        if self.chance_time and time.time() > self.chance_time_end:
            self.chance_time = False

    def handle_input(self):
        """Process keyboard input - simplified version using i/k for up/down"""
        self.hit_pressed = False
        key = self.getch()

        if key:
            # Use i/k for up/down movement (vim-style)
            if key in ['i', 'I']:  # Move up
                if self.snoopy_position == Position.MIDDLE:
                    self.snoopy_position = Position.TOP
                elif self.snoopy_position == Position.BOTTOM:
                    self.snoopy_position = Position.MIDDLE

            elif key in ['k', 'K']:  # Move down
                if self.snoopy_position == Position.TOP:
                    self.snoopy_position = Position.MIDDLE
                elif self.snoopy_position == Position.MIDDLE:
                    self.snoopy_position = Position.BOTTOM

            elif key == ' ':  # Spacebar to hit
                self.hit_pressed = True

            elif key in ['q', 'Q']:  # Quit
                self.running = False

            elif key in ['r', 'R'] and self.game_over:  # Restart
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
        """Render the game display"""
        self.clear_screen()

        # Create display buffer
        display = []

        # Header
        display.append("=" * 70)
        display.append("                    SNOOPY TENNIS - GAME & WATCH")
        display.append("=" * 70)

        # Score line
        status = "  [CHANCE TIME!]" if self.chance_time else ""
        display.append(f"  Score: {self.score:04d}  |  Misses: {self.misses}  |  High Score: {self.high_score:04d}{status}")
        display.append("-" * 70)

        # Court display
        court = []
        for row in range(self.court_height):
            line = [' '] * self.court_width

            # Draw net
            if row % 2 == 0:
                line[self.net_x] = '|'

            # Draw Charlie and Lucy (left side)
            if row == 8:
                line[2:9] = list("Charlie")
            elif row == 12:
                line[2:6] = list("Lucy")

            # Draw Snoopy
            snoopy_row = self.position_rows[self.snoopy_position]
            if abs(row - snoopy_row) <= 1:
                if row == snoopy_row - 1:
                    line[self.snoopy_x:self.snoopy_x+3] = list("^-^")
                elif row == snoopy_row:
                    line[self.snoopy_x:self.snoopy_x+3] = list("[S]")
                elif row == snoopy_row + 1:
                    line[self.snoopy_x:self.snoopy_x+3] = list("===")

            # Draw balls
            for ball in self.balls:
                if ball.active:
                    ball_row = self.position_rows[ball.y]
                    if row == ball_row:
                        ball_x = int(ball.x)
                        if 0 <= ball_x < self.court_width:
                            if ball.sender == BallSender.LUCY:
                                line[ball_x] = 'O'  # Lucy's ball (bigger/faster)
                            else:
                                line[ball_x] = 'o'  # Charlie's ball

            court.append('  |' + ''.join(line) + '|')

        display.extend(court)

        # Footer
        display.append("-" * 70)
        display.append("  Controls: I = Up  |  K = Down  |  SPACE = Hit  |  Q = Quit")

        if self.game_over:
            display.append("")
            display.append("                        GAME OVER!")
            display.append(f"                     Final Score: {self.score}")
            display.append("                    Press R to restart")
        else:
            display.append("  Charlie's balls: 2 pts  |  Lucy's balls: 3 pts (2x speed)")
            display.append("  Bonus at 200/500 pts: Clear misses or CHANCE TIME (5/6 pts)")

        # Print display
        print('\n'.join(display))

        # Position mappings
        self.position_rows = {
            Position.TOP: 5,
            Position.MIDDLE: 10,
            Position.BOTTOM: 15
        }

    def check_game_over(self):
        """Check if game should end"""
        if self.misses >= 5:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score

    def run(self):
        """Main game loop"""
        try:
            while self.running:
                if not self.game_over:
                    # Game logic
                    self.handle_input()
                    self.spawn_ball()
                    self.update_balls()
                    self.update_chance_time()
                    self.check_game_over()
                else:
                    # Only handle input when game over
                    self.handle_input()

                # Render
                self.render()

                # Game speed control
                time.sleep(self.game_speed)

        except KeyboardInterrupt:
            pass

        finally:
            self.clear_screen()
            print("Thanks for playing Snoopy Tennis!")

def main():
    """Main entry point"""
    print("Loading Snoopy Tennis...")
    print("Based on the 1982 Nintendo Game & Watch game")
    print("\nControls for this version:")
    print("- Press I to move UP")
    print("- Press K to move DOWN")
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