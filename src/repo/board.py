# Repo - Board

"""Board repository - board state persistence."""

import json
import os
from pathlib import Path
from typing import Optional

from src.types.board import BoardState, Piece, PieceType, Color, Square
from src.types.move import Move, MoveType, PromotionPiece


class BoardRepository:
    """Repository for board state persistence."""
    
    def __init__(self, state_dir: Optional[str] = None):
        """Initialize the repository.
        
        Args:
            state_dir: Directory to store state files. Defaults to '.state'.
        """
        self.state_dir = Path(state_dir or ".state")
        self.state_dir.mkdir(exist_ok=True)
    
    def get_state_file(self, game_id: str = "current") -> Path:
        """Get the state file path for a game."""
        return self.state_dir / f"game_{game_id}.json"
    
    def save(self, board: BoardState, game_id: str = "current") -> None:
        """Save board state to file.
        
        Args:
            board: The board state to save
            game_id: Game identifier
        """
        state_file = self.get_state_file(game_id)
        
        # Convert board to serializable format
        data = {
            "pieces": [
                {
                    "piece_type": p.piece_type.value if p else None,
                    "color": p.color.value if p else None,
                }
                for p in board.pieces
            ]
        }
        
        with open(state_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load(self, game_id: str = "current") -> Optional[BoardState]:
        """Load board state from file.
        
        Args:
            game_id: Game identifier
        
        Returns:
            BoardState if file exists, None otherwise
        """
        state_file = self.get_state_file(game_id)
        
        if not state_file.exists():
            return None
        
        with open(state_file, 'r') as f:
            data = json.load(f)
        
        pieces = []
        for p in data["pieces"]:
            if p["piece_type"] is None:
                pieces.append(None)
            else:
                piece = Piece(
                    piece_type=PieceType(p["piece_type"]),
                    color=Color(p["color"]),
                )
                pieces.append(piece)
        
        return BoardState(pieces=pieces)
    
    def delete(self, game_id: str = "current") -> None:
        """Delete game state file.
        
        Args:
            game_id: Game identifier
        """
        state_file = self.get_state_file(game_id)
        if state_file.exists():
            state_file.unlink()
    
    def clear(self) -> None:
        """Clear all game states."""
        for f in self.state_dir.glob("game_*.json"):
            f.unlink()
