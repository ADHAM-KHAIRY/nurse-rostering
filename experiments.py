# experiments.py
# The experiments of the report. Prints the tables and saves the plots
# in the folder plots/ (two convergence curves and two bar charts).
#     python experiments.py        (takes about 5 minutes)

import os
import random
import time

import matplotlib.pyplot as plt

import backtracking
from backtracking import backtracking as backtracking_search
from genetic import genetic_algorithm, DEFAULT
from memetic import memetic_algorithm
from rules import fitness, count_hard, count_soft

os.makedirs("plots", exist_ok=True)   # the folder for the pictures

RUNS = 10   # every GA / MA setting is run 10 times with seeds 0..9

# The MA calculates the fitness 4 times for every child (1 + 3 swaps), the GA only once.
# So MA with 300 generations does the same amount of work as GA with 1200 generations.
GA_GENERATIONS = 1200
MA_GENERATIONS = 300


def test(name, algorithm, days, generations, settings=DEFAULT):
    """Runs one algorithm RUNS times and prints one line of the table.
    Returns the average fitness and the average time of one run."""
    results = []
    valid = 0
    start = time.time()
    for seed in range(RUNS):
        random.seed(seed)
        roster, best_history, average_history = algorithm(days, generations, settings)
        results.append(fitness(roster))
        if count_hard(roster) == 0:
            valid += 1
    seconds = (time.time() - start) / RUNS
    print(name.ljust(28), "average:", str(sum(results) / RUNS).ljust(8), "best:", str(min(results)).ljust(6),
          "worst:", str(max(results)).ljust(6), "valid runs:", valid, "of", RUNS, "  time:", round(seconds, 2), "s")
    return sum(results) / RUNS, seconds


def test_setting(key, value):
    """Changes one setting and tests the GA and the MA with it (14 days)."""
    settings = dict(DEFAULT)
    settings[key] = value
    ga_generations = GA_GENERATIONS
    ma_generations = MA_GENERATIONS
    if key == "population":
        # bigger population = fewer generations, so the amount of work stays the same
        ga_generations = GA_GENERATIONS * 50 // value
        ma_generations = MA_GENERATIONS * 50 // value
    test("GA " + key + "=" + str(value), genetic_algorithm, 14, ga_generations, settings)
    test("MA " + key + "=" + str(value), memetic_algorithm, 14, ma_generations, settings)


def save_plot(best_history, average_history, title, filename):
    plt.figure()
    plt.plot(best_history, label="best roster")
    plt.plot(average_history, label="average of the population")
    plt.yscale("log")
    plt.xlabel("generation")
    plt.ylabel("fitness (lower is better)")
    plt.title(title)
    plt.legend()
    plt.savefig(filename, dpi=150)
    plt.close()


def save_bar_chart(values, ylabel, title, filename, log_scale):
    """Bar chart that compares the three algorithms. values = {days: [BT, GA, MA]}"""
    names = ["Backtracking", "GA", "MA"]
    plt.figure(figsize=(8, 3.5))
    position = 1
    for days in values:
        plt.subplot(1, len(values), position)
        bars = plt.bar(names, values[days], color=["tab:green", "tab:blue", "tab:orange"])
        labels = []
        for value in values[days]:
            if value < 0.001:
                labels.append("< 0.001")
            else:
                labels.append(str(round(value, 2)))
        plt.bar_label(bars, labels=labels)
        if log_scale:
            plt.yscale("log")
        plt.ylabel(ylabel)
        plt.title(title + ", " + str(days) + " days")
        plt.margins(y=0.2)
        position += 1
    plt.tight_layout()
    plt.savefig(filename, dpi=150)
    plt.close()


print("Experiment 1: backtracking search")
for days in [7, 14, 28]:
    for sort_nurses in [False, True]:
        start = time.time()
        roster = backtracking_search(days, sort_nurses)
        print(days, "days,", "least-busy nurse first" if sort_nurses else "fixed nurse order      ",
              "| hard broken:", count_hard(roster), "| soft penalty:", count_soft(roster),
              "| steps:", backtracking.steps, "| backtracks:", backtracking.backtracks,
              "| time:", round(time.time() - start, 4), "s")

print()
print("Experiment 2: genetic algorithm against memetic algorithm")
quality = {}   # days -> fitness of [backtracking, GA, MA]
seconds = {}   # days -> time of [backtracking, GA, MA]
for days in [14, 28]:
    start = time.time()
    roster = backtracking_search(days)
    bt_seconds = time.time() - start
    test(str(days) + " days GA 300 generations", genetic_algorithm, days, 300)
    ga_fitness, ga_seconds = test(str(days) + " days GA 1200 generations", genetic_algorithm, days, GA_GENERATIONS)
    ma_fitness, ma_seconds = test(str(days) + " days MA 300 generations", memetic_algorithm, days, MA_GENERATIONS)
    quality[days] = [fitness(roster), ga_fitness, ma_fitness]
    seconds[days] = [bt_seconds, ga_seconds, ma_seconds]

# charts that compare the three algorithms (GA with 1200 generations, MA with 300 generations)
save_bar_chart(quality, "average fitness (lower is better)", "Quality", "plots/bar_chart_solution_quality_comparison.png", False)
save_bar_chart(seconds, "seconds per run (log scale)", "Time", "plots/bar_chart_execution_time_comparison.png", True)
print("saved the two bar charts in plots/")

# separate plots of the GA and the MA across the generations (one run, 14 days)
random.seed(0)
roster, best_history, average_history = genetic_algorithm(14, 300)
save_plot(best_history, average_history, "Genetic algorithm, 14 days", "plots/convergence_curve_genetic_algorithm.png")
random.seed(0)
roster, best_history, average_history = memetic_algorithm(14, 300)
save_plot(best_history, average_history, "Memetic algorithm, 14 days", "plots/convergence_curve_memetic_algorithm.png")
print("saved the two convergence curves in plots/")

print()
print("Experiment 3: effect of every setting (14 days, GA 1200 generations, MA 300 generations)")
test("GA default", genetic_algorithm, 14, GA_GENERATIONS)
test("MA default", memetic_algorithm, 14, MA_GENERATIONS)
test_setting("selection", "roulette")
test_setting("crossover", "uniform")
test_setting("mutation", "swap")
test_setting("mutation_rate", 0.002)
test_setting("mutation_rate", 0.05)
test_setting("population", 20)
test_setting("population", 100)
test_setting("survivors", "best")
test_setting("elitism", False)

# elitism again on the harder problem (28 days); the lines with elitism are in experiment 2
settings = dict(DEFAULT)
settings["elitism"] = False
test("GA 28 days elitism=False", genetic_algorithm, 28, GA_GENERATIONS, settings)
test("MA 28 days elitism=False", memetic_algorithm, 28, MA_GENERATIONS, settings)

# local search: more swaps for every child = fewer generations for the same amount of work
for tries in [1, 6]:
    settings = dict(DEFAULT)
    settings["swap_tries"] = tries
    test("MA swap_tries=" + str(tries), memetic_algorithm, 14, GA_GENERATIONS // (1 + tries), settings)
