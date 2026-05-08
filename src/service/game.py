# Service - Game

"""Chess game - main game state and initialization."""

from typing import List, Optional, Tuple

from src.types.board import BoardState, Piece, PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece
from src.repo.board import BoardRepository
from src.providers.move_execution import MoveExecutor


class ChessGame:
    """Main game state and business logic."""
    
    def __init__(self, repository: Optional[BoardRepository] = None):
        """Initialize game.
        
        Args:
            repository: Board repository for persistence. Defaults to in-memory only.
        """
        self.repository = repository or BoardRepository()
        self.board = self._create_initial_board()
        self.current_turn = Color.WHITE
        self.move_history: List[Move] = []
        self.en_passant_target: Optional[Square] = None
        self.white_king_moved = False
        self.black_king_moved = False
        self.white_kingside_rook_moved = False
        self.white_queenside_rook_moved = False
        self.black_kingside_rook_moved = False
        self.black_queenside_rook_moved = False
    
    def _create_initial_board(self) -> BoardState:
        """Create initial board state from FEN."""
        pieces = [None] * 64
        
        # White pieces (rank 1, index 0-7)
        pieces[0] = Piece(PieceType.ROOK, Color.WHITE)
        pieces[1] = Piece(PieceType.KNIGHT, Color.WHITE)
        pieces[2] = Piece(PieceType.BISHOP, Color.WHITE)
        pieces[3] = Piece(PieceType.QUEEN, Color.WHITE)
        pieces[4] = Piece(PieceType.KING, Color.WHITE)
        pieces[5] = Piece(PieceType.BISHOP, Color.WHITE)
        pieces[6] = Piece(PieceType.KNIGHT, Color.WHITE)
        pieces[7] = Piece(PieceType.ROOK, Color.WHITE)
        
        # White pawns (rank 2, index 8-15)
        for i in range(8):
            pieces[8 + i] = Piece(PieceType.PAWN, Color.WHITE)
        
        # Black pieces (rank 8, index 56-63)
        pieces[56] = Piece(PieceType.ROOK, Color.BLACK)
        pieces[57] = Piece(PieceType.KNIGHT, Color.BLACK)
        pieces[58] = Piece(PieceType.BISHOP, Color.BLACK)
        pieces[59] = Piece(PieceType.QUEEN, Color.BLACK)
        pieces[60] = Piece(PieceType.KING, Color.BLACK)
        pieces[61] = Piece(PieceType.BISHOP, Color.BLACK)
        pieces[62] = Piece(PieceType.KNIGHT, Color.BLACK)
        pieces[63] = Piece(PieceType.ROOK, Color.BLACK)
        
        # Black pawns (rank 7, index 48-55)
        for i in range(8):
            pieces[48 + i] = Piece(PieceType.PAWN, Color.BLACK)
        
        return BoardState(pieces=pieces)
    
    def get_state(self) -> BoardState:
        """Get current board state."""
        return self.board
    
    def get_current_turn(self) -> Color:
        """Get current player's color."""
        return self.current_turn
    
    def make_move(self, move: Move) -> bool:
        """Attempt to make a move.
        
        Args:
            move: The move to make
            
        Returns:
            True if move is valid and executed, False otherwise
        """
        # Check if move is valid for current board state
        from_piece = self.board.get(move.from_square)
        if from_piece is None or from_piece.color != self.current_turn:
            return False
        
        # Check if to square has own piece
        to_piece = self.board.get(move.to_square)
        if to_piece is not None and to_piece.color == self.current_turn:
            return False
        
        # Execute move
        executor = MoveExecutor(self.board, self.current_turn)
        executor.execute_move(move)
        
        # Update state
        self.move_history.append(move)
        self._update_en_passant(move, from_piece)
        self._update_castling_flags(move, from_piece)
        self._update_turn()
        
        return True
    
    def _update_en_passant(self, move: Move, piece: Piece) -> None:
        """Update en passant target square."""
        # Only pawns can set en passant target
        if piece.piece_type != PieceType.PAWN:
            self.en_passant_target = None
            return
        
        # Check if it was a double pawn push
        if abs(move.to_square.rank - move.from_square.rank) == 2:
            # Set en passant target to square between start and end
            mid_rank = (move.from_square.rank + move.to_square.rank) // 2
            self.en_passant_target = Square(move.from_square.file, mid_rank)
        else:
            self.en_passant_target = None
    
    def _update_castling_flags(self, move: Move, piece: Piece) -> None:
        """Update castling rights flags."""
        if piece.piece_type == PieceType.KING:
            if self.current_turn == Color.WHITE:
                self.white_king_moved = True
            else:
                self.black_king_moved = True
        
        elif piece.piece_type == PieceType.ROOK:
            from_sq = move.from_square
            if self.current_turn == Color.WHITE:
                if from_sq == Square(0, 0):
                    self.white_queenside_rook_moved = True
                elif from_sq == Square(7, 0):
                    self.white_kingside_rook_moved = True
            else:
                if from_sq == Square(0, 7):
                    self.black_queenside_rook_moved = True
                elif from_sq == Square(7, 7):
                    self.black_kingside_rook_moved = True
        
        # If rook is captured, update opponent's castling rights
        to_sq = move.to_square
        if self.current_turn == Color.WHITE:
            if to_sq == Square(0, 0):
                self.black_queenside_rook_moved = True
            elif to_sq == Square(7, 0):
                self.black_kingside_rook_moved = True
        else:
            if to_sq == Square(0, 7):
                self.white_queenside_rook_moved = True
            elif to_sq == Square(7, 7):
                self.white_kingside_rook_moved = True
    
    def _update_turn(self) -> None:
        """Switch turn to the other player."""
        self.current_turn = Color.BLACK if self.current_turn == Color.WHITE else Color.WHITE
