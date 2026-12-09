# memetic.py
# Memetic algorithm = genetic algorithm + local search on every child.
#
# The local search swaps the shifts of two nurses with the same level on one day.
# The swap is kept only if the roster does not get worse.

import random

from data import NURSES
from rules import fitness
from genetic import genetic_algorithm, DEFAULT


def swap_local_search(roster, score, tries):
    """Tries a few swaps on the roster (changes it in place) and returns its new score."""
    days = len(roster[0])
    for i in range(tries):
        day = random.randrange(days)
        first = random.randrange(len(roster))

        # nurses with the same level (senior / junior) as the first nurse
        same_level = []
        for nurse in range(len(roster)):
            if nurse != first and NURSES[nurse][1] == NURSES[first][1]:
                same_level.append(nurse)
        second = random.choice(same_level)

        # swap their shifts on this day
        roster[first][day], roster[second][day] = roster[second][day], roster[first][day]
        new_score = fitness(roster)
        if new_score <= score:
            score = new_score        # keep the swap
        else:
            # worse: swap back
            roster[first][day], roster[second][day] = roster[second][day], roster[first][day]
    return score


def memetic_algorithm(days, generations, settings=DEFAULT):
    return genetic_algorithm(days, generations, settings, swap_local_search)
