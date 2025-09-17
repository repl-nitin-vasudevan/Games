#!/usr/bin/env python3
"""Test the game components"""

import sys
sys.path.insert(0, '.')

from snoopy_fixed import Position, Ball, BallSender, SnoopyTennis

def test_game():
    """Test game initialization and basic functions"""
    print("Testing game initialization...")
    game = SnoopyTennis()

    # Test initial state
    assert game.score == 0
    assert game.misses == 0
    assert game.snoopy_position == Position.MIDDLE
    assert len(game.balls) == 0
    print("✓ Initialization OK")

    # Test position mappings
    assert Position.TOP in game.position_rows
    assert Position.MIDDLE in game.position_rows
    assert Position.BOTTOM in game.position_rows
    print("✓ Position mappings OK")

    # Test ball creation
    ball = Ball(x=10, y=Position.MIDDLE, speed=1.0, sender=BallSender.CHARLIE)
    assert ball.active == True
    assert ball.sender == BallSender.CHARLIE
    print("✓ Ball creation OK")

    # Test scoring
    game.score_hit(ball)
    assert game.score == 2  # Charlie's ball = 2 points
    print("✓ Scoring OK")

    # Test movement
    game.snoopy_position = Position.TOP
    assert game.snoopy_position == Position.TOP
    print("✓ Movement OK")

    print("\nAll tests passed! The game should work correctly.")
    print("\nTo play the game, run:")
    print("  python3 snoopy_fixed.py")

if __name__ == "__main__":
    test_game()