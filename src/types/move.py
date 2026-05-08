# Chess Types - Move

"""Move-related types for the chess game."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional

from .board import Piece, PieceType, Square, Color


class MoveType(Enum):
    """Type of move."""
    NORMAL = "normal"
    CASTLING_KINGSIDE = "castling_kingside"
    CASTLING_QUEENSIDE = "castling_queenside"
    EN_PASSANT = "en_passant"
    PROMOTION = "promotion"


class CastlingSide(Enum):
    """Castling side."""
    KING = "kingside"
    QUEEN = "queenside"


class PromotionPiece(Enum):
    """Piece for pawn promotion."""
    QUEEN = "queen"
    ROOK = "rook"
    BISHOP = "bishop"
    KNIGHT = "knight"

    def to_piece_type(self) -> PieceType:
        """Convert to piece type."""
        mapping = {
            PromotionPiece.QUEEN: PieceType.QUEEN,
            PromotionPiece.ROOK: PieceType.ROOK,
            PromotionPiece.BISHOP: PieceType.BISHOP,
            PromotionPiece.KNIGHT: PieceType.KNIGHT,
        }
        return mapping[self]


@dataclass(frozen=True)
class Move:
    """A chess move."""
    from_square: Square
    to_square: Square
    move_type: MoveType
    captured_piece: Optional[Piece] = None  # for en passant and captures
    promotion_piece: Optional[PromotionPiece] = None  # for pawn promotion
    castling_side: Optional[CastlingSide] = None  # for castling

    def __str__(self) -> str:
        parts = [f"{self.from_square.to_algebraic()}{self.to_square.to_algebraic()}"]
        if self.move_type == MoveType.CASTLING_KINGSIDE:
            parts.append("O-O")
        elif self.move_type == MoveType.CASTLING_QUEENSIDE:
            parts.append("O-O-O")
        if self.promotion_piece:
            parts.append(f"={self.promotion_piece.value[0].upper()}")
        return " ".join(parts)


@dataclass
class MoveMetadata:
    """Additional metadata for a move."""
    is_check: bool = False
    is_checkmate: bool = False
    is_stalemate: bool = False
