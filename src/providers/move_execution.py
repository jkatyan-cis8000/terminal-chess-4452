# Service - Move Execution

"""Move execution logic including castling, en passant, and promotion."""

from src.types.board import BoardState, Piece, PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece


class MoveExecutor:
    """Executes moves on the board with proper piece movement flags."""
    
    def __init__(self, board: BoardState, current_turn: Color):
        """Initialize executor.
        
        Args:
            board: Current board state
            current_turn: Current player's color
        """
        self.board = board
        self.current_turn = current_turn
    
    def execute_move(self, move: Move) -> None:
        """Execute a validated move on the board.
        
        Args:
            move: The move to execute
        """
        from_sq = move.from_square
        to_sq = move.to_square
        
        from_piece = self.board.get(from_sq)
        
        if from_piece is None:
            return
        
        # Handle move type
        if move.move_type == MoveType.CASTLING_KINGSIDE:
            self._execute_castling_kingside(move)
        
        elif move.move_type == MoveType.CASTLING_QUEENSIDE:
            self._execute_castling_queenside(move)
        
        elif move.move_type == MoveType.EN_PASSANT:
            self._execute_en_passant(move)
        
        elif move.move_type == MoveType.PROMOTION:
            self._execute_promotion(move)
        
        else:
            # Normal move
            self.board.set(to_sq, from_piece)
            self.board.set(from_sq, None)
    
    def _execute_castling_kingside(self, move: Move) -> None:
        """Execute kingside castling."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        from_piece = self.board.get(from_sq)
        
        if from_piece is None:
            return
        
        # Move king
        self.board.set(to_sq, from_piece)
        self.board.set(from_sq, None)
        
        # Move rook
        if from_sq.rank == 0:  # White
            rook_from = Square(7, 0)
            rook_to = Square(5, 0)
        else:  # Black
            rook_from = Square(7, 7)
            rook_to = Square(5, 7)
        
        rook = self.board.get(rook_from)
        if rook:
            self.board.set(rook_to, rook)
            self.board.set(rook_from, None)
    
    def _execute_castling_queenside(self, move: Move) -> None:
        """Execute queenside castling."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        from_piece = self.board.get(from_sq)
        
        if from_piece is None:
            return
        
        # Move king
        self.board.set(to_sq, from_piece)
        self.board.set(from_sq, None)
        
        # Move rook
        if from_sq.rank == 0:  # White
            rook_from = Square(0, 0)
            rook_to = Square(3, 0)
        else:  # Black
            rook_from = Square(0, 7)
            rook_to = Square(3, 7)
        
        rook = self.board.get(rook_from)
        if rook:
            self.board.set(rook_to, rook)
            self.board.set(rook_from, None)
    
    def _execute_en_passant(self, move: Move) -> None:
        """Execute en passant capture."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        from_piece = self.board.get(from_sq)
        
        if from_piece is None:
            return
        
        # Move pawn
        self.board.set(to_sq, from_piece)
        self.board.set(from_sq, None)
        
        # Remove captured pawn
        if self.current_turn == Color.WHITE:
            captured_sq = Square(to_sq.file, to_sq.rank - 1)
        else:
            captured_sq = Square(to_sq.file, to_sq.rank + 1)
        
        self.board.set(captured_sq, None)
    
    def _execute_promotion(self, move: Move) -> None:
        """Execute pawn promotion."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        from_piece = self.board.get(from_sq)
        
        if from_piece is None:
            return
        
        # Determine promotion piece
        promotion_type = move.promotion_piece.piece_type if move.promotion_piece else PieceType.QUEEN
        
        # Move and promote pawn
        promoted = Piece(promotion_type, from_piece.color)
        self.board.set(to_sq, promoted)
        self.board.set(from_sq, None)
