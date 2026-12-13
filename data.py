# data.py
# The hospital ward that we schedule. This small data set was written by us.

SHIFTS = ["D", "N", "C"]         # D = day shift, N = night shift, C = on-call
OFF = "-"                        # day off
CHOICES = ["D", "N", "C", "-"]   # everything a nurse can have on one day

DAY_NAMES = ["Sa", "Su", "Mo", "Tu", "We", "Th", "Fr"]   # the week starts on Saturday

# Every nurse (named after Harry Potter characters): name, level, and the week days she would like to have off
# (0 = Saturday, 1 = Sunday, ... 6 = Friday).
NURSES = [
    ["Poppy",    "senior", [6]],
    ["Minerva",  "senior", [5, 6]],
    ["Severus",  "senior", [0]],
    ["Harry",    "junior", [6]],
    ["Ron",      "junior", [5, 6]],
    ["Hermione", "junior", [2, 6]],
    ["Neville",  "junior", [3]],
    ["Luna",     "junior", [0, 6]],
]

# ---- hard constraints (must never be broken) ----
MIN_NURSES = {"D": 2, "N": 1, "C": 1}   # nurses needed on every shift, every day
MAX_SHIFTS_PER_WEEK = 5                 # a nurse rests at least 2 days a week
# Also: every day shift needs at least one senior nurse,
# and after a night shift a nurse cannot work a day or on-call shift the next day.

# ---- soft constraints (nice to have) ----
MAX_NIGHTS_IN_ROW = 2                   # more nights in a row than this is bad

# one broken hard constraint costs this much in the fitness
HARD_PENALTY = 1000
