<picture><source media="(prefers-color-scheme: dark)" srcset="docs/cover-dark.svg"><img src="docs/cover-light.svg" alt="The agent plays an Othello game against itself while two counters compare the positions explored with and without pruning" width="100%"></picture>

# Othello Minimax AI

An Othello player that looks four moves ahead, six near the end of the game, and skips the branches that
cannot change its decision. The position is judged with a table of learned values, one per square.

The animation above is a real game: the agent playing itself, 56 moves, black wins 51–13. Alpha-beta pruning
chooses the move a full search would choose, while exploring **66,032 positions instead of 169,370**, 61% fewer.

## Watch it play

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

python examples/self_play.py --seed 3 --compare           # the game above, with the pruning count
python examples/self_play.py --opponent random --games 20  # against a player that moves at random
```

Against a random player, the agent won 99 games out of 100 (`--games 100 --seed 1`).

## How it decides

The agent assumes that the opponent always picks the reply that hurts it most. That is what lets it stop reading early,
as in this position from a real game:

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/prune-dark.svg"><img src="docs/prune-light.svg" alt="A move with four replies. The first reply is worth 69 after reading all four answers; each of the other three is refused after its first answer, so 12 positions out of 19 are never opened" width="100%"></picture>

The numbers are the agent's score of a position, multiplied by 100: the higher, the better for the agent. It reads four moves ahead in the middle
of the game and six once ten or fewer squares are empty, trying the most promising moves first so that the cuts come early.

### What a square is worth

At the end of each line, the values below are added for the agent's discs and subtracted for the opponent's.

<picture><source media="(prefers-color-scheme: dark)" srcset="docs/weights-dark.svg"><img src="docs/weights-light.svg" alt="Two Othello boards showing the learned value of every square, as first and as second player" width="100%"></picture>

The agent was never told that corners matter: the learned table gives them the highest value, and marks as
risky the squares diagonal to them, which hand the corner to the opponent.

## Use it in another program

```python
from othello_agent import create_agent

agent = create_agent()
```

The agent does not depend on a particular interface. It needs a game object with `jogadas_legais()` (legal moves),
`joga(move)` (play a move) and `posicao((row, column))` (who holds a square). The names are in Portuguese
because the agent was written for a course taught in Portuguese. `src/othello_agent/board.py` is a small
engine with the same interface.

| Path | Contents |
|---|---|
| `src/othello_agent/player.py` | Search, move ordering and evaluation |
| `src/othello_agent/weights.py` | The learned values of the squares |
| `src/othello_agent/board.py` | Rules of the game |
| `examples/self_play.py` | Plays whole games and measures the pruning |
| `tests/` | Rules checked against the known move counts, and full games |

```bash
python -m unittest discover -s tests
```

## Author

Rocco Nazzarelli, MSc student in Computer Science and Engineering (Artificial Intelligence) at Politecnico di Milano.
