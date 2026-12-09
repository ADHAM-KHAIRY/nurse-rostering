# data.py
# The hospital ward that we schedule. This small data set was written by us.

SHIFTS = ["D", "N", "C"]         # D = day shift, N = night shift, C = on-call
OFF = "-"                        # day off
CHOICES = ["D", "N", "C", "-"]   # everything a nurse can have on one day

DAY_NAMES = ["Sa", "Su", "Mo", "Tu", "We", "Th", "Fr"]   # the week starts on Saturday

# Every nurse: name, level, and the week days she would like to have off
# (0 = Saturday, 1 = Sunday, ... 6 = Friday).
NURSES = [
    ["Mona",  "senior", [6]],
    ["Omar",  "senior", [5, 6]],
    ["Hala",  "senior", [0]],
    ["Sara",  "junior", [6]],
    ["Karim", "junior", [5, 6]],
    ["Nour",  "junior", [2, 6]],
    ["Ali",   "junior", [3]],
    ["Laila", "junior", [0, 6]],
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
