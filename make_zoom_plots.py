"""
make_zoom_plots.py

Makes zoomed graphs of the packet size experiments, to show clearly
where the RTS/CTS off and on lines cross (needed for Exp 2 and Exp 4).

Each image has 4 graphs:
  Top row    : THROUGHPUT
      Left : RTS/CTS off (red) and on (blue)
      Right: difference (on minus off). Above 0 = RTS/CTS is better.
  Bottom row : AVERAGE DELAY
      Left : RTS/CTS off (red) and on (blue)
      Right: difference (on minus off). Below 0 = RTS/CTS is better
             (lower delay is better).

The difference graphs make small gaps easy to see, even when the two
lines on the left look like they land on the same point.
Where a difference line touches zero is the crossing point.

Run this after run_experiments.py (it reads the zoom CSV files in results/):
    Windows:  python make_zoom_plots.py
    Mac:      python3 make_zoom_plots.py

Add "show" to also open the graphs on screen:
    python make_zoom_plots.py show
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

ZOOM_EXPERIMENTS = [
    {"name": "exp2_zoom_hidden",
     "title": "Zoom, hidden terminals present: packet size (10 stations)"},
    {"name": "exp4_zoom_nohidden",
     "title": "Zoom, no hidden terminals: packet size (10 stations)"},
]


def read_results(file_path):
    """Returns the packet sizes, and the throughput and delay lists for RTS off and on."""
    data = {}
    data["sizes"] = []
    data["throughput_off"] = []
    data["throughput_on"] = []
    data["delay_off"] = []
    data["delay_on"] = []

    with open(file_path, "r") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row["rts"] == "off":
                data["sizes"].append(float(row["value"]))
                data["throughput_off"].append(float(row["throughput_mbps"]))
                data["delay_off"].append(float(row["avg_delay_ms"]))
            else:
                data["throughput_on"].append(float(row["throughput_mbps"]))
                data["delay_on"].append(float(row["avg_delay_ms"]))

    return data


def find_crossing(sizes, differences):
    """Returns the estimated crossing size, or None if the lines never cross."""
    for i in range(len(sizes) - 1):
        d1 = differences[i]
        d2 = differences[i + 1]
        if (d1 < 0 and d2 >= 0) or (d1 >= 0 and d2 < 0):
            return sizes[i] + (0 - d1) * (sizes[i + 1] - sizes[i]) / (d2 - d1)
    return None


def draw_metric(axis_lines, axis_diff, sizes, off_values, on_values,
                y_label, metric_name, diff_title, experiment_name):
    """Draws one metric: the two lines on the left, the difference on the right."""
    differences = []
    for i in range(len(sizes)):
        differences.append(on_values[i] - off_values[i])

    crossing = find_crossing(sizes, differences)

    # Left graph: the two lines
    axis_lines.plot(sizes, off_values, marker="o", color="red", label="RTS/CTS off")
    axis_lines.plot(sizes, on_values, marker="s", color="blue", label="RTS/CTS on")
    axis_lines.set_xlabel("Packet size (bytes)")
    axis_lines.set_ylabel(y_label)
    axis_lines.set_title(metric_name)
    axis_lines.grid(True)
    axis_lines.legend()

    # Right graph: the difference, with a zero line
    axis_diff.plot(sizes, differences, marker="o", color="purple",
                   label="RTS/CTS on minus off")
    axis_diff.axhline(0, color="black", linewidth=1)
    axis_diff.set_xlabel("Packet size (bytes)")
    axis_diff.set_ylabel("Difference (" + y_label + ")")
    axis_diff.set_title(diff_title)
    axis_diff.grid(True)

    # Mark the crossing point on both graphs
    if crossing is not None:
        axis_lines.axvline(crossing, color="gray", linestyle="--")
        axis_diff.axvline(crossing, color="gray", linestyle="--",
                          label="Crossing at about " + str(round(crossing)) + " bytes")
        print(experiment_name, metric_name, "crossing at about", round(crossing), "bytes")
    else:
        print(experiment_name, metric_name, "no crossing found in this range")

    axis_diff.legend()


def make_one_image(experiment):
    """Makes and saves the zoom image for one experiment."""
    csv_path = os.path.join(RESULTS_FOLDER, experiment["name"] + ".csv")

    if not os.path.exists(csv_path):
        print("Skipping", experiment["name"], "(CSV not found. Run run_experiments.py first)")
        return

    data = read_results(csv_path)

    figure, axes = plt.subplots(2, 2, figsize=(13, 9))

    # Top row: throughput (higher is better)
    draw_metric(axes[0][0], axes[0][1], data["sizes"],
                data["throughput_off"], data["throughput_on"],
                "Throughput (Mbps)", "Throughput",
                "Throughput difference (above 0 = RTS/CTS is better)",
                experiment["name"])

    # Bottom row: average delay (lower is better)
    draw_metric(axes[1][0], axes[1][1], data["sizes"],
                data["delay_off"], data["delay_on"],
                "Average delay (ms)", "Average delay",
                "Delay difference (below 0 = RTS/CTS is better)",
                experiment["name"])

    figure.suptitle(experiment["title"])
    figure.tight_layout()

    image_path = os.path.join(RESULTS_FOLDER, experiment["name"] + ".png")
    figure.savefig(image_path, dpi=120)
    print("Saved:", image_path)

    if "show" not in sys.argv:
        plt.close(figure)


def main():
    for experiment in ZOOM_EXPERIMENTS:
        make_one_image(experiment)

    if "show" in sys.argv:
        plt.show()

    print("Done.")


if __name__ == "__main__":
    main()