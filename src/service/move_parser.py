# Service - Move Parser

"""Move parser - converts notation to Move objects."""

import re
from typing import Optional

from src.types.board import PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece


class MoveParser:
    """Parses chess notation into Move objects."""
    
    def __init__(self):
        """Initialize the parser."""
        pass
    
    def parse(self, notation: str, current_turn: Color) -> Optional[Move]:
        """Parse chess notation into a move.
        
        Args:
            notation: Chess notation string (e.g., "e2e4", "Ke1g8")
            current_turn: Current player's color
        
        Returns:
            Move object if valid, None otherwise
        """
        notation = notation.strip()
        
        # Try standard algebraic notation first
        move = self._parse_standard_algebraic(notation, current_turn)
        if move:
            return move
        
        # Try long algebraic notation (e2e4)
        move = self._parse_long_algebraic(notation, current_turn)
        if move:
            return move
        
        return None
    
    def _parse_standard_algebraic(self, notation: str, current_turn: Color) -> Optional[Move]:
        """Parse standard algebraic notation (e.g., "Nf3", "O-O", "e8=Q")."""
        notation = notation.replace("+", "").replace("#", "")
        
        # Castling
        if notation in ("O-O", "0-0"):
            return self._create_castling_kingside(current_turn)
        if notation in ("O-O-O", "0-0-0"):
            return self._create_castling_queenside(current_turn)
        
        # Promotion
        if "=" in notation:
            return self._parse_promotion(notation, current_turn)
        
        # Piece moves
        if len(notation) >= 2:
            # Check for capture
            is_capture = "x" in notation
            
            # Find piece type
            piece_char = notation[0].upper()
            piece_type = self._parse_piece_type(piece_char)
            
            if piece_type:
                # Parse destination square
                dest_square = self._parse_square(notation[-2:])
                if dest_square:
                    return Move(
                        from_square=Square(0, 0),  # Will be resolved by game
                        to_square=dest_square,
                        move_type=MoveType.NORMAL,
                        captured_piece=None,
                        promotion_piece=None,
                        castling_side=None
                    )
        
        return None
    
    def _parse_long_algebraic(self, notation: str, current_turn: Color) -> Optional[Move]:
        """Parse long algebraic notation (e.g., "e2e4", "e7e8q")."""
        # Must be 4 or 5 characters
        if len(notation) not in (4, 5):
            return None
        
        # Parse source and destination squares
        from_square = self._parse_square(notation[0:2])
        to_square = self._parse_square(notation[2:4])
        
        if not from_square or not to_square:
            return None
        
        # Check for promotion
        promotion_piece = None
        move_type = MoveType.NORMAL
        
        if len(notation) == 5:
            promo_char = notation[4].lower()
            if promo_char in "qrbn":
                promotion_piece = {
                    'q': PromotionPiece.QUEEN,
                    'r': PromotionPiece.ROOK,
                    'b': PromotionPiece.BISHOP,
                    'n': PromotionPiece.KNIGHT
                }[promo_char]
                move_type = MoveType.PROMOTION
        
        return Move(
            from_square=from_square,
            to_square=to_square,
            move_type=move_type,
            captured_piece=None,
            promotion_piece=promotion_piece,
            castling_side=None
        )
    
    def _parse_piece_type(self, char: str) -> Optional[PieceType]:
        """Parse a piece character to PieceType."""
        char = char.upper()
        if char == 'N':
            return PieceType.KNIGHT
        if char == 'B':
            return PieceType.BISHOP
        if char == 'R':
            return PieceType.ROOK
        if char == 'Q':
            return PieceType.QUEEN
        if char == 'K':
            return PieceType.KING
        if char == 'P':
            return PieceType.PAWN
        return None
    
    def _parse_square(self, notation: str) -> Optional[Square]:
        """Parse algebraic notation to Square (e.g., "e2" -> Square(4, 1))."""
        if len(notation) != 2:
            return None
        
        file_char = notation[0].lower()
        rank_char = notation[1]
        
        if file_char not in 'abcdefgh':
            return None
        
        if rank_char not in '12345678':
            return None
        
        file = ord(file_char) - ord('a')
        rank = int(rank_char) - 1
        
        return Square(file, rank)
    
    def _create_castling_kingside(self, color: Color) -> Move:
        """Create a kingside castling move."""
        rank = 0 if color == Color.WHITE else 7
        return Move(
            from_square=Square(4, rank),
            to_square=Square(6, rank),
            move_type=MoveType.CASTLING_KINGSIDE,
            captured_piece=None,
            promotion_piece=None,
            castling_side="kingside"
        )
    
    def _create_castling_queenside(self, color: Color) -> Move:
        """Create a queenside castling move."""
        rank = 0 if color == Color.WHITE else 7
        return Move(
            from_square=Square(4, rank),
            to_square=Square(2, rank),
            move_type=MoveType.CASTLING_QUEENSIDE,
            captured_piece=None,
            promotion_piece=None,
            castling_side="queenside"
        )
    
    def _parse_promotion(self, notation: str, color: Color) -> Optional[Move]:
        """Parse promotion notation (e.g., "e8=Q")."""
        parts = notation.split("=")
        if len(parts) != 2:
            return None
        
        # Parse the base move (should be destination square)
        base_move = parts[0].strip()
        if len(base_move) < 2:
            return None
        
        dest_square = self._parse_square(base_move[-2:])
        if not dest_square:
            return None
        
        # Parse promotion piece
        promo_char = parts[1].strip().upper()
        if promo_char not in "QRBN":
            return None
        
        piece_type = {
            'Q': PieceType.QUEEN,
            'R': PieceType.ROOK,
            'B': PieceType.BISHOP,
            'N': PieceType.KNIGHT
        }[promo_char]
        
        promotion_piece = PromotionPiece(piece_type, color)
        
        return Move(
            from_square=Square(0, 0),  # Will be resolved
            to_square=dest_square,
            move_type=MoveType.PROMOTION,
            captured_piece=None,
            promotion_piece=promotion_piece,
            castling_side=None
        )
