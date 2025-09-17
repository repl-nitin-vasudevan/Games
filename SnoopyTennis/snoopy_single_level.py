#!/usr/bin/env python3
"""
Snoopy Tennis - Complete Cross-Platform Version
Works on both macOS and Windows with proper terminal handling
"""

import os
import sys
import time
import random
import threading
from enum import Enum
from dataclasses import dataclass
from typing import List, Optional
import atexit

# Platform-specific imports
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
    returning: bool = False

@dataclass
class Message:
    text: str
    x: int
    y: int
    lifetime: int

class InputHandler:
    """Cross-platform keyboard input handler"""
    def __init__(self):
        self.last_key = None
        self.running = True
        self.old_settings = None

        # Save terminal settings for restoration
        if sys.platform != 'win32':
            self.fd = sys.stdin.fileno()
            self.old_settings = termios.tcgetattr(self.fd)
            atexit.register(self.cleanup)  # Ensure cleanup on exit

        self.thread = threading.Thread(target=self._input_loop, daemon=True)
        self.thread.start()

    def _input_loop(self):
        """Input loop for both platforms"""
        if sys.platform == 'win32':
            # Windows input handling
            while self.running:
                if msvcrt.kbhit():
                    key = msvcrt.getch()
                    # Convert to string
                    try:
                        self.last_key = key.decode('utf-8')
                    except:
                        self.last_key = None
                time.sleep(0.01)
        else:
            # Unix/macOS input handling
            try:
                tty.setcbreak(self.fd)
                while self.running:
                    if select.select([sys.stdin], [], [], 0.1)[0]:
                        self.last_key = sys.stdin.read(1)
                    time.sleep(0.01)
            except:
                pass

    def get_key(self):
        """Get the last pressed key"""
        key = self.last_key
        self.last_key = None
        return key

    def cleanup(self):
        """Restore terminal to original state"""
        if sys.platform != 'win32' and self.old_settings:
            try:
                termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old_settings)
            except:
                pass

    def stop(self):
        """Stop the input thread and cleanup"""
        self.running = False
        self.cleanup()

class SnoopyTennis:
    def __init__(self):
        # Court dimensions
        self.court_width = 60
        self.court_height = 20
        self.snoopy_x = 50
        self.net_x = 30

        # Hit zone boundaries
        self.hit_zone_start = 48
        self.hit_zone_end = 52

        # Position mappings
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
        self.consecutive_hits = 0

        # Game state
        self.running = True
        self.game_over = False
        self.chance_time = False
        self.chance_time_end = 0
        self.last_ball_time = time.time()
        self.game_speed = 0.05

        # Balls and effects
        self.balls = []
        self.messages = []
        self.last_action = ""
        self.last_action_time = 0

        # Input
        self.input_handler = InputHandler()
        self.space_pressed = False
        self.space_indicator = 0

        # Snoopy dog sprites (3 lines each)
        self.snoopy_normal = [
            " .-.",   # Head with ear
            "(_*>",   # Face pointing right
            " ^^"     # Feet
        ]

        self.snoopy_hitting = [
            " .=.",   # Alert ears
            "(o*>=",  # Hitting with racket
            " ^^"     # Feet
        ]

    def clear_screen(self):
        """Clear terminal screen"""
        if sys.platform == 'win32':
            os.system('cls')
        else:
            # Use ANSI escape codes for better terminal handling
            print('\033[2J\033[H', end='')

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
        hit_registered = False

        for ball in self.balls[:]:
            if not ball.active:
                continue

            # Move ball
            if ball.returning:
                # Ball is returning after being hit
                ball.x -= ball.speed * 2
                if ball.x < 0:
                    ball.active = False
                    self.balls.remove(ball)
            else:
                # Ball moving toward Snoopy
                ball.x += ball.speed

                # Check if ball is in hit zone
                if self.hit_zone_start <= ball.x <= self.hit_zone_end:
                    # Ball is in the hit zone!
                    if ball.y == self.snoopy_position and self.space_pressed and not hit_registered:
                        # SUCCESSFUL HIT!
                        self.hit_ball(ball)
                        ball.returning = True
                        hit_registered = True

                # Check if ball passed the hit zone (miss)
                elif ball.x > self.hit_zone_end + 1:
                    # MISS!
                    self.miss_ball(ball)
                    ball.active = False
                    self.balls.remove(ball)

        # Reset space_pressed after checking all balls
        if self.space_pressed:
            self.space_pressed = False

    def hit_ball(self, ball):
        """Handle successful hit"""
        # Calculate points
        if self.chance_time:
            points = 6 if ball.sender == BallSender.LUCY else 5
        else:
            points = 3 if ball.sender == BallSender.LUCY else 2

        self.score += points
        self.consecutive_hits += 1

        # Add success message
        sender_name = "Lucy's" if ball.sender == BallSender.LUCY else "Charlie's"
        self.add_message(f"HIT! +{points}", self.snoopy_x - 2, self.position_rows[ball.y] - 2)
        self.last_action = f"✓ HIT {sender_name} ball! +{points} pts (Total: {self.score})"
        self.last_action_time = time.time()

        # Check bonus conditions
        score_mod = self.score % 1000
        if score_mod == 200 or score_mod == 500:
            if self.misses == 0:
                # CHANCE TIME!
                self.chance_time = True
                self.chance_time_end = time.time() + random.randint(50, 70)
                self.last_action = "★ CHANCE TIME ACTIVATED! Double points!"
            else:
                # Clear misses
                old_misses = self.misses
                self.misses = 0
                self.last_action = f"✓ Bonus! Cleared {old_misses} misses!"

    def miss_ball(self, ball):
        """Handle missed ball"""
        self.misses += 1
        self.consecutive_hits = 0

        sender_name = "Lucy's" if ball.sender == BallSender.LUCY else "Charlie's"
        self.add_message("MISS!", self.snoopy_x - 2, self.position_rows[ball.y] - 2)
        self.last_action = f"X MISSED {sender_name} ball! (Total misses: {self.misses}/5)"
        self.last_action_time = time.time()

    def add_message(self, text, x, y):
        """Add a temporary message to display"""
        self.messages.append(Message(text, x, y, 20))

    def update_messages(self):
        """Update temporary messages"""
        for msg in self.messages[:]:
            msg.lifetime -= 1
            if msg.lifetime <= 0:
                self.messages.remove(msg)

    def update_chance_time(self):
        """Update chance time status"""
        if self.chance_time and time.time() > self.chance_time_end:
            self.chance_time = False
            self.last_action = "Chance Time ended!"
            self.last_action_time = time.time()

    def handle_input(self):
        """Process player input"""
        key = self.input_handler.get_key()

        if key:
            # Movement keys
            if key in ['w', 'W', 'i', 'I']:
                if self.snoopy_position == Position.MIDDLE:
                    self.snoopy_position = Position.TOP
                elif self.snoopy_position == Position.BOTTOM:
                    self.snoopy_position = Position.MIDDLE

            elif key in ['s', 'S', 'k', 'K']:
                if self.snoopy_position == Position.TOP:
                    self.snoopy_position = Position.MIDDLE
                elif self.snoopy_position == Position.MIDDLE:
                    self.snoopy_position = Position.BOTTOM

            # Hit
            elif key == ' ':
                self.space_pressed = True
                self.space_indicator = 8

            # Quit
            elif key in ['q', 'Q']:
                self.running = False

            # Restart
            elif key in ['r', 'R'] and self.game_over:
                self.reset_game()

        # Update space indicator
        if self.space_indicator > 0:
            self.space_indicator -= 1

    def reset_game(self):
        """Reset game to initial state"""
        self.snoopy_position = Position.MIDDLE
        self.score = 0
        self.misses = 0
        self.consecutive_hits = 0
        self.game_over = False
        self.chance_time = False
        self.chance_time_end = 0
        self.balls = []
        self.messages = []
        self.last_ball_time = time.time()
        self.last_action = "Game restarted! Good luck!"
        self.last_action_time = time.time()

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
        status = "  [★ CHANCE TIME!]" if self.chance_time else ""
        display.append(f"  Score: {self.score:04d}  |  Misses: {self.misses}/5  |  High Score: {self.high_score:04d}{status}")

        # Last action display
        if time.time() - self.last_action_time < 3:
            display.append(f"  {self.last_action}")
        else:
            display.append(f"  Hit Streak: {self.consecutive_hits}")

        display.append("-" * 70)

        # Court
        court = []
        for row in range(self.court_height):
            line = [' '] * self.court_width

            # Hit zone indicators
            snoopy_row = self.position_rows[self.snoopy_position]
            if row == snoopy_row:
                line[self.hit_zone_start - 1] = '['
                line[self.hit_zone_end + 1] = ']'

            # Net
            if row % 2 == 0:
                line[self.net_x] = '|'

            # Charlie and Lucy
            if row == 8:
                line[2:9] = list("Charlie")
            elif row == 12:
                line[2:6] = list("Lucy")

            # Snoopy (dog sprite)
            sprite = self.snoopy_hitting if self.space_indicator > 0 else self.snoopy_normal
            if abs(row - snoopy_row) <= 1:
                sprite_line = row - (snoopy_row - 1)
                if 0 <= sprite_line < len(sprite):
                    snoopy_chars = list(sprite[sprite_line])
                    start_pos = self.snoopy_x - 1
                    for i, char in enumerate(snoopy_chars):
                        if start_pos + i < len(line):
                            line[start_pos + i] = char

            # Balls
            for ball in self.balls:
                if ball.active:
                    ball_row = self.position_rows[ball.y]
                    if row == ball_row:
                        ball_x = int(ball.x)
                        if 0 <= ball_x < self.court_width:
                            if ball.returning:
                                line[ball_x] = '<'
                            elif ball.sender == BallSender.LUCY:
                                line[ball_x] = 'O'
                            else:
                                line[ball_x] = 'o'

            # Messages
            for msg in self.messages:
                if row == msg.y and 0 <= msg.x < self.court_width - len(msg.text):
                    for i, char in enumerate(msg.text):
                        if msg.x + i < self.court_width:
                            line[msg.x + i] = char

            court.append('  |' + ''.join(line) + '|')

        display.extend(court)

        # Footer
        display.append("-" * 70)
        display.append("  Controls: W/I = Up  |  S/K = Down  |  SPACE = Hit  |  Q = Quit")
        display.append("  Hit Zone: [ ]  - Press SPACE when ball is INSIDE brackets!")

        if self.game_over:
            display.append("")
            display.append("                        GAME OVER!")
            display.append(f"                     Final Score: {self.score}")
            display.append("                    Press R to restart")
        else:
            display.append("  Charlie (o) = 2pts  |  Lucy (O) = 3pts, 2x speed")
            display.append("  Bonus at 200/500: Clear misses or activate CHANCE TIME!")

        # Print
        print('\n'.join(display))

    def check_game_over(self):
        """Check if game is over"""
        if self.misses >= 5:
            self.game_over = True
            if self.score > self.high_score:
                self.high_score = self.score
            self.last_action = f"Game Over! Final Score: {self.score}"
            self.last_action_time = time.time()

    def cleanup(self):
        """Clean up resources and restore terminal"""
        self.input_handler.stop()
        time.sleep(0.1)  # Give thread time to cleanup
        self.clear_screen()

        # Ensure terminal is properly restored
        if sys.platform != 'win32':
            # Reset terminal to sane state
            os.system('stty sane')

    def run(self):
        """Main game loop"""
        try:
            while self.running:
                if not self.game_over:
                    self.handle_input()
                    self.spawn_ball()
                    self.update_balls()
                    self.update_messages()
                    self.update_chance_time()
                    self.check_game_over()
                else:
                    self.handle_input()

                self.render()
                time.sleep(self.game_speed)

        except KeyboardInterrupt:
            pass
        finally:
            self.cleanup()
            print("\nThanks for playing Snoopy Tennis!")
            print("Terminal restored successfully.\n")

def main():
    """Entry point"""
    print("Loading Snoopy Tennis - Cross-Platform Edition")
    print("Based on the 1982 Nintendo Game & Watch game")
    print("\n" + "="*60)
    print("HOW TO PLAY - TIMING IS EVERYTHING!")
    print("="*60)

    print("\nGAMEPLAY:")
    print("1. Balls come from Charlie (o) and Lucy (O)")
    print("2. Watch for the HIT ZONE marked by [ brackets ]")
    print("3. Press SPACE when the ball is INSIDE the brackets")
    print("4. Match Snoopy's position with the ball's height")

    print("\nHIT ZONE TIMING:")
    print("  Too Early: Ball hasn't reached the [ ] zone = MISS")
    print("  Perfect:   Ball is inside the [ ] zone = HIT!")
    print("  Too Late:  Ball passed the [ ] zone = MISS")

    print("\nSNOOPY INDICATORS:")
    print("  Normal:  .-.      Hitting:  .=.")
    print("          (_*>              (o*>= ")
    print("           ^^                ^^")

    print("\nCONTROLS:")
    print("  W or I = Move UP")
    print("  S or K = Move DOWN")
    print("  SPACE  = Hit (when ball is in [ ] zone)")
    print("  Q      = Quit")
    print("  R      = Restart (when game over)")

    print("\nSCORING:")
    print("  Charlie's balls: 2 points (5 in CHANCE TIME)")
    print("  Lucy's balls: 3 points, 2x speed (6 in CHANCE TIME)")
    print("  200/500 points: Clear misses or activate CHANCE TIME")

    print("\n" + "="*60)

    # Platform info
    if sys.platform == 'win32':
        print("Platform: Windows")
    else:
        print("Platform: macOS/Linux")

    print("\nPress ENTER to start...")
    input()

    game = SnoopyTennis()
    game.run()

if __name__ == "__main__":
    main()