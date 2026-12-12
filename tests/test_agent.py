"""Run with: python -m unittest discover -s tests"""

import random
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from othello_agent import Board, create_agent  # noqa: E402
from othello_agent.board import BLACK, WHITE  # noqa: E402


class BoardTests(unittest.TestCase):
    def test_opening_has_four_moves(self):
        self.assertEqual(sorted(Board().legal_moves()), [(2, 3), (3, 2), (4, 5), (5, 4)])

    def test_a_move_turns_the_enclosed_disc(self):
        board = Board().play((2, 3))
        self.assertEqual((board.count(BLACK), board.count(WHITE), board.turn), (4, 1, WHITE))

    def test_positions_per_depth(self):
        """Known number of Othello openings: 4, 12, 56, 244, 1396."""
        def perft(board, depth):
            return 1 if depth == 0 else sum(perft(board.play(m), depth - 1) for m in board.legal_moves())
        self.assertEqual([perft(Board(), d) for d in range(1, 6)], [4, 12, 56, 244, 1396])


class AgentTests(unittest.TestCase):
    def test_agent_only_plays_legal_moves(self):
        random.seed(1)
        board, agent = Board(), create_agent()
        agent.new_game(board, BLACK)
        for _ in range(6):
            move = agent.choose_move(board) if board.turn == BLACK else random.choice(board.legal_moves())
            self.assertIn(move, board.legal_moves())
            board = board.play(move)


if __name__ == "__main__":
    unittest.main()
