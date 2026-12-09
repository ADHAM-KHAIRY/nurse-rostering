# main.py
# Runs the three algorithms once and prints the rosters (console version).
#     python main.py
# The web interface is in web.py.

import random
import time

import backtracking
from backtracking import backtracking as backtracking_search
from genetic import genetic_algorithm
from memetic import memetic_algorithm
from rules import print_roster, fitness

random.seed(1)   # same seed = same result every time

print("=== 1) Backtracking search, 1 week (hard constraints only) ===")
start = time.time()
roster = backtracking_search(7)
print_roster(roster)
print("steps:", backtracking.steps, " backtracks:", backtracking.backtracks,
      " time:", round(time.time() - start, 4), "s")

print()
print("=== 2) Genetic algorithm, 2 weeks ===")
start = time.time()
roster, best_history, average_history = genetic_algorithm(14, 1200)
print_roster(roster)
print("fitness:", fitness(roster), " time:", round(time.time() - start, 2), "s")

print()
print("=== 3) Memetic algorithm, 2 weeks ===")
start = time.time()
roster, best_history, average_history = memetic_algorithm(14, 300)
print_roster(roster)
print("fitness:", fitness(roster), " time:", round(time.time() - start, 2), "s")
