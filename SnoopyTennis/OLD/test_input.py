#!/usr/bin/env python3
"""Comprehensive input testing for macOS"""

import sys
import termios
import tty
import select
import time

def test_input_method_1():
    """Test basic input method"""
    print("\n=== METHOD 1: Basic tty.setraw ===")
    print("Press keys to test (press 'x' to exit this test):")

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:
        tty.setraw(fd)
        while True:
            if select.select([sys.stdin], [], [], 0.1)[0]:
                char = sys.stdin.read(1)
                print(f"\r  Received: {repr(char)} (hex: {char.encode().hex()})          ")
                if char == 'x':
                    break
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        print("\nTest 1 complete.\n")

def test_input_method_2():
    """Test with reading multiple bytes for escape sequences"""
    print("\n=== METHOD 2: Multi-byte reading for arrows ===")
    print("Press arrow keys, space, q, r (press 'x' to exit):")

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:
        tty.setraw(fd)
        while True:
            if select.select([sys.stdin], [], [], 0.1)[0]:
                char = sys.stdin.read(1)
                full_input = char

                # If ESC, read more
                if char == '\x1b':
                    time.sleep(0.01)  # Small delay
                    while select.select([sys.stdin], [], [], 0.01)[0]:
                        full_input += sys.stdin.read(1)

                # Interpret
                if full_input == '\x1b[A':
                    print("\r  UP ARROW detected!                    ")
                elif full_input == '\x1b[B':
                    print("\r  DOWN ARROW detected!                  ")
                elif full_input == ' ':
                    print("\r  SPACE detected!                       ")
                elif full_input.lower() == 'q':
                    print("\r  Q detected! (quit)                    ")
                elif full_input.lower() == 'r':
                    print("\r  R detected! (restart)                 ")
                elif full_input == 'x':
                    break
                else:
                    print(f"\r  Unknown: {repr(full_input)} ({full_input.encode().hex()})    ")

                if full_input.lower() == 'x':
                    break
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        print("\nTest 2 complete.\n")

def test_input_method_3():
    """Test with cbreak mode (less invasive)"""
    print("\n=== METHOD 3: Using tty.setcbreak ===")
    print("Press keys to test (Ctrl+C to exit):")

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)

    try:
        tty.setcbreak(fd)
        while True:
            char = sys.stdin.read(1)

            if char == '\x1b':
                # Read escape sequence
                seq = char
                if sys.stdin in select.select([sys.stdin], [], [], 0.01)[0]:
                    seq += sys.stdin.read(1)
                    if sys.stdin in select.select([sys.stdin], [], [], 0.01)[0]:
                        seq += sys.stdin.read(1)

                if seq == '\x1b[A':
                    print("UP ARROW pressed!")
                elif seq == '\x1b[B':
                    print("DOWN ARROW pressed!")
                else:
                    print(f"Escape sequence: {repr(seq)}")
            elif char == ' ':
                print("SPACE pressed!")
            elif char.lower() == 'q':
                print("Q pressed! (would quit)")
            elif char.lower() == 'r':
                print("R pressed! (would restart)")
            elif char == '\x03':  # Ctrl+C
                break
            else:
                print(f"Key: {repr(char)} (hex: {char.encode().hex()})")

    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)
        print("\nTest 3 complete.\n")

def main():
    print("macOS Input Testing Tool")
    print("=" * 40)
    print("This will test different input methods.")
    print("We'll find which one works on your system.\n")

    # Run tests
    test_input_method_1()
    test_input_method_2()
    test_input_method_3()

    print("\nAll tests complete!")
    print("Based on the results above, we can fix the game input.")

if __name__ == "__main__":
    main()