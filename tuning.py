# tuning.py
import itertools, statistics, csv
from multiprocessing import Pool
import IntelligentAgent as IA          # <-- import module, not the class
from GameManager import GameManager

TIME_LIMIT = 0.15
GAMES_PER_CONFIG = 3
NUM_PROCESSES = 4
WEIGHT_SEARCH = {
    'w1': [0.3, 0.5, 0.7],
    'w2': [1.0, 0.8, 0.9],
    'w3': [0.3, 0.45, 0.6],
    'w4': [0.5, 0.65, 0.8],
}
CSV_FILE = "tuning_results.csv"

def run_single_game(w1, w2, w3, w4):
    # push weights/time into the agent module so GameManager will pick them up
    IA.DEFAULT_WEIGHTS = (w1, w2, w3, w4)
    IA.TIME_LIMIT = TIME_LIMIT

    gm = GameManager()     # <-- no agent passed
    return gm.start()      # expected to return max tile

def evaluate_combo(params):
    w1, w2, w3, w4 = params
    results = [run_single_game(w1, w2, w3, w4) for _ in range(GAMES_PER_CONFIG)]
    avg_tile = statistics.mean(results)
    print(f"✅ Weights {(w1,w2,w3,w4)} → avg max tile = {avg_tile:.1f}")
    return (w1, w2, w3, w4, avg_tile)

def tune():
    combos = list(itertools.product(
        WEIGHT_SEARCH['w1'],
        WEIGHT_SEARCH['w2'],
        WEIGHT_SEARCH['w3'],
        WEIGHT_SEARCH['w4']
    ))

    print(f"🔍 Evaluating {len(combos)} combos "
          f"({GAMES_PER_CONFIG} games each, {NUM_PROCESSES} processes)...")

    results = []
    with Pool(processes=NUM_PROCESSES) as pool:
        for res in pool.imap_unordered(evaluate_combo, combos):
            results.append(res)

    results.sort(key=lambda x: x[-1], reverse=True)
    best = results[0]
    print("\n==========================================")
    print(f"🏆 Best weights: (w1={best[0]}, w2={best[1]}, "
          f"w3={best[2]}, w4={best[3]}) → Avg max tile: {best[4]:.1f}")
    print("==========================================")

    with open(CSV_FILE, "w", newline="") as f:
        csv.writer(f).writerows([["w1","w2","w3","w4","avg_max_tile"], *results])

    print(f"📄 Results saved to {CSV_FILE}")

if __name__ == "__main__":
    tune()