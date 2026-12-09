# Hospital Nurse Rostering

AI310 / CS361 project 18: backtracking search, a genetic algorithm and a memetic algorithm.

A ward with 8 nurses (3 senior, 5 junior) and three shifts: D = day, N = night, C = on-call, - = off.

## Files

| File | What it does |
|---|---|
| `data.py` | the nurses, their wishes and the limits |
| `rules.py` | counts broken hard / soft constraints, fitness, prints a roster |
| `backtracking.py` | backtracking search (valid roster, hard constraints only) |
| `genetic.py` | genetic algorithm (selection, crossover, mutation, survivors, elitism) |
| `memetic.py` | genetic algorithm + swap local search |
| `web.py` | the web interface (Flask): inputs, roster, score and plot |
| `templates/index.html` | the web page |
| `main.py` | console version: runs the three algorithms once |
| `experiments.py` | the experiments of the report, saves the plots (`ga_plot.png`, `ma_plot.png`, `compare_quality.png`, `compare_time.png`) |
| `Report.pdf` | the documentation |
| `diagrams/` | block diagram, flowcharts, use-case diagram and the screenshot used in the report |

## Run

```
pip install matplotlib flask
python web.py          # then open http://127.0.0.1:5000 in the browser
python main.py
python experiments.py
```

## Team

| Member | Level | Part |
|---|---|---|
| Abdo | hard | `genetic.py` (selection, crossover, mutation, survivors, elitism), flowchart, report section 6.4 |
| Hamza | hard | `backtracking.py`, states / actions / state space, flowchart, experiment 1, report sections 6.1 and 6.2 |
| Baraa | middle | `memetic.py` (local search), `web.py` + `templates/index.html` (web interface), report sections 2 and 6.5 |
| Belal | middle | `rules.py` (constraints, encoding, fitness), report sections 1, 3 and 6.3 |
| Belal soc tier -2 | middle | `experiments.py`, plots, analysis, report sections 4, 6.6, 6.7 and 7 |
| Adham | easy | `data.py`, `main.py`, report section 5 (dataset) |
