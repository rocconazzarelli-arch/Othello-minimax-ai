"""Othello agent with minimax, alpha-beta pruning and positional evaluation."""

from .board import Board
from .player import JogadorFortissimo, OthelloAgent, create_agent, cria_jogador

__all__ = ["Board", "OthelloAgent", "create_agent", "JogadorFortissimo", "cria_jogador"]
