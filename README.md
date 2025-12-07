# 2048 Expectiminimax Agent

This project implements an AI agent to play the game **2048** using adversarial search:

- **Expectiminimax** over the 2048 game tree  
- **Alpha–beta pruning** to speed up search  
- A custom **evaluation function / heuristic** to guide decisions under a tight time limit  

The agent repeatedly chooses a move (`Up`, `Down`, `Left`, `Right`) based on a depth-limited expectiminimax search where:
- **Max nodes** are the player's moves  
- **Chance / "min" nodes** correspond to random tile spawns (2 or 4)  

With my current heuristic, the agent reaches **2048 in most runs**, but performance can likely be improved further with better heuristics.

---

## Files

Core files from the homework skeleton:

- `GameManager.py` – runs the game loop and enforces the 0.2s time limit per move  
- `Grid.py` – board representation and operations (moves, available cells, etc.)  
- `BaseAI.py` – base class for AI components  
- `ComputerAI.py` – tile-spawning AI  
- `BaseDisplayer.py`, `Displayer.py` – display logic  

My implementation:

- `IntelligentAgent.py` – **my expectiminimax + alpha–beta + heuristic agent**  

(Only `IntelligentAgent.py` is my original work; the other files are course-provided skeleton code.)

---

## How It Works

### Game Model

- The board is a 4×4 grid.
- At each turn, the **Computer AI** spawns a 2 or 4 tile (90% / 10%).
- The **Player AI** chooses one of four moves:  
  `0 = Up`, `1 = Down`, `2 = Left`, `3 = Right`.

### Search Algorithm

- Use **expectiminimax** with **alpha–beta pruning**:
  - **Max layer**: Player moves.
  - **Chance / min layer**: computer tile placements.
- Depth is limited by:
  - A maximum depth, and
  - The 0.2 second time limit enforced by the game manager.

If time is nearly up, the agent returns the best move seen so far.

---

## Heuristic

The evaluation function combines several ideas:

- **Empty tiles** – more free cells is better (more room to merge and survive).  
- **Tile smoothness / merging potential** – boards where neighboring tiles are close in value are preferred.  
- **Monotonicity / positioning** – encourage large tiles to stay in a corner and values to increase along a row/column.  

These are combined into a weighted sum:

$$
\text{score}(state) = w_1 \cdot \text{emptyCells} + w_2 \cdot \text{smoothness} + w_3 \cdot \text{monotonicity} + \dots
$$

With the current weights, the agent typically reaches **2048**. Tuning the heuristic (or adding new terms) can likely push it toward more consistent 4096 games.

---

## Usage

To watch the agent play:

```bash
python3 GameManager.py
```

---

## Future Improvement

- Better heuristic design (e.g., more sophisticated monotonicity or corner-locking strategies)
- Automated tuning of heuristic weights
- More efficient board operations / caching to explore deeper trees within 0.2s
