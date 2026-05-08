# Service - Check Detection

"""Legal move generation and check/checkmate/stalemate detection."""

from typing import List

from src.types.board import BoardState, Piece, PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece
from src.providers.move_validator import MoveValidator


class CheckDetector:
    """Detects check, checkmate, and stalemate conditions."""
    
    def __init__(self, board: BoardState, en_passant_target: Square | None = None):
        """Initialize check detector.
        
        Args:
            board: Current board state
            en_passant_target: Current en passant target square
        """
        self.board = board
        self.en_passant_target = en_passant_target
        self.validator = MoveValidator(board, en_passant_target)
    
    def is_in_check(self, color: Color) -> bool:
        """Check if the given color's king is in check.
        
        Args:
            color: The color to check
        
        Returns:
            True if the king is in check, False otherwise
        """
        king_square = self._find_king(color)
        if king_square is None:
            return False
        
        opponent_color = Color.BLACK if color == Color.WHITE else Color.WHITE
        return self.validator.is_attacked(king_square, opponent_color)
    
    def _find_king(self, color: Color) -> Square | None:
        """Find the king square for the given color."""
        for file in range(8):
            for rank in range(8):
                square = Square(file, rank)
                piece = self.board.get(square)
                if piece and piece.piece_type == PieceType.KING and piece.color == color:
                    return square
        return None
    
    def get_legal_moves(self, color: Color) -> List[Move]:
        """Get all legal moves for the given color.
        
        Args:
            color: The color to get moves for
        
        Returns:
            List of all legal moves
        """
        all_moves = self._generate_all_moves(color)
        legal_moves = []
        
        for move in all_moves:
            if self._is_move_legal(move, color):
                legal_moves.append(move)
        
        return legal_moves
    
    def _generate_all_moves(self, color: Color) -> List[Move]:
        """Generate all pseudo-legal moves for the given color."""
        all_moves: List[Move] = []
        
        for file in range(8):
            for rank in range(8):
                square = Square(file, rank)
                piece = self.board.get(square)
                
                if piece and piece.color == color:
                    piece_moves = self.validator.get_valid_moves(square, piece)
                    all_moves.extend(piece_moves)
        
        return all_moves
    
    def _is_move_legal(self, move: Move, color: Color) -> bool:
        """Check if a move is legal (doesn't leave own king in check)."""
        # Simulate the move
        original_to = self.board.get(move.to_square)
        original_from = self.board.get(move.from_square)
        
        # Make the move on a copy
        self.board.set(move.to_square, original_from)
        self.board.set(move.from_square, None)
        
        # Check if own king is in check
        in_check = self.is_in_check(color)
        
        # Undo the move
        self.board.set(move.from_square, original_from)
        self.board.set(move.to_square, original_to)
        
        return not in_check
    
    def get_check_status(self, color: Color) -> str:
        """Get the check status for the given color.
        
        Args:
            color: The color to check
        
        Returns:
            'checkmate', 'stalemate', 'check', or 'playing'
        """
        if not self.is_in_check(color):
            # Check for stalemate (no legal moves but not in check)
            legal_moves = self.get_legal_moves(color)
            if len(legal_moves) == 0:
                return 'stalemate'
            return 'playing'
        
        # In check - check for checkmate
        legal_moves = self.get_legal_moves(color)
        if len(legal_moves) == 0:
            return 'checkmate'
        
        return 'check'
    
    def is_checkmate(self, color: Color) -> bool:
        """Check if the given color is in checkmate.
        
        Args:
            color: The color to check
        
        Returns:
            True if checkmate, False otherwise
        """
        return self.get_check_status(color) == 'checkmate'
    
    def is_stalemate(self, color: Color) -> bool:
        """Check if the given color is in stalemate.
        
        Args:
            color: The color to check
        
        Returns:
            True if stalemate, False otherwise
        """
        return self.get_check_status(color) == 'stalemate'
