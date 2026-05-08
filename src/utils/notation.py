# Utils - Notation

"""Chess notation utilities."""

import re

from src.types.board import Square
from src.types.move import Move, MoveType, PromotionPiece


def parse_algebraic(move_str: str) -> tuple[str, str]:
    """Parse algebraic notation into from and to squares.
    
    Examples:
        "e2e4" -> ("e2", "e4")
        "e4" -> ("e2", "e4") for pawn moves (ambiguous)
    """
    move_str = move_str.strip()
    
    # Standard notation: "e2e4" or "Ke4"
    if len(move_str) >= 4:
        # Check if it's a simple square-to-square move like "e2e4"
        if re.match(r'^[a-h][1-8][a-h][1-8]$', move_str):
            return move_str[:2], move_str[2:]
        
        # Handle promotion: "e7e8q" or "e7e8=Q"
        if len(move_str) >= 5 and move_str[4] in 'qrnbQRNB':
            return move_str[:2], move_str[2:4]
        
        # Handle castling
        if move_str in ('O-O', 'o-o', '0-0'):
            return ('e1', 'g1')  # White kingside
        if move_str in ('O-O-O', 'o-o-o', '0-0-0'):
            return ('e1', 'c1')  # White queenside
    
    raise ValueError(f"Invalid move notation: {move_str}")


def parse_move_input(move_str: str, current_rank: int) -> tuple[Square, Square, MoveType, PromotionPiece | None]:
    """Parse user input into move components.
    
    Args:
        move_str: User input like "e2e4", "e7e8q", "O-O"
        current_rank: Current rank for white (1) or black (8)
    
    Returns:
        Tuple of (from_square, to_square, move_type, promotion_piece)
    """
    move_str = move_str.strip()
    
    # Handle castling
    if move_str in ('O-O', 'o-o', '0-0'):
        if current_rank == 1:  # White
            return (
                Square.from_str('e1'),
                Square.from_str('g1'),
                MoveType.CASTLING_KINGSIDE,
                None,
            )
        else:  # Black
            return (
                Square.from_str('e8'),
                Square.from_str('g8'),
                MoveType.CASTLING_KINGSIDE,
                None,
            )
    
    if move_str in ('O-O-O', 'o-o-o', '0-0-0'):
        if current_rank == 1:  # White
            return (
                Square.from_str('e1'),
                Square.from_str('c1'),
                MoveType.CASTLING_QUEENSIDE,
                None,
            )
        else:  # Black
            return (
                Square.from_str('e8'),
                Square.from_str('c8'),
                MoveType.CASTLING_QUEENSIDE,
                None,
            )
    
    # Standard notation: from square + to square
    if len(move_str) >= 4:
        from_sq = Square.from_str(move_str[:2])
        to_sq = Square.from_str(move_str[2:4])
        
        # Check for promotion
        promotion = None
        move_type = MoveType.NORMAL
        
        if len(move_str) > 4:
            promo_char = move_str[-1].lower()
            if promo_char in 'qrnb':
                promotion = PromotionPiece(promo_char)
                move_type = MoveType.PROMOTION
            elif move_str[4] == '=':
                promo_char = move_str[5].lower()
                if promo_char in 'qrnb':
                    promotion = PromotionPiece(promo_char)
                    move_type = MoveType.PROMOTION
        
        return from_sq, to_sq, move_type, promotion
    
    raise ValueError(f"Invalid move notation: {move_str}")


def format_move(move: Move, piece_type: str | None = None) -> str:
    """Format a move for display.
    
    Args:
        move: The move to format
        piece_type: Optional piece type for disambiguation
    
    Returns:
        Formatted move string like "Ke4" or "Nf3"
    """
    if move.move_type == MoveType.CASTLING_KINGSIDE:
        return "O-O"
    
    if move.move_type == MoveType.CASTLING_QUEENSIDE:
        return "O-O-O"
    
    # Build move notation
    parts = []
    
    # Piece letter (except pawn)
    if piece_type and piece_type != 'pawn':
        parts.append(piece_type[0].upper())
    
    parts.append(move.from_square.to_algebraic())
    parts.append(move.to_square.to_algebraic())
    
    if move.promotion_piece:
        parts.append(f"={move.promotion_piece.value[0].upper()}")
    
    return "".join(parts)
