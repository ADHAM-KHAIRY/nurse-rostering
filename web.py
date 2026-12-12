# web.py
# Web interface of the program (made with Flask).
#     python web.py        then open http://127.0.0.1:5000 in the browser
#
# Page 1 (/): a form with the inputs. When the user presses Run, the chosen
# algorithm runs here and the page shows the roster, its score and the plot.
# Page 2 (/experiments): runs one experiment of experiments.py and shows
# its table, its log lines and bar charts.

import base64
import contextlib
import io
import random
import time

import matplotlib
matplotlib.use("Agg")            # draw the plot to a picture, not to a window
import matplotlib.pyplot as plt
from flask import Flask, render_template, request

import backtracking
from backtracking import backtracking as backtracking_search
from genetic import genetic_algorithm, DEFAULT
from memetic import memetic_algorithm
from data import NURSES, DAY_NAMES, OFF
from rules import count_hard, count_soft, fitness
import experiments

app = Flask(__name__)

# the values shown in the form when the page is opened
START_FORM = {
    "algorithm": "Memetic", "weeks": "2", "seed": "1", "generations": "300",
    "population": "50", "mutation_rate": "0.01", "selection": "tournament",
    "crossover": "one_point", "mutation": "random", "survivors": "children",
    "elitism": "on", "swap_tries": "3",
}

# the same for the experiments page
START_EXPERIMENT_FORM = {"experiment": "1", "group": "Parent selection", "weeks": "2", "runs": "3"}


def make_plot(name, best_history, average_history):
    """Draws the fitness across the generations and returns the picture as text for the page."""
    plt.figure(figsize=(8, 3.2))
    plt.plot(best_history, label="best roster")
    plt.plot(average_history, label="average of the population")
    plt.yscale("log")
    plt.xlabel("generation")
    plt.ylabel("fitness (lower is better)")
    plt.title(name + " algorithm: fitness across the generations")
    plt.legend()
    plt.tight_layout()
    picture = io.BytesIO()
    plt.savefig(picture, format="png", dpi=110)
    plt.close()
    return base64.b64encode(picture.getvalue()).decode()


def make_bar_chart(names, values, ylabel, title, log_scale):
    """Draws a bar chart (one bar for every name) and returns the picture as text for the page."""
    colors = []
    for name in names:
        if name.startswith("GA"):
            colors.append("tab:blue")
        elif name.startswith("MA"):
            colors.append("tab:orange")
        else:
            colors.append("tab:green")
    labels = []
    for value in values:
        if value < 0.001:
            labels.append("< 0.001")
        else:
            labels.append(str(round(value, 2)))
    plt.figure(figsize=(8, 3.4))
    bars = plt.bar(names, values, color=colors)
    plt.bar_label(bars, labels=labels)
    if log_scale:
        plt.yscale("log")
    plt.ylabel(ylabel)
    plt.title(title)
    plt.xticks(fontsize=8)
    plt.margins(y=0.2)
    plt.tight_layout()
    picture = io.BytesIO()
    plt.savefig(picture, format="png", dpi=110)
    plt.close()
    return base64.b64encode(picture.getvalue()).decode()


@app.route("/", methods=["GET", "POST"])
def home():
    if request.method == "GET":
        return render_template("index.html", form=START_FORM)

    form = request.form

    # ---- read and check the inputs ----
    try:
        weeks = int(form["weeks"])
        seed = int(form["seed"])
        generations = int(form["generations"])
        population = int(form["population"])
        mutation_rate = float(form["mutation_rate"])
        swap_tries = int(form["swap_tries"])
    except ValueError:
        return render_template("index.html", form=form, error="Please type numbers in all the boxes.")
    if weeks < 1 or weeks > 4:
        return render_template("index.html", form=form, error="Weeks must be 1 to 4.")
    if generations < 1 or generations > 5000 or population < 2 or population > 500:
        return render_template("index.html", form=form, error="Generations must be 1 to 5000 and population 2 to 500.")
    if mutation_rate < 0 or mutation_rate > 1 or swap_tries < 0 or swap_tries > 20:
        return render_template("index.html", form=form, error="Mutation rate must be 0 to 1 and swaps per child 0 to 20.")

    settings = dict(DEFAULT)
    settings["population"] = population
    settings["mutation_rate"] = mutation_rate
    settings["selection"] = form["selection"]
    settings["crossover"] = form["crossover"]
    settings["mutation"] = form["mutation"]
    settings["survivors"] = form["survivors"]
    settings["elitism"] = "elitism" in form      # a checkbox is only sent when it is ticked
    settings["swap_tries"] = swap_tries

    # ---- run the algorithm ----
    random.seed(seed)
    days = weeks * 7
    name = form["algorithm"]
    start = time.time()
    plot = None
    if name == "Backtracking":
        roster = backtracking_search(days)
    elif name == "Genetic":
        roster, best_history, average_history = genetic_algorithm(days, generations, settings)
        plot = make_plot(name, best_history, average_history)
    else:
        roster, best_history, average_history = memetic_algorithm(days, generations, settings)
        plot = make_plot(name, best_history, average_history)
    seconds = round(time.time() - start, 2)

    if roster is None:
        return render_template("index.html", form=form, error="Backtracking: no valid roster exists.")

    # ---- prepare the outputs for the page ----
    day_names = []
    for day in range(days):
        day_names.append(DAY_NAMES[day % 7])
    rows = []
    for nurse in range(len(roster)):
        rows.append({
            "name": NURSES[nurse][0] + " (" + NURSES[nurse][1] + ")",
            "shifts": roster[nurse],
            "total": days - roster[nurse].count(OFF),
        })

    return render_template("index.html", form=form, name=name, seconds=seconds, day_names=day_names, rows=rows,
                           hard=count_hard(roster), soft=count_soft(roster), fitness=fitness(roster),
                           steps=backtracking.steps, backtracks=backtracking.backtracks, plot=plot)


@app.route("/experiments", methods=["GET", "POST"])
def experiments_page():
    groups = list(experiments.SETTINGS_TO_TEST)      # the choices of experiment 3
    if request.method == "GET":
        return render_template("experiments.html", form=START_EXPERIMENT_FORM, groups=groups)

    form = request.form

    # ---- read and check the inputs ----
    try:
        weeks = int(form["weeks"])
        runs = int(form["runs"])
    except ValueError:
        return render_template("experiments.html", form=form, groups=groups, error="Please type numbers in all the boxes.")
    if weeks < 1 or weeks > 4 or runs < 1 or runs > 10:
        return render_template("experiments.html", form=form, groups=groups, error="Weeks must be 1 to 4 and runs 1 to 10.")
    if form["experiment"] not in ["1", "2", "3"] or form["group"] not in groups:
        return render_template("experiments.html", form=form, groups=groups, error="Please choose an experiment and a setting from the lists.")
    days = weeks * 7

    # ---- run the experiment ----
    # experiments.py prints its lines with print(); here they are collected in "log" to show them on the page
    log = io.StringIO()
    start = time.time()
    plots = []
    with contextlib.redirect_stdout(log):
        if form["experiment"] == "1":
            title = "Experiment 1: backtracking search, fixed nurse order against least-busy nurse first"
            header = ["Days", "Nurse order", "Hard broken", "Soft penalty", "Steps", "Backtracks", "Seconds"]
            rows = experiments.experiment_1()
            names = []
            steps = []
            for row in rows:
                names.append(str(row[0]) + " days\n" + row[1].replace(" nurse", ""))
                steps.append(row[4])
            plots.append(make_bar_chart(names, steps, "steps (log scale)", "Steps of the backtracking search", True))
        else:
            header = ["Test", "Average fitness", "Best", "Worst", "Valid runs", "Seconds per run"]
            if form["experiment"] == "2":
                title = "Experiment 2: GA against MA with the same amount of work, " + str(days) + " days, runs: " + str(runs)
                rows, quality, times = experiments.experiment_2(days, runs)
                names = ["Backtracking", "GA 1200 generations", "MA 300 generations"]
                # log scale when a broken hard constraint makes one bar very high
                plots.append(make_bar_chart(names, quality, "average fitness (lower is better)",
                                            "Quality of the rosters", max(quality) >= 100))
                plots.append(make_bar_chart(names, times, "seconds per run (log scale)", "Execution time", True))
            else:
                title = "Experiment 3: effect of " + form["group"].lower() + ", " + str(days) + " days, runs: " + str(runs)
                rows = experiments.experiment_3(form["group"], days, runs)
                names = []
                averages = []
                for row in rows:
                    names.append(row[0].replace(" ", "\n").replace("=", "\n= "))
                    averages.append(row[1])
                plots.append(make_bar_chart(names, averages, "average fitness (lower is better)",
                                            "Effect of " + form["group"].lower(), max(averages) >= 100))
            for row in rows:
                row[1] = round(row[1], 1)
                row[5] = round(row[5], 2)
    seconds = round(time.time() - start, 1)
    print(log.getvalue(), end="")        # show the lines in the console too

    return render_template("experiments.html", form=form, groups=groups, title=title, header=header, rows=rows,
                           plots=plots, seconds=seconds, log=log.getvalue())


if __name__ == "__main__":
    app.run()
