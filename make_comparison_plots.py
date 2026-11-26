"""
make_comparison_plots.py

Makes the extra graphs requested after the Milestone 2 demo:

  1. comparison_throughput_rts_on.png
       All experiments with RTS/CTS ON, drawn as lines on the same graph.
  2. comparison_delay_rts_on.png
       Same, for average delay.
  3. collision_rate.png
       Collision rate on its own (RTS/CTS off AND on), for a separate discussion.

Left graph  = varying number of stations (Exp1 and Exp3)
Right graph = varying packet size        (Exp2 and Exp4)

Run this after run_experiments.py (it reads the CSV files in results/):
    Windows:  python make_comparison_plots.py
    Mac:      python3 make_comparison_plots.py

Add "show" to also open the graphs on screen:
    python make_comparison_plots.py show
"""

import csv
import os
import sys

import matplotlib
if "show" not in sys.argv:
    matplotlib.use("Agg")   # save-only mode, no window needed
import matplotlib.pyplot as plt


BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
RESULTS_FOLDER = os.path.join(BASE_FOLDER, "results")

# Each line is: (experiment name, RTS mode, label, color, marker, line style)

# Only RTS/CTS ON lines (for the throughput and delay comparisons)
STATION_LINES_ON = [
    ("exp1_stations_hidden",   "on", "Exp1: hidden terminals",    "red",   "o", "-"),
    ("exp3_stations_nohidden", "on", "Exp3: no hidden terminals", "green", "s", "-"),
]
SIZE_LINES_ON = [
    ("exp2_size_hidden",     "on", "Exp2: hidden terminals",    "red",   "o", "-"),
    ("exp4_size_nohidden",   "on", "Exp4: no hidden terminals", "green", "s", "-"),
]

# RTS/CTS OFF and ON lines (for the collision rate discussion)
STATION_LINES_ALL = [
    ("exp1_stations_hidden",   "off", "Hidden, RTS/CTS off",    "red",   "o", "-"),
    ("exp1_stations_hidden",   "on",  "Hidden, RTS/CTS on",     "red",   "s", "--"),
    ("exp3_stations_nohidden", "off", "No hidden, RTS/CTS off", "green", "o", "-"),
    ("exp3_stations_nohidden", "on",  "No hidden, RTS/CTS on",  "green", "s", "--"),
]
SIZE_LINES_ALL = [
    ("exp2_size_hidden",   "off", "Hidden, RTS/CTS off",    "red",   "o", "-"),
    ("exp2_size_hidden",   "on",  "Hidden, RTS/CTS on",     "red",   "s", "--"),
    ("exp4_size_nohidden", "off", "No hidden, RTS/CTS off", "green", "o", "-"),
    ("exp4_size_nohidden", "on",  "No hidden, RTS/CTS on",  "green", "s", "--"),
]


def read_results(experiment_name, mode):
    """Reads one results CSV. Returns the x values and the metric lists for one RTS mode."""
    file_path = os.path.join(RESULTS_FOLDER, experiment_name + ".csv")

    x_values = []
    throughput = []
    collision = []
    delay = []

    with open(file_path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["rts"] != mode:
                continue
            x_values.append(float(row["value"]))
            throughput.append(float(row["throughput_mbps"]))
            collision.append(float(row["collision_rate"]))
            delay.append(float(row["avg_delay_ms"]))

    data = {}
    data["throughput_mbps"] = throughput
    data["collision_rate"] = collision
    data["avg_delay_ms"] = delay
    return x_values, data


def draw_lines(axis, lines, column):
    """Draws every line in the list on one graph."""
    for line in lines:
        experiment_name = line[0]
        mode = line[1]
        label = line[2]
        color = line[3]
        marker = line[4]
        style = line[5]

        x_values, data = read_results(experiment_name, mode)
        axis.plot(x_values, data[column], color=color, marker=marker,
                  linestyle=style, label=label)

    axis.grid(True)
    axis.legend()


def make_image(figure_title, column, y_label, left_lines, right_lines, file_name):
    """Makes one image with two graphs side by side and saves it."""
    figure, axes = plt.subplots(1, 2, figsize=(13, 4.5))

    # Left graph: number of stations on the x axis
    draw_lines(axes[0], left_lines, column)
    axes[0].set_xlabel("Number of stations")
    axes[0].set_ylabel(y_label)
    axes[0].set_title("Varying number of stations (1500-byte packets)")

    # Right graph: packet size on the x axis
    draw_lines(axes[1], right_lines, column)
    axes[1].set_xlabel("Packet size (bytes)")
    axes[1].set_ylabel(y_label)
    axes[1].set_title("Varying packet size (10 stations)")

    figure.suptitle(figure_title)
    figure.tight_layout()

    image_path = os.path.join(RESULTS_FOLDER, file_name)
    figure.savefig(image_path, dpi=120)
    print("Saved:", image_path)

    if "show" not in sys.argv:
        plt.close(figure)


def all_csv_files_exist():
    """Checks that the four CSV files from run_experiments.py are there."""
    names = ["exp1_stations_hidden", "exp2_size_hidden",
             "exp3_stations_nohidden", "exp4_size_nohidden"]
    all_found = True
    for name in names:
        path = os.path.join(RESULTS_FOLDER, name + ".csv")
        if not os.path.exists(path):
            print("Missing:", path)
            all_found = False
    return all_found


def main():
    if not all_csv_files_exist():
        print("Run run_experiments.py first.")
        return

    make_image("Throughput with RTS/CTS ON (all experiments)",
               "throughput_mbps", "Throughput (Mbps)",
               STATION_LINES_ON, SIZE_LINES_ON,
               "comparison_throughput_rts_on.png")

    make_image("Average delay with RTS/CTS ON (all experiments)",
               "avg_delay_ms", "Average delay (ms)",
               STATION_LINES_ON, SIZE_LINES_ON,
               "comparison_delay_rts_on.png")

    make_image("Collision rate (RTS/CTS off vs on, hidden vs no hidden)",
               "collision_rate", "Collision rate (%)",
               STATION_LINES_ALL, SIZE_LINES_ALL,
               "collision_rate.png")

    if "show" in sys.argv:
        plt.show()

    print("Done.")


if __name__ == "__main__":
    main()
