# Architecture

## Modules and Responsibilities

### src/types/
Pure type definitions for the chess game. No logic, only data structures.

- `__init__.py`: Exports all types
- `board.py`: `Square`, `Piece`, `Color`, `Board` - board representation
- `move.py`: `Move`, `MoveType`, `CastlingSide`, `PromotionPiece` - move representations
- `position.py`: `Position`, `File`, `Rank` - coordinate types

### src/config/
Constants and settings for the game.

- `__init__.py`: Configuration constants
- `pieces.py`: Unicode piece symbols
- `board.py`: Board dimensions and initial layout

### src/utils/
Pure helper functions, no domain logic, no internal imports.

- `__init__.py`: Utility exports
- `notation.py`: Parse/describe chess notation (e.g., "Ke8")
- `board.py`: Board rendering utilities

### src/repo/
Data access layer - board state persistence.

- `__init__.py`: Repository exports
- `board.py`: `BoardRepository` - load/save board state

### src/providers/
Cross-cutting concerns.

- `__init__.py`: Provider exports
- `move_validator.py`: `MoveValidator` - validates moves against rules
- `check_detector.py`: `CheckDetector` - checks for check/checkmate

### src/service/
Business logic layer.

- `__init__.py`: Service exports
- `game.py`: `ChessGame` - main game state and move application
- `move_parser.py`: `MoveParser` - parse input notation to move objects

### src/runtime/
App lifecycle, orchestration, wiring.

- `__init__.py`: Runtime exports
- `game_loop.py`: `GameLoop` - main game loop

### src/ui/
User-facing surfaces.

- `__init__.py`: UI exports
- `cli.py`: `CLI` - terminal interface for input/output

### lint.py
Repository root linter that enforces:
- Every source file lives in a layer directory
- Imports respect the forward dependency chain
- No file exceeds 300 lines
- Uses Python ast for validation

## Dependencies

Forward chain: `types → config → repo → service → runtime → ui`

`providers` is cross-cutting, can import from `types`, `config`, `utils`, `providers`.

`utils` is leaf, only imports from `utils`.
