# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project: Snake and Ladders Game

Complete Snake and Ladders game implementation with two fully functional versions - one with pure ASCII graphics and one with perfect grid alignment.

## Development Setup

Requirements: Python 3 (no external dependencies)

## Running the Game

Two production-ready versions available:

```bash
# ASCII Modern version - Pure ASCII with modern design and animations
python3 snakes_and_ladders_ascii_modern.py

# Perfect Grid version - Uniform cells with perfect alignment
python3 snakes_and_ladders_perfect.py
```

## Version Details

### ASCII Modern Version (`snakes_and_ladders_ascii_modern.py`)

**Features:**
- Pure ASCII characters only (no Unicode)
- 3D board effect with shadow characters (`:`, `.`, `'`)
- 11-character wide cells to accommodate multiple players
- Color gradients using ANSI escape sequences
- ASCII art title screen
- Animated dice with ASCII box art
- Support for multiple players on same cell: `[@#$%]`

**Visual Elements:**
- Snakes: `SA-99` (head) → `vA-54` (tail with down arrow)
- Ladders: `L1-02` (bottom) → `^1-38` (top with up arrow)
- Players: `@`, `#`, `$`, `%` displayed in brackets
- Winning square: `*=100=*`

**Board Layout:**
```
  +-----------+-----------+-----------+-----------+
  | SA-99[@#] |    98     | SB-95     |    94     |
  +-----------+-----------+-----------+-----------+
  | L6-28[$%] |    27     |    26     |    25     |
  +-----------+-----------+-----------+-----------+
```

### Perfect Grid Version (`snakes_and_ladders_perfect.py`)

**Features:**
- Perfectly aligned grid with uniform cell sizes
- Gray/black background for all cells for visibility
- Color-coded special squares (red for snakes, green for ladders)
- Clean borders with consistent box-drawing characters
- Proper ANSI code handling for alignment
- Fixed-height panels for consistent display

**Visual Elements:**
- Normal squares: Gray background with white text
- Snake heads: Black background with colored ID
- Ladder bottoms: Black background with colored ID
- All grids use consistent `┌─┬─┐`, `├─┼─┤`, `└─┴─┘` characters

**Board Layout:**
```
┌────────┬────────┬────────┬────────┐
│  100   │  99    │ SA-98  │  97    │
├────────┼────────┼────────┼────────┤
│  81    │  82    │  83    │  84    │
└────────┴────────┴────────┴────────┘
```

## Game Rules Implementation

Both versions implement identical game rules:

1. **Board Setup**: 100 squares in 10x10 grid, snake pattern movement
2. **Players**: 1-4 players with distinct symbols and colors
3. **Dice**: Roll 1-6, with special handling for rolling 6
4. **Snakes**: Land on head → slide to tail
5. **Ladders**: Land on bottom → climb to top
6. **Winning**: Must roll exact number to reach square 100
7. **Special Rules**:
   - Rolling 6 grants extra turn (even if overshooting 100)
   - Overshooting 100 requires exact roll on future turns

## Key Implementation Details

### Turn Logic
- Roll 6 → Always get extra turn (even when overshooting 100)
- Overshoot 100 → Stay in place, turn passes unless rolled 6
- Exact roll to 100 → Win condition

### Multiple Players on Same Cell
- ASCII Modern: Shows all players `[@#$%]` in 11-char wide cells
- Perfect Grid: Shows player symbols with proper spacing

### Color System
- Each player has unique color (Cyan, Yellow, Magenta, Green)
- Each snake/ladder pair has unique color and ID for tracking

## Testing Checklist

1. **Multiplayer**: Test with 2-4 players on same cell
2. **Endgame**: Verify exact landing requirement for square 100
3. **Roll 6 Rule**: Confirm extra turn even when overshooting
4. **Snake/Ladder**: Test all connections work correctly
5. **Display**: Verify alignment remains consistent throughout game