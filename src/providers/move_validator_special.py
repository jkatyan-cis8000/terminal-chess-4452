# Providers - Move Validator Special

"""Special move validation (castling, en passant)."""

from src.types.board import BoardState, Piece, PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece


class SpecialMoveValidator:
    """Validates special moves (castling, en passant)."""
    
    def __init__(self, board: BoardState, en_passant_target: Square | None = None):
        """Initialize the validator.
        
        Args:
            board: Current board state
            en_passant_target: Current en passant target square
        """
        self.board = board
        self.en_passant_target = en_passant_target
    
    def validate_castling_kingside(self, move: Move) -> bool:
        """Validate kingside castling."""
        from_piece = self.board.get(move.from_square)
        if from_piece is None or from_piece.piece_type != PieceType.KING:
            return False
        
        if from_piece.color == Color.WHITE:
            if move.from_square != Square(4, 0) or move.to_square != Square(6, 0):
                return False
            
            rook_sq = Square(7, 0)
            rook = self.board.get(rook_sq)
            if rook is None or rook.piece_type != PieceType.ROOK:
                return False
            
            if self.board.get(Square(5, 0)) is not None:
                return False
            if self.board.get(Square(6, 0)) is not None:
                return False
            
            return True
        
        else:
            if move.from_square != Square(4, 7) or move.to_square != Square(6, 7):
                return False
            
            rook_sq = Square(7, 7)
            rook = self.board.get(rook_sq)
            if rook is None or rook.piece_type != PieceType.ROOK:
                return False
            
            if self.board.get(Square(5, 7)) is not None:
                return False
            if self.board.get(Square(6, 7)) is not None:
                return False
            
            return True
    
    def validate_castling_queenside(self, move: Move) -> bool:
        """Validate queenside castling."""
        from_piece = self.board.get(move.from_square)
        if from_piece is None or from_piece.piece_type != PieceType.KING:
            return False
        
        if from_piece.color == Color.WHITE:
            if move.from_square != Square(4, 0) or move.to_square != Square(2, 0):
                return False
            
            rook_sq = Square(0, 0)
            rook = self.board.get(rook_sq)
            if rook is None or rook.piece_type != PieceType.ROOK:
                return False
            
            if self.board.get(Square(1, 0)) is not None:
                return False
            if self.board.get(Square(2, 0)) is not None:
                return False
            if self.board.get(Square(3, 0)) is not None:
                return False
            
            return True
        
        else:
            if move.from_square != Square(4, 7) or move.to_square != Square(2, 7):
                return False
            
            rook_sq = Square(0, 7)
            rook = self.board.get(rook_sq)
            if rook is None or rook.piece_type != PieceType.ROOK:
                return False
            
            if self.board.get(Square(1, 7)) is not None:
                return False
            if self.board.get(Square(2, 7)) is not None:
                return False
            if self.board.get(Square(3, 7)) is not None:
                return False
            
            return True
    
    def validate_en_passant(self, move: Move) -> bool:
        """Validate en passant capture."""
        from_piece = self.board.get(move.from_square)
        to_piece = self.board.get(move.to_square)
        
        if from_piece is None or from_piece.piece_type != PieceType.PAWN:
            return False
        
        if self.en_passant_target != move.to_square:
            return False
        
        if to_piece is not None:
            return False
        
        return True
