# rules.py
# Checks a roster against the hard and soft constraints and gives it a score.
#
# A roster is a table (list of lists): roster[nurse][day] is "D", "N", "C" or "-".

from data import NURSES, SHIFTS, OFF, DAY_NAMES, MIN_NURSES
from data import MAX_SHIFTS_PER_WEEK, MAX_NIGHTS_IN_ROW, HARD_PENALTY


def count_hard(roster):
    """Returns how many times the hard constraints are broken (0 = valid roster)."""
    nurses = len(roster)
    days = len(roster[0])
    broken = 0

    for day in range(days):
        # 1) enough nurses on every shift
        for shift in SHIFTS:
            working = 0
            for nurse in range(nurses):
                if roster[nurse][day] == shift:
                    working += 1
            if working < MIN_NURSES[shift]:
                broken += MIN_NURSES[shift] - working

        # 2) at least one senior nurse on the day shift
        senior_found = False
        for nurse in range(nurses):
            if roster[nurse][day] == "D" and NURSES[nurse][1] == "senior":
                senior_found = True
        if not senior_found:
            broken += 1

    for nurse in range(nurses):
        # 3) rest after a night shift: next day must be night again or off
        for day in range(days - 1):
            if roster[nurse][day] == "N" and roster[nurse][day + 1] in ["D", "C"]:
                broken += 1

        # 4) not more than 5 shifts in one week
        for week_start in range(0, days, 7):
            worked = 0
            for day in range(week_start, min(week_start + 7, days)):
                if roster[nurse][day] != OFF:
                    worked += 1
            if worked > MAX_SHIFTS_PER_WEEK:
                broken += worked - MAX_SHIFTS_PER_WEEK

    return broken


def count_soft(roster):
    """Returns the soft penalty (lower is better)."""
    nurses = len(roster)
    days = len(roster[0])
    penalty = 0

    # 1) preferences: a nurse works on a day she wanted off
    for nurse in range(nurses):
        wanted_off = NURSES[nurse][2]
        for day in range(days):
            if roster[nurse][day] != OFF and day % 7 in wanted_off:
                penalty += 1

    # 2) too many night shifts in a row
    for nurse in range(nurses):
        nights_in_row = 0
        for day in range(days):
            if roster[nurse][day] == "N":
                nights_in_row += 1
                if nights_in_row > MAX_NIGHTS_IN_ROW:
                    penalty += 1
            else:
                nights_in_row = 0

    # 3) workload balance: difference between the busiest and the least busy nurse
    shifts_per_nurse = []
    for nurse in range(nurses):
        shifts_per_nurse.append(days - roster[nurse].count(OFF))
    penalty += max(shifts_per_nurse) - min(shifts_per_nurse)

    return penalty


def fitness(roster):
    """The score of a roster. Lower is better. Hard constraints weigh much more than soft ones."""
    return HARD_PENALTY * count_hard(roster) + count_soft(roster)


def print_roster(roster):
    days = len(roster[0])
    header = "              "
    for day in range(days):
        header += DAY_NAMES[day % 7] + " "
    print(header)
    for nurse in range(len(roster)):
        name = NURSES[nurse][0] + " (" + NURSES[nurse][1][0].upper() + ")"
        line = name.ljust(14)
        for day in range(days):
            line += roster[nurse][day] + "  "
        print(line + "  shifts: " + str(days - roster[nurse].count(OFF)))
    print("hard constraints broken:", count_hard(roster), "  soft penalty:", count_soft(roster))
