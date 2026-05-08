# Chess Types - Board

"""Board-related types for the chess game."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class Color(Enum):
    """Piece color."""
    WHITE = "white"
    BLACK = "black"

    def __str__(self) -> str:
        return self.value

    def opposite(self) -> "Color":
        """Return the opposite color."""
        return Color.BLACK if self == Color.WHITE else Color.WHITE


class PieceType(Enum):
    """Piece type."""
    PAWN = "pawn"
    KNIGHT = "knight"
    BISHOP = "bishop"
    ROOK = "rook"
    QUEEN = "queen"
    KING = "king"

    def __str__(self) -> str:
        return self.value

    def symbol(self, color: Color) -> str:
        """Return the Unicode symbol for this piece."""
        symbols = {
            Color.WHITE: {
                PieceType.PAWN: "♙",
                PieceType.KNIGHT: "♘",
                PieceType.BISHOP: "♗",
                PieceType.ROOK: "♖",
                PieceType.QUEEN: "♕",
                PieceType.KING: "♔",
            },
            Color.BLACK: {
                PieceType.PAWN: "♟",
                PieceType.KNIGHT: "♞",
                PieceType.BISHOP: "♝",
                PieceType.ROOK: "♜",
                PieceType.QUEEN: "♛",
                PieceType.KING: "♚",
            },
        }
        return symbols[color][self]


@dataclass(frozen=True)
class Piece:
    """A chess piece with type and color."""
    piece_type: PieceType
    color: Color

    def __str__(self) -> str:
        return f"{self.color} {self.piece_type}"


@dataclass(frozen=True)
class Square:
    """A square on the chessboard."""
    file: int  # 0-7 (a-h)
    rank: int  # 0-7 (1-8)

    def __str__(self) -> str:
        file_char = chr(ord('a') + self.file)
        rank_char = str(self.rank + 1)
        return f"{file_char}{rank_char}"

    @classmethod
    def from_str(cls, s: str) -> "Square":
        """Parse a square from string notation like 'e4'."""
        if len(s) != 2:
            raise ValueError(f"Invalid square: {s}")
        file_char = s[0].lower()
        rank_char = s[1]
        if file_char not in 'abcdefgh':
            raise ValueError(f"Invalid file: {file_char}")
        if rank_char not in '12345678':
            raise ValueError(f"Invalid rank: {rank_char}")
        return cls(ord(file_char) - ord('a'), int(rank_char) - 1)

    def to_algebraic(self) -> str:
        """Convert to algebraic notation like 'e4'."""
        file_char = chr(ord('a') + self.file)
        rank_char = str(self.rank + 1)
        return f"{file_char}{rank_char}"


@dataclass
class BoardState:
    """State of the chess board."""
    # 8x8 board, rank 0 is rank 1 (white's back rank)
    pieces: list[Optional[Piece]]  # 64 squares

    def __post_init__(self) -> None:
        if len(self.pieces) != 64:
            raise ValueError("Board must have 64 squares")

    def get(self, square: Square) -> Optional[Piece]:
        """Get piece at square."""
        idx = square.rank * 8 + square.file
        return self.pieces[idx]

    def set(self, square: Square, piece: Optional[Piece]) -> None:
        """Set piece at square."""
        idx = square.rank * 8 + square.file
        self.pieces[idx] = piece

    def remove(self, square: Square) -> None:
        """Remove piece at square."""
        self.set(square, None)

    def copy(self) -> "BoardState":
        """Create a deep copy of the board."""
        return BoardState(pieces=self.pieces.copy())
