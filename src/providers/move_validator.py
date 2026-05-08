# Providers - Move Validator

"""Move validator - validates moves against chess rules."""

from src.types.board import BoardState, Piece, PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece


class MoveValidator:
    """Validates moves against chess rules."""
    
    def __init__(self, board: BoardState, current_turn: Color):
        self.board = board
        self.current_turn = current_turn
        self.en_passant_target = None
    
    def validate(self, move: Move) -> bool:
        # Check if piece exists at source
        from_piece = self.board.get(move.from_square)
        if from_piece is None:
            return False
        
        # Check if piece belongs to current player
        if from_piece.color != self.current_turn:
            return False
        
        # Validate based on move type
        if move.move_type == MoveType.CASTLING_KINGSIDE:
            return self._validate_castling_kingside(move)
        
        if move.move_type == MoveType.CASTLING_QUEENSIDE:
            return self._validate_castling_queenside(move)
        
        if move.move_type == MoveType.EN_PASSANT:
            return self._validate_en_passant(move)
        
        if move.move_type == MoveType.PROMOTION:
            return self._validate_promotion(move)
        
        # Normal move
        return self._validate_normal(move)
    
    def _validate_promotion(self, move: Move) -> bool:
        from_piece = self.board.get(move.from_square)
        to_piece = self.board.get(move.to_square)
        
        if from_piece is None or from_piece.piece_type != PieceType.PAWN:
            return False
        
        # Check promotion piece is valid
        if move.promotion_piece is None:
            return False
        
        # Normal move path first
        if not self._validate_normal(move):
            return False
        
        # Check destination is promotion rank
        if from_piece.color == Color.WHITE:
            return move.to_square.rank == 7
        else:
            return move.to_square.rank == 0
    
    def _is_path_clear(self, from_sq: Square, to_sq: Square) -> bool:
        file_diff = to_sq.file - from_sq.file
        rank_diff = to_sq.rank - from_sq.rank
        
        file_step = 0 if file_diff == 0 else (1 if file_diff > 0 else -1)
        rank_step = 0 if rank_diff == 0 else (1 if rank_diff > 0 else -1)
        
        current = from_sq
        while current != to_sq:
            current = Square(current.file + file_step, current.rank + rank_step)
            if current == to_sq:
                break
            if self.board.get(current) is not None:
                return False
        
        return True
    
    def _validate_normal(self, move: Move) -> bool:
        from_piece = self.board.get(move.from_square)
        to_piece = self.board.get(move.to_square)
        
        if from_piece is None:
            return False
        
        if to_piece and to_piece.color == from_piece.color:
            return False
        
        if from_piece.piece_type == PieceType.PAWN:
            return self._validate_pawn_move(move)
        
        if from_piece.piece_type == PieceType.KNIGHT:
            return self._validate_knight_move(move)
        
        if from_piece.piece_type == PieceType.BISHOP:
            return self._validate_bishop_move(move)
        
        if from_piece.piece_type == PieceType.ROOK:
            return self._validate_rook_move(move)
        
        if from_piece.piece_type == PieceType.QUEEN:
            return self._validate_queen_move(move)
        
        if from_piece.piece_type == PieceType.KING:
            return self._validate_king_move(move)
        
        return False
    
    def _validate_pawn_move(self, move: Move) -> bool:
        """Validate pawn move."""
        from_piece = self.board.get(move.from_square)
        to_piece = self.board.get(move.to_square)
        
        if from_piece is None:
            return False
        
        color = from_piece.color
        direction = 1 if color == Color.WHITE else -1
        start_rank = 1 if color == Color.WHITE else 6
        
        from_sq = move.from_square
        to_sq = move.to_square
        
        if from_sq.file == to_sq.file and to_piece is None:
            if to_sq.rank == from_sq.rank + direction:
                return True
            
            if from_sq.rank == start_rank and to_sq.rank == from_sq.rank + 2 * direction:
                mid_sq = Square(from_sq.file, from_sq.rank + direction)
                if self.board.get(mid_sq) is None:
                    return True
        
        elif abs(to_sq.file - from_sq.file) == 1 and to_sq.rank == from_sq.rank + direction:
            if to_piece and to_piece.color != color:
                return True
        
        return False
    
    def _validate_knight_move(self, move: Move) -> bool:
        """Validate knight move."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        file_diff = abs(to_sq.file - from_sq.file)
        rank_diff = abs(to_sq.rank - from_sq.rank)
        
        return (file_diff == 2 and rank_diff == 1) or (file_diff == 1 and rank_diff == 2)
    
    def _validate_bishop_move(self, move: Move) -> bool:
        """Validate bishop move."""
        return self._validate_sliding_move(move, diagonal_only=True)
    
    def _validate_rook_move(self, move: Move) -> bool:
        """Validate rook move."""
        return self._validate_sliding_move(move, orthogonal_only=True)
    
    def _validate_queen_move(self, move: Move) -> bool:
        """Validate queen move."""
        return self._validate_sliding_move(move)
    
    def _validate_sliding_move(self, move: Move, diagonal_only: bool = False, orthogonal_only: bool = False) -> bool:
        """Validate sliding piece move."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        file_diff = to_sq.file - from_sq.file
        rank_diff = to_sq.rank - from_sq.rank
        
        is_diagonal = abs(file_diff) == abs(rank_diff)
        is_orthogonal = file_diff == 0 or rank_diff == 0
        
        if diagonal_only and not is_diagonal:
            return False
        if orthogonal_only and not is_orthogonal:
            return False
        if not (diagonal_only or orthogonal_only) and not (is_diagonal or is_orthogonal):
            return False
        
        return self._is_path_clear(from_sq, to_sq)
    
    def _validate_king_move(self, move: Move) -> bool:
        """Validate king move."""
        from_sq = move.from_square
        to_sq = move.to_square
        
        file_diff = abs(to_sq.file - from_sq.file)
        rank_diff = abs(to_sq.rank - from_sq.rank)
        
        return file_diff <= 1 and rank_diff <= 1 and (file_diff > 0 or rank_diff > 0)
    
    def _validate_castling_kingside(self, move: Move) -> bool:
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
    
    def _validate_castling_queenside(self, move: Move) -> bool:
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
    
    def _validate_en_passant(self, move: Move) -> bool:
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
