# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

SnoopyTennis - ASCII-based recreation of the classic 1982 Nintendo Game & Watch game, implemented in Python.

## Game Versions

The repository contains two playable versions:

1. **snoopy_single_level.py** - Single level classic gameplay
   - Original Game & Watch experience
   - Score as many points as possible
   - 5 misses allowed before game over
   - CHANCE TIME bonus system at 200/500 points

2. **snoopy_multiple_levels.py** - 3-level progression challenge
   - 3 levels with increasing difficulty
   - Score 100 points to advance to next level
   - Speed increases: Level 1 (100%), Level 2 (130%), Level 3 (160%)
   - 10 misses allowed before game over
   - Win condition: Complete all 3 levels

## Running the Games

```bash
# Single level version
python3 snoopy_single_level.py

# Multiple levels version
python3 snoopy_multiple_levels.py
```

## Controls

- **W/I**: Move Snoopy up
- **S/K**: Move Snoopy down
- **SPACE**: Hit the ball (must be pressed when ball is in hit zone)
- **Q**: Quit game
- **R**: Restart (when game over)

## Technical Details

- Cross-platform compatibility (Windows, macOS, Linux)
- Thread-based input handling for smooth gameplay
- Proper terminal restoration on exit
- ASCII art representation with dog-like Snoopy character
- Visual feedback for hits, misses, and game state

## Key Game Mechanics

- Hit zone indicated by [ ] brackets
- Charlie Brown's balls: 2 points, normal speed
- Lucy's balls: 3 points, double speed
- CHANCE TIME doubles point values when triggered
- Visual and text feedback for successful hits and misses