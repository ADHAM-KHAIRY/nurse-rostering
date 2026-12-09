# backtracking.py
# Backtracking search: finds a roster that breaks no hard constraint.
#
# Every day has 4 places to fill: day shift (senior), day shift, night shift, on-call.
# We fill the places one after the other. For each place we try the nurses one by one.
# If a nurse breaks a rule we try the next nurse. If no nurse fits, we go back
# to the place before and change the nurse there (this is the "backtracking").

from data import NURSES, OFF, MIN_NURSES, MAX_SHIFTS_PER_WEEK

steps = 0        # how many times we put a nurse in a place
backtracks = 0   # how many times we had to go back


def make_places():
    """The places of one day, for example ["D", "D", "N", "C"]."""
    places = []
    for shift in ["D", "N", "C"]:
        for i in range(MIN_NURSES[shift]):
            places.append(shift)
    return places


def can_work(roster, nurse, day, place, shift):
    """Checks all hard constraints for putting this nurse on this shift."""
    # already has a shift today
    if roster[nurse][day] != OFF:
        return False
    # the first place of the day is the day shift that needs a senior nurse
    if place == 0 and NURSES[nurse][1] != "senior":
        return False
    # rest after a night shift
    if day > 0 and roster[nurse][day - 1] == "N" and shift != "N":
        return False
    # not more than 5 shifts in this week
    week_start = day - day % 7
    worked = 0
    for d in range(week_start, day):
        if roster[nurse][d] != OFF:
            worked += 1
    if worked >= MAX_SHIFTS_PER_WEEK:
        return False
    return True


def fill(roster, day, place, places, sort_nurses):
    global steps, backtracks
    days = len(roster[0])
    if day == days:
        return True                      # every day is filled: solution found
    if place == len(places):
        return fill(roster, day + 1, 0, places, sort_nurses)   # go to the next day

    shift = places[place]
    order = list(range(len(roster)))
    if sort_nurses:
        # heuristic: try the nurse who worked the least so far first
        order.sort(key=lambda nurse: days - roster[nurse].count(OFF))

    for nurse in order:
        if can_work(roster, nurse, day, place, shift):
            roster[nurse][day] = shift
            steps += 1
            if fill(roster, day, place + 1, places, sort_nurses):
                return True
            roster[nurse][day] = OFF     # undo and try the next nurse
            backtracks += 1
    return False                         # nobody fits here: go back


def backtracking(days, sort_nurses=True):
    """Returns a valid roster, or None if there is none."""
    global steps, backtracks
    steps = 0
    backtracks = 0
    roster = []
    for nurse in range(len(NURSES)):
        roster.append([OFF] * days)
    if fill(roster, 0, 0, make_places(), sort_nurses):
        return roster
    return None
