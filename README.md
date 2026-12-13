# Hospital Nurse Rostering

AI310 / CS361 project 18: backtracking search, a genetic algorithm and a memetic algorithm.

A ward with 8 nurses (3 senior, 5 junior) and three shifts: D = day, N = night, C = on-call, - = off.

## Folder structure

```
nurse-rostering/
├── README.md
├── Report.pdf            the documentation
├── Literature_Review_Papers.pdf   one page for each of the six papers of the literature review
├── requirements.txt
├── web.py                run this: the web interface (Flask), two pages
├── main.py               run this: console version, the three algorithms once
├── experiments.py        run this: all the experiments of the report (also used by the web page)
├── data.py               the nurses, their wishes and the limits
├── rules.py              counts broken hard / soft constraints, fitness, prints a roster
├── backtracking.py       backtracking search (valid roster, hard constraints only)
├── genetic.py            genetic algorithm (selection, crossover, mutation, survivors, elitism)
├── memetic.py            genetic algorithm + swap local search
├── templates/
│   ├── index.html        page 1: run one algorithm
│   └── experiments.html  page 2: run one experiment
├── plots/                made by experiments.py
│   ├── convergence_curve_genetic_algorithm.png        line chart: GA fitness across the generations
│   ├── convergence_curve_memetic_algorithm.png        line chart: MA fitness across the generations
│   ├── bar_chart_solution_quality_comparison.png      average fitness of backtracking / GA / MA
│   └── bar_chart_execution_time_comparison.png        time per run of backtracking / GA / MA
└── diagrams/             used in the report
    ├── block_diagram_system_data_flow.png             main parts of the system and the data flow
    ├── module_dependency_diagram_project_files.png    which file uses which file
    ├── flowchart_backtracking_search.png
    ├── flowchart_genetic_algorithm.png
    ├── flowchart_memetic_algorithm.png                 with the local search step
    ├── uml_use_case_diagram.png                        what the user can do
    ├── screenshot_web_interface.png
    └── screenshot_experiments_page.png
```

## Run

```
pip install matplotlib flask
python web.py          # then open http://127.0.0.1:5000 in the browser (page "Experiments" runs one experiment)
python main.py
python experiments.py
```

## Team

| Member | Part |
|---|---|
| Abdelrahman Samy Zein El Abdein | `genetic.py` (selection, crossover, mutation, survivors, elitism), flowchart, report section 6.4, paper [3] |
| Hamza Waleed Mohammed | `backtracking.py`, states / actions / state space, flowchart, experiment 1, report sections 6.1 and 6.2, paper [6] |
| Al Baraa Mohammed Mahmoad | `memetic.py` (local search), `web.py` + `templates/` (web interface, two pages), report sections 2 and 6.5, paper [4] |
| Belal Mohammed Ramadan | `rules.py` (constraints, encoding, fitness), report sections 1, 3 and 6.3, paper [1] |
| Belal Ahmed Mohammed | `experiments.py`, plots, analysis, report sections 6.6, 6.7 and 7, paper [2] |
| Adham Khairy Ramadan | `data.py`, `main.py`, report section 5 (dataset), paper [5] |

Every member also reviewed one paper of the literature review (report section 4).
