#!/usr/bin/env python3
"""Test script to debug keyboard input"""

import sys
import termios
import tty
import select

def get_key():
    """Get keyboard input and show what's being received"""
    old_settings = termios.tcgetattr(sys.stdin)
    try:
        tty.setraw(sys.stdin.fileno())
        print("Press any key (q to quit):")

        while True:
            if select.select([sys.stdin], [], [], 0)[0]:
                key = sys.stdin.read(1)

                # Read additional bytes for escape sequences
                additional = ""
                while select.select([sys.stdin], [], [], 0.01)[0]:
                    additional += sys.stdin.read(1)

                full_key = key + additional

                # Print the key in different formats
                print(f"\nKey pressed:")
                print(f"  Raw: {repr(full_key)}")
                print(f"  Hex: {' '.join(f'{ord(c):02x}' for c in full_key)}")
                print(f"  Chars: {[c for c in full_key]}")

                if key == 'q':
                    break

    finally:
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)
        print("\nDone!")

if __name__ == "__main__":
    print("Key tester - Press arrow keys to see their codes")
    get_key()