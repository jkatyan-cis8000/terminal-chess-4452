# Chess Types - Position

"""Position-related types for the chess game."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Position:
    """A position on the board."""
    file: str  # 'a'-'h'
    rank: int  # 1-8

    def __post_init__(self) -> None:
        if self.file not in 'abcdefgh':
            raise ValueError(f"Invalid file: {self.file}")
        if not 1 <= self.rank <= 8:
            raise ValueError(f"Invalid rank: {self.rank}")
