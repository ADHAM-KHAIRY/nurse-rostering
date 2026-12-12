# experiments.py
# The experiments of the report. Prints the tables and saves the plots
# in the folder plots/ (two convergence curves and two bar charts).
#     python experiments.py        (takes about 5 minutes)
# The same experiments can be run from the web page: python web.py, then "Experiments".

import os
import random
import time

import matplotlib.pyplot as plt

import backtracking
from backtracking import backtracking as backtracking_search
from genetic import genetic_algorithm, DEFAULT
from memetic import memetic_algorithm
from rules import fitness, count_hard, count_soft

RUNS = 10   # every GA / MA setting is run 10 times with seeds 0..9

# The MA calculates the fitness 4 times for every child (1 + 3 swaps), the GA only once.
# So MA with 300 generations does the same amount of work as GA with 1200 generations.
GA_GENERATIONS = 1200
MA_GENERATIONS = 300

# Experiment 3: the settings that are changed, one group at a time.
# name of the group -> list of [setting, new value]
SETTINGS_TO_TEST = {
    "Parent selection": [["selection", "roulette"]],
    "Crossover": [["crossover", "uniform"]],
    "Mutation": [["mutation", "swap"]],
    "Mutation rate": [["mutation_rate", 0.002], ["mutation_rate", 0.05]],
    "Population size": [["population", 20], ["population", 100]],
    "Survivor selection": [["survivors", "best"]],
    "Elitism": [["elitism", False]],
    "Local search (swaps per child)": [["swap_tries", 1], ["swap_tries", 6]],
}


def test(name, algorithm, days, generations, settings=DEFAULT, runs=RUNS):
    """Runs one algorithm several times and prints one line of the table.
    Returns the line as a list: [name, average, best, worst, valid runs, seconds of one run]."""
    results = []
    valid = 0
    start = time.time()
    for seed in range(runs):
        random.seed(seed)
        roster, best_history, average_history = algorithm(days, generations, settings)
        results.append(fitness(roster))
        if count_hard(roster) == 0:
            valid += 1
    seconds = (time.time() - start) / runs
    average = round(sum(results) / runs, 2)
    print(name.ljust(28), "average:", str(average).ljust(8), "best:", str(min(results)).ljust(6),
          "worst:", str(max(results)).ljust(6), "valid runs:", valid, "of", runs, "  time:", round(seconds, 2), "s")
    return [name, average, min(results), max(results), str(valid) + " of " + str(runs), seconds]


def test_setting(key, value, days=14, runs=RUNS):
    """Changes one setting and tests the GA and the MA with it. Returns the lines of the table."""
    settings = dict(DEFAULT)
    settings[key] = value
    name = key + "=" + str(value)
    if key == "swap_tries":
        # only the MA has a local search; more swaps for every child = fewer generations for the same work
        return [test("MA " + name, memetic_algorithm, days, GA_GENERATIONS // (1 + value), settings, runs)]
    ga_generations = GA_GENERATIONS
    ma_generations = MA_GENERATIONS
    if key == "population":
        # bigger population = fewer generations, so the amount of work stays the same
        ga_generations = GA_GENERATIONS * 50 // value
        ma_generations = MA_GENERATIONS * 50 // value
    return [test("GA " + name, genetic_algorithm, days, ga_generations, settings, runs),
            test("MA " + name, memetic_algorithm, days, ma_generations, settings, runs)]


def experiment_1():
    """Backtracking with a fixed nurse order and with the least-busy nurse first.
    Returns the lines of the table: [days, order, hard broken, soft penalty, steps, backtracks, seconds]."""
    rows = []
    for days in [7, 14, 28]:
        for sort_nurses in [False, True]:
            order = "fixed nurse order"
            if sort_nurses:
                order = "least-busy nurse first"
            start = time.time()
            roster = backtracking_search(days, sort_nurses)
            seconds = round(time.time() - start, 4)
            print(days, "days,", order.ljust(22),
                  "| hard broken:", count_hard(roster), "| soft penalty:", count_soft(roster),
                  "| steps:", backtracking.steps, "| backtracks:", backtracking.backtracks,
                  "| time:", seconds, "s")
            rows.append([days, order, count_hard(roster), count_soft(roster),
                         backtracking.steps, backtracking.backtracks, seconds])
    return rows


def experiment_2(days, runs=RUNS):
    """GA against MA with the same amount of work, and backtracking for comparison.
    Returns the lines of the table, and the fitness and the seconds of [backtracking, GA, MA]."""
    start = time.time()
    roster = backtracking_search(days)
    bt_seconds = time.time() - start
    rows = [
        test(str(days) + " days GA 300 generations", genetic_algorithm, days, 300, DEFAULT, runs),
        test(str(days) + " days GA 1200 generations", genetic_algorithm, days, GA_GENERATIONS, DEFAULT, runs),
        test(str(days) + " days MA 300 generations", memetic_algorithm, days, MA_GENERATIONS, DEFAULT, runs),
    ]
    quality = [fitness(roster), rows[1][1], rows[2][1]]
    seconds = [bt_seconds, rows[1][5], rows[2][5]]
    return rows, quality, seconds


def experiment_3(group, days=14, runs=RUNS):
    """Effect of one group of settings (a name from SETTINGS_TO_TEST) against the default settings.
    Returns the lines of the table."""
    rows = [test("GA default", genetic_algorithm, days, GA_GENERATIONS, DEFAULT, runs),
            test("MA default", memetic_algorithm, days, MA_GENERATIONS, DEFAULT, runs)]
    for key, value in SETTINGS_TO_TEST[group]:
        rows = rows + test_setting(key, value, days, runs)
    return rows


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


if __name__ == "__main__":
    os.makedirs("plots", exist_ok=True)   # the folder for the pictures

    print("Experiment 1: backtracking search")
    experiment_1()

    print()
    print("Experiment 2: genetic algorithm against memetic algorithm")
    quality = {}   # days -> fitness of [backtracking, GA, MA]
    seconds = {}   # days -> time of [backtracking, GA, MA]
    for days in [14, 28]:
        rows, quality[days], seconds[days] = experiment_2(days)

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
    for group in SETTINGS_TO_TEST:
        if group != "Local search (swaps per child)":
            for key, value in SETTINGS_TO_TEST[group]:
                test_setting(key, value)

    # elitism again on the harder problem (28 days); the lines with elitism are in experiment 2
    settings = dict(DEFAULT)
    settings["elitism"] = False
    test("GA 28 days elitism=False", genetic_algorithm, 28, GA_GENERATIONS, settings)
    test("MA 28 days elitism=False", memetic_algorithm, 28, MA_GENERATIONS, settings)

    # local search: more swaps for every child = fewer generations for the same amount of work
    for key, value in SETTINGS_TO_TEST["Local search (swaps per child)"]:
        test_setting(key, value)
