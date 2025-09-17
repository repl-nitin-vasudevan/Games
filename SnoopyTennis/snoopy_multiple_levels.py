#!/usr/bin/env python3
"""
Snoopy Tennis - 3-Level Game Version
Complete with level progression, increasing difficulty, and win condition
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

class GameState(Enum):
    PLAYING = "playing"
    LEVEL_TRANSITION = "level_transition"
    GAME_OVER = "game_over"
    GAME_WON = "game_won"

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

        if sys.platform != 'win32':
            self.fd = sys.stdin.fileno()
            self.old_settings = termios.tcgetattr(self.fd)
            atexit.register(self.cleanup)

        self.thread = threading.Thread(target=self._input_loop, daemon=True)
        self.thread.start()

    def _input_loop(self):
        """Input loop for both platforms"""
        if sys.platform == 'win32':
            while self.running:
                if msvcrt.kbhit():
                    key = msvcrt.getch()
                    try:
                        self.last_key = key.decode('utf-8')
                    except:
                        self.last_key = None
                time.sleep(0.01)
        else:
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

        # Level system
        self.current_level = 1
        self.max_level = 3
        self.points_per_level = 100
        self.max_misses = 10  # Changed from 5 to 10

        # Speed multipliers per level
        self.level_speed_multipliers = {
            1: 1.0,   # Normal speed
            2: 1.3,   # 30% faster
            3: 1.6    # 60% faster
        }

        # Player state
        self.snoopy_position = Position.MIDDLE
        self.level_score = 0  # Score for current level
        self.total_score = 0  # Total score across all levels
        self.misses = 0
        self.high_score = 0
        self.consecutive_hits = 0

        # Game state
        self.running = True
        self.game_state = GameState.PLAYING
        self.chance_time = False
        self.chance_time_end = 0
        self.last_ball_time = time.time()
        self.game_speed = 0.05

        # Level transition
        self.transition_message = ""
        self.transition_start_time = 0
        self.transition_duration = 3  # seconds

        # Balls and effects
        self.balls = []
        self.messages = []
        self.last_action = ""
        self.last_action_time = 0

        # Input
        self.input_handler = InputHandler()
        self.space_pressed = False
        self.space_indicator = 0

        # Snoopy dog sprites
        self.snoopy_normal = [
            " .-.",
            "(_*>",
            " ^^"
        ]

        self.snoopy_hitting = [
            " .=.",
            "(o*>=",
            " ^^"
        ]

    def clear_screen(self):
        """Clear terminal screen"""
        if sys.platform == 'win32':
            os.system('cls')
        else:
            print('\033[2J\033[H', end='')

    def get_current_speed_multiplier(self):
        """Get speed multiplier for current level"""
        return self.level_speed_multipliers[self.current_level]

    def spawn_ball(self):
        """Spawn new tennis ball with level-based speed"""
        if self.game_state != GameState.PLAYING:
            return

        current_time = time.time()

        # Control spawn rate (gets faster with score and level)
        min_delay = 2.0 - (self.level_score / 100) * 0.3 - (self.current_level - 1) * 0.2
        min_delay = max(0.6, min_delay)

        if current_time - self.last_ball_time < min_delay:
            return

        # Lucy appears more with higher score and level
        lucy_chance = min(0.5, 0.1 + (self.level_score / 500) + (self.current_level - 1) * 0.1)
        sender = BallSender.LUCY if random.random() < lucy_chance else BallSender.CHARLIE

        # Random position
        position = random.choice(list(Position))

        # Ball speed with level multiplier
        speed_mult = self.get_current_speed_multiplier()
        base_speed = (0.8 if sender == BallSender.CHARLIE else 1.6) * speed_mult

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
        if self.game_state != GameState.PLAYING:
            return

        hit_registered = False

        for ball in self.balls[:]:
            if not ball.active:
                continue

            # Move ball
            if ball.returning:
                ball.x -= ball.speed * 2
                if ball.x < 0:
                    ball.active = False
                    self.balls.remove(ball)
            else:
                ball.x += ball.speed

                # Check if ball is in hit zone
                if self.hit_zone_start <= ball.x <= self.hit_zone_end:
                    if ball.y == self.snoopy_position and self.space_pressed and not hit_registered:
                        self.hit_ball(ball)
                        ball.returning = True
                        hit_registered = True

                # Check if ball passed the hit zone (miss)
                elif ball.x > self.hit_zone_end + 1:
                    self.miss_ball(ball)
                    ball.active = False
                    self.balls.remove(ball)

        if self.space_pressed:
            self.space_pressed = False

    def hit_ball(self, ball):
        """Handle successful hit"""
        # Calculate points
        if self.chance_time:
            points = 6 if ball.sender == BallSender.LUCY else 5
        else:
            points = 3 if ball.sender == BallSender.LUCY else 2

        self.level_score += points
        self.total_score += points
        self.consecutive_hits += 1

        # Add success message
        sender_name = "Lucy's" if ball.sender == BallSender.LUCY else "Charlie's"
        self.add_message(f"HIT! +{points}", self.snoopy_x - 2, self.position_rows[ball.y] - 2)
        self.last_action = f"✓ HIT {sender_name} ball! +{points} pts (Level Score: {self.level_score}/{self.points_per_level})"
        self.last_action_time = time.time()

        # Check for level completion
        if self.level_score >= self.points_per_level:
            self.complete_level()

        # Check bonus conditions (modified for level-based scoring)
        score_mod = self.level_score % 50  # Bonus every 50 points in level
        if score_mod == 0 and self.level_score > 0:
            if self.misses == 0:
                self.chance_time = True
                self.chance_time_end = time.time() + random.randint(30, 50)
                self.last_action = "★ CHANCE TIME ACTIVATED! Double points!"
            else:
                old_misses = self.misses
                self.misses = max(0, self.misses - 2)  # Clear 2 misses
                self.last_action = f"✓ Bonus! Cleared 2 misses!"

    def miss_ball(self, ball):
        """Handle missed ball"""
        self.misses += 1
        self.consecutive_hits = 0

        sender_name = "Lucy's" if ball.sender == BallSender.LUCY else "Charlie's"
        self.add_message("MISS!", self.snoopy_x - 2, self.position_rows[ball.y] - 2)
        self.last_action = f"X MISSED {sender_name} ball! (Misses: {self.misses}/{self.max_misses})"
        self.last_action_time = time.time()

    def complete_level(self):
        """Handle level completion"""
        if self.current_level >= self.max_level:
            # Game won!
            self.game_state = GameState.GAME_WON
            self.transition_message = f"🏆 CONGRATULATIONS! YOU WON! 🏆\nFinal Score: {self.total_score}"
            if self.total_score > self.high_score:
                self.high_score = self.total_score
        else:
            # Move to next level
            self.current_level += 1
            self.game_state = GameState.LEVEL_TRANSITION
            self.transition_message = f"LEVEL {self.current_level - 1} COMPLETE!\n\nMoving to LEVEL {self.current_level}\nDifficulty Increased!\nBalls will be {int((self.get_current_speed_multiplier() - 1) * 100)}% faster!"
            self.transition_start_time = time.time()

            # Reset for new level
            self.level_score = 0
            self.misses = 0
            self.balls = []
            self.chance_time = False
            self.consecutive_hits = 0

    def update_level_transition(self):
        """Handle level transition timing"""
        if self.game_state == GameState.LEVEL_TRANSITION:
            if time.time() - self.transition_start_time > self.transition_duration:
                self.game_state = GameState.PLAYING
                self.last_action = f"Level {self.current_level} Started! Reach {self.points_per_level} points!"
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
            # Only allow movement and hitting during gameplay
            if self.game_state == GameState.PLAYING:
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

            # Quit (always available)
            if key in ['q', 'Q']:
                self.running = False

            # Restart (when game over or won)
            elif key in ['r', 'R'] and self.game_state in [GameState.GAME_OVER, GameState.GAME_WON]:
                self.reset_game()

        # Update space indicator
        if self.space_indicator > 0:
            self.space_indicator -= 1

    def reset_game(self):
        """Reset entire game to initial state"""
        self.current_level = 1
        self.snoopy_position = Position.MIDDLE
        self.level_score = 0
        self.total_score = 0
        self.misses = 0
        self.consecutive_hits = 0
        self.game_state = GameState.PLAYING
        self.chance_time = False
        self.chance_time_end = 0
        self.balls = []
        self.messages = []
        self.last_ball_time = time.time()
        self.last_action = f"New game started! Reach {self.points_per_level} points to advance!"
        self.last_action_time = time.time()

    def render(self):
        """Render game display"""
        self.clear_screen()

        # Build display
        display = []

        # Header
        display.append("=" * 70)
        display.append("                 SNOOPY TENNIS - 3 LEVEL CHALLENGE")
        display.append("=" * 70)

        # Level and Score
        status = "  [★ CHANCE TIME!]" if self.chance_time else ""
        display.append(f"  LEVEL: {self.current_level}/3  |  Level Score: {self.level_score}/{self.points_per_level}  |  Total: {self.total_score}{status}")
        display.append(f"  Misses: {self.misses}/{self.max_misses}  |  High Score: {self.high_score}  |  Speed: {int(self.get_current_speed_multiplier() * 100)}%")

        # Last action display
        if time.time() - self.last_action_time < 3:
            display.append(f"  {self.last_action}")
        else:
            display.append(f"  Hit Streak: {self.consecutive_hits}")

        display.append("-" * 70)

        # Show transition screen if in transition
        if self.game_state == GameState.LEVEL_TRANSITION:
            # Show level transition message
            display.append("")
            display.append("")
            for line in self.transition_message.split('\n'):
                display.append(f"                {line}")
            display.append("")
            display.append(f"           Starting in {int(self.transition_duration - (time.time() - self.transition_start_time) + 1)}...")

        elif self.game_state == GameState.GAME_WON:
            # Show win screen
            display.append("")
            display.append("")
            for line in self.transition_message.split('\n'):
                display.append(f"                {line}")
            display.append("")
            display.append("                    Press R to play again!")

        else:
            # Normal game court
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

                # Charlie and Lucy with level indicator
                if row == 8:
                    charlie_text = f"Charlie L{self.current_level}"
                    line[2:2+len(charlie_text)] = list(charlie_text)
                elif row == 12:
                    lucy_text = f"Lucy L{self.current_level}"
                    line[2:2+len(lucy_text)] = list(lucy_text)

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

        if self.game_state == GameState.GAME_OVER:
            display.append("")
            display.append("                        GAME OVER!")
            display.append(f"                  Final Score: {self.total_score}")
            display.append("                    Press R to restart")
        elif self.game_state == GameState.PLAYING:
            display.append("  Hit Zone: [ ]  - Press SPACE when ball is INSIDE brackets!")
            display.append(f"  Level {self.current_level}: Charlie (o) = 2pts  |  Lucy (O) = 3pts, {int((self.get_current_speed_multiplier() - 1) * 100)}% faster")
            display.append(f"  Goal: Score {self.points_per_level} points to advance  |  Win: Complete all 3 levels!")

        # Print
        print('\n'.join(display))

    def check_game_over(self):
        """Check if game is over"""
        if self.misses >= self.max_misses and self.game_state == GameState.PLAYING:
            self.game_state = GameState.GAME_OVER
            if self.total_score > self.high_score:
                self.high_score = self.total_score
            self.last_action = f"Game Over! Total Score: {self.total_score}"
            self.last_action_time = time.time()

    def cleanup(self):
        """Clean up resources and restore terminal"""
        self.input_handler.stop()
        time.sleep(0.1)
        self.clear_screen()

        if sys.platform != 'win32':
            os.system('stty sane')

    def run(self):
        """Main game loop"""
        try:
            while self.running:
                if self.game_state == GameState.PLAYING:
                    self.handle_input()
                    self.spawn_ball()
                    self.update_balls()
                    self.update_messages()
                    self.update_chance_time()
                    self.check_game_over()
                elif self.game_state == GameState.LEVEL_TRANSITION:
                    self.update_level_transition()
                else:
                    self.handle_input()

                self.render()
                time.sleep(self.game_speed)

        except KeyboardInterrupt:
            pass
        finally:
            self.cleanup()
            print("\nThanks for playing Snoopy Tennis - 3 Level Challenge!")
            print("Terminal restored successfully.\n")

def main():
    """Entry point"""
    print("Loading Snoopy Tennis - 3 LEVEL CHALLENGE")
    print("Based on the 1982 Nintendo Game & Watch game")
    print("\n" + "="*60)
    print("GAME RULES - 3 LEVEL PROGRESSION!")
    print("="*60)

    print("\n🎮 LEVEL SYSTEM:")
    print("  • 3 Levels Total - Complete all to WIN!")
    print("  • Score 100 points to advance to next level")
    print("  • Score resets to 0 at each new level")
    print("  • Max misses increased to 10 (was 5)")

    print("\n⚡ DIFFICULTY PROGRESSION:")
    print("  • Level 1: Normal speed (100%)")
    print("  • Level 2: 30% faster balls")
    print("  • Level 3: 60% faster balls")
    print("  • Lucy appears more often in higher levels")

    print("\n🏆 WIN CONDITION:")
    print("  • Complete Level 3 with 100 points to WIN!")
    print("  • Total score tracked across all levels")
    print("  • Try to beat your high score!")

    print("\n🎯 GAMEPLAY:")
    print("  • Watch for the HIT ZONE marked by [ brackets ]")
    print("  • Press SPACE when ball is INSIDE brackets")
    print("  • Match Snoopy's height with the ball")

    print("\n🐕 SNOOPY:")
    print("  Normal:  .-.      Hitting:  .=.")
    print("          (_*>              (o*>=")
    print("           ^^                ^^")

    print("\n⌨️  CONTROLS:")
    print("  W or I = Move UP")
    print("  S or K = Move DOWN")
    print("  SPACE  = Hit the ball")
    print("  Q      = Quit")
    print("  R      = Restart (when game over)")

    print("\n" + "="*60)

    # Platform info
    if sys.platform == 'win32':
        print("Platform: Windows")
    else:
        print("Platform: macOS/Linux")

    print("\nPress ENTER to start the 3-Level Challenge...")
    input()

    game = SnoopyTennis()
    game.run()

if __name__ == "__main__":
    main()