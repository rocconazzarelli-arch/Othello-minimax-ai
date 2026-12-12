"""The agent plays a whole game against itself, or against a random player.

    python examples/self_play.py
    python examples/self_play.py --opponent random --games 20
    python examples/self_play.py --save game.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from othello_agent import create_agent  # noqa: E402
from othello_agent.board import BLACK, WHITE, Board  # noqa: E402


def full_tree(board: Board, depth: int) -> int:
    """Positions a plain minimax would visit, without alpha-beta pruning."""
    if depth == 0:
        return 0
    return sum(1 + full_tree(board.play(move), depth - 1) for move in board.legal_moves())


def play(seed: int, opponent: str, opening: int, compare: bool, quiet: bool) -> tuple[Board, list[dict]]:
    random.seed(seed)
    board = Board()
    for _ in range(opening):  # a few random moves, so that games differ
        board = board.play(random.choice(board.legal_moves()))
    agents = {}
    for colour in (BLACK, WHITE):
        if colour == BLACK or opponent == "agent":
            agents[colour] = create_agent()
            agents[colour].new_game(board, colour)
    history = [{"cells": board.cells, "move": None, "turn": board.turn, "legal": board.legal_moves()}]
    while not board.over:
        mover, before = board.turn, board
        Board.created = 0
        move = agents[mover].choose_move(board) if mover in agents else random.choice(board.legal_moves())
        explored = Board.created
        tree = full_tree(before, 6 if before.cells.count(0) <= 10 else 4) if compare and mover in agents else None
        board = board.play(move)
        history.append({"cells": board.cells, "move": move, "player": mover, "turn": board.turn,
                        "legal": board.legal_moves(), "explored": explored, "full_tree": tree})
        if not quiet:
            name = "abcdefgh"[move[1]] + str(move[0] + 1)
            print(f"\n{'Black' if mover == BLACK else 'White'} plays {name}, {explored:,} positions explored\n{board}")
    return board, history


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--opponent", choices=("agent", "random"), default="agent")
    parser.add_argument("--games", type=int, default=1)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--opening", type=int, default=4, help="random moves before the agents take over")
    parser.add_argument("--compare", action="store_true", help="also count the tree without pruning (slow)")
    parser.add_argument("--save", type=Path, help="write every position of the last game to a JSON file")
    options = parser.parse_args()
    wins = draws = 0
    for game in range(options.games):
        board, history = play(options.seed + game, options.opponent, options.opening, options.compare, options.games > 1)
        black, white = board.count(BLACK), board.count(WHITE)
        wins += black > white
        draws += black == white
        print(f"\nGame {game + 1}: black {black}, white {white}")
    if options.games > 1:
        print(f"\nBlack won {wins} of {options.games} games, {draws} drawn")
    if options.save:
        options.save.write_text(json.dumps(history))


if __name__ == "__main__":
    main()
