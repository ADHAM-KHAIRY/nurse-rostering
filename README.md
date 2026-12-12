# Hospital Nurse Rostering

AI310 / CS361 project 18: backtracking search, a genetic algorithm and a memetic algorithm.

A ward with 8 nurses (3 senior, 5 junior) and three shifts: D = day, N = night, C = on-call, - = off.

## Folder structure

```
nurse-rostering/
├── README.md
├── Report.pdf            the documentation
├── requirements.txt
├── web.py                run this: the web interface (Flask)
├── main.py               run this: console version, the three algorithms once
├── experiments.py        run this: the experiments of the report
├── data.py               the nurses, their wishes and the limits
├── rules.py              counts broken hard / soft constraints, fitness, prints a roster
├── backtracking.py       backtracking search (valid roster, hard constraints only)
├── genetic.py            genetic algorithm (selection, crossover, mutation, survivors, elitism)
├── memetic.py            genetic algorithm + swap local search
├── templates/
│   └── index.html        the web page
├── plots/                made by experiments.py
│   ├── ga_plot.png       GA fitness across the generations
│   ├── ma_plot.png       MA fitness across the generations
│   ├── compare_quality.png
│   └── compare_time.png
└── diagrams/             block diagram, flowcharts, use-case diagram, screenshot (used in the report)
```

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
| Abdelrahman Samy Zein El Abdein | hard | `genetic.py` (selection, crossover, mutation, survivors, elitism), flowchart, report section 6.4, paper [3] |
| Hamza Waleed Mohammed | hard | `backtracking.py`, states / actions / state space, flowchart, experiment 1, report sections 6.1 and 6.2, paper [6] |
| Al Baraa Mohammed Mahmoad | middle | `memetic.py` (local search), `web.py` + `templates/index.html` (web interface), report sections 2 and 6.5, paper [4] |
| Belal Mohammed Ramadan | middle | `rules.py` (constraints, encoding, fitness), report sections 1, 3 and 6.3, paper [1] |
| Belal Ahmed Mohammed | middle | `experiments.py`, plots, analysis, report sections 6.6, 6.7 and 7, paper [2] |
| Adham Khairy Ramadan | easy | `data.py`, `main.py`, report section 5 (dataset), paper [5] |

Every member also reviewed one paper of the literature review (report section 4).
