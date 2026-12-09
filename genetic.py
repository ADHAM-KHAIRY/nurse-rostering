# genetic.py
# Genetic algorithm: starts with random rosters and improves them generation by generation.
#
# A chromosome is the whole roster table: roster[nurse][day] = "D", "N", "C" or "-".

import random

from data import NURSES, CHOICES
from rules import fitness

# The settings of the algorithm. The experiments change one of them at a time.
DEFAULT = {
    "population": 50,
    "mutation_rate": 0.01,
    "selection": "tournament",   # "tournament" or "roulette"
    "crossover": "one_point",    # "one_point" or "uniform"
    "mutation": "random",        # "random" or "swap"
    "survivors": "children",     # "children" = children replace the parents, "best" = best of parents + children
    "elitism": True,             # copy the best roster to the next generation
    "swap_tries": 3,             # only for the memetic algorithm: swaps tried on every child
}


def random_roster(days):
    roster = []
    for nurse in range(len(NURSES)):
        row = []
        for day in range(days):
            row.append(random.choice(CHOICES))
        roster.append(row)
    return roster


# ---------------- parent selection ----------------

def tournament_selection(population, scores):
    """Pick 3 random rosters, the best one becomes a parent."""
    best = random.randrange(len(population))
    for i in range(2):
        other = random.randrange(len(population))
        if scores[other] < scores[best]:
            best = other
    return population[best]


def roulette_selection(population, scores):
    """Every roster can be picked, but a roster with a lower (better) score has a bigger chance."""
    chances = []
    for score in scores:
        chances.append(1 / (1 + score))
    return random.choices(population, chances)[0]


# ---------------- crossover ----------------

def one_point_crossover(mother, father):
    """The first days come from the mother, the rest from the father."""
    days = len(mother[0])
    point = random.randint(1, days - 1)
    child = []
    for nurse in range(len(mother)):
        child.append(mother[nurse][:point] + father[nurse][point:])
    return child


def uniform_crossover(mother, father):
    """Every day (column) comes from the mother or from the father with the same chance."""
    child = []
    for nurse in range(len(mother)):
        child.append([])
    for day in range(len(mother[0])):
        parent = random.choice([mother, father])
        for nurse in range(len(mother)):
            child[nurse].append(parent[nurse][day])
    return child


# ---------------- mutation ----------------

def random_mutation(roster, mutation_rate):
    """Every cell gets a new random value with a small probability."""
    for nurse in range(len(roster)):
        for day in range(len(roster[0])):
            if random.random() < mutation_rate:
                roster[nurse][day] = random.choice(CHOICES)


def swap_mutation(roster, mutation_rate):
    """With a small probability a cell is swapped with the cell of another nurse on the same day."""
    for nurse in range(len(roster)):
        for day in range(len(roster[0])):
            if random.random() < mutation_rate:
                other = random.randrange(len(roster))
                roster[nurse][day], roster[other][day] = roster[other][day], roster[nurse][day]


# ---------------- the algorithm ----------------

def genetic_algorithm(days, generations, settings=DEFAULT, local_search=None):
    """Returns the best roster, and two lists for the plots:
    the best fitness and the average fitness of every generation.
    If local_search is given, it is used on every child (this makes it a memetic algorithm)."""
    size = settings["population"]
    population = []
    scores = []
    for i in range(size):
        roster = random_roster(days)
        population.append(roster)
        scores.append(fitness(roster))

    best_history = []
    average_history = []
    for generation in range(generations):
        children = []
        child_scores = []

        if settings["elitism"]:
            best = scores.index(min(scores))
            children.append(population[best])
            child_scores.append(scores[best])

        while len(children) < size:
            if settings["selection"] == "tournament":
                mother = tournament_selection(population, scores)
                father = tournament_selection(population, scores)
            else:
                mother = roulette_selection(population, scores)
                father = roulette_selection(population, scores)

            if settings["crossover"] == "one_point":
                child = one_point_crossover(mother, father)
            else:
                child = uniform_crossover(mother, father)

            if settings["mutation"] == "random":
                random_mutation(child, settings["mutation_rate"])
            else:
                swap_mutation(child, settings["mutation_rate"])

            score = fitness(child)
            if local_search is not None:
                score = local_search(child, score, settings["swap_tries"])
            children.append(child)
            child_scores.append(score)

        # survivor selection
        if settings["survivors"] == "children":
            population = children
            scores = child_scores
        else:
            # parents and children together, only the best ones survive
            everyone = population + children
            all_scores = scores + child_scores
            order = sorted(range(len(everyone)), key=lambda i: all_scores[i])
            population = []
            scores = []
            for i in order[:size]:
                population.append(everyone[i])
                scores.append(all_scores[i])

        best_history.append(min(scores))
        average_history.append(sum(scores) / size)

    best = scores.index(min(scores))
    return population[best], best_history, average_history
