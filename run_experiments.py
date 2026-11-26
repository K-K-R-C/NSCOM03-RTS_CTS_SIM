"""
run_experiments.py

Runs the simulations for the project and saves the results as CSV files
in the "results" folder. Each setting is run several times and averaged.

How to run:
    Windows:  python run_experiments.py
    Mac:      python3 run_experiments.py

    Quick mode (for a fast live demo):
    Windows:  python run_experiments.py quick
    Mac:      python3 run_experiments.py quick

Experiments:
    exp1_stations_hidden   : vary number of stations, hidden terminals PRESENT
    exp2_size_hidden       : vary packet size,        hidden terminals PRESENT
    exp3_stations_nohidden : vary number of stations, hidden terminals ABSENT
    exp4_size_nohidden     : vary packet size,        hidden terminals ABSENT
    exp2_zoom_hidden       : finer packet sizes (100 to 1500), hidden PRESENT
    exp4_zoom_nohidden     : finer packet sizes (1000 to 2500), hidden ABSENT

The zoom experiments are used to find the packet size where the
RTS/CTS off and on lines cross (the break-even point).

At the end, a text file results/summary.txt is saved with the numbers
needed to answer the teacher's questions.
"""

import csv
import os
import sys
import time

from simulator import run_simulation


# ---------------------------------------------------------------
# Settings you can change
# ---------------------------------------------------------------
NUM_RUNS = 3          # how many runs are averaged per setting
ZOOM_RUNS = 5         # more runs for the zoom experiments (less noise near the crossing)
SIM_TIME_S = 0.5      # simulated seconds per run

# Quick mode: fewer runs and shorter simulations (for the live demo)
if "quick" in sys.argv:
    NUM_RUNS = 2
    ZOOM_RUNS = 2
    SIM_TIME_S = 0.2

STATION_COUNTS = [2, 5, 10, 20, 30]
PACKET_SIZES = [100, 300, 500, 1000, 1500, 1750, 2000, 2300, 2500]

# Finer packet sizes for finding the crossing point
ZOOM_SIZES_HIDDEN = [100, 200, 300, 400, 500, 600, 700, 800, 900, 1000,
                     1100, 1200, 1300, 1400, 1500]
ZOOM_SIZES_NOHIDDEN = [1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700,
                       1800, 1900, 2000, 2100, 2200, 2300, 2400, 2500]

DEFAULT_STATIONS = 10     # used when packet size is the thing being varied
DEFAULT_PAYLOAD = 1500    # used when station count is the thing being varied

EXPERIMENTS = [
    {"name": "exp1_stations_hidden",   "vary": "stations", "values": STATION_COUNTS,       "hidden": True,  "runs": NUM_RUNS},
    {"name": "exp2_size_hidden",       "vary": "size",     "values": PACKET_SIZES,         "hidden": True,  "runs": NUM_RUNS},
    {"name": "exp3_stations_nohidden", "vary": "stations", "values": STATION_COUNTS,       "hidden": False, "runs": NUM_RUNS},
    {"name": "exp4_size_nohidden",     "vary": "size",     "values": PACKET_SIZES,         "hidden": False, "runs": NUM_RUNS},
    {"name": "exp2_zoom_hidden",       "vary": "size",     "values": ZOOM_SIZES_HIDDEN,    "hidden": True,  "runs": ZOOM_RUNS},
    {"name": "exp4_zoom_nohidden",     "vary": "size",     "values": ZOOM_SIZES_NOHIDDEN,  "hidden": False, "runs": ZOOM_RUNS},
]

# The values the teacher asked about (printed in the summary file)
FOCUS_VALUES = {
    "exp1_stations_hidden":   [5, 20],
    "exp2_size_hidden":       [100, 1500],
    "exp3_stations_nohidden": [2, 5, 10, 20, 30],
    "exp4_size_nohidden":     [1500, 2300, 2500],
}


# ---------------------------------------------------------------
# Folder for the saved files (works on Windows and Mac)
# ---------------------------------------------------------------
BASE_FOLDER = os.path.dirname(os.path.abspath(__file__))
RESULTS_FOLDER = os.path.join(BASE_FOLDER, "results")

# Every line printed with log() is also saved to results/summary.txt
summary_lines = []


def log(text=""):
    """Prints a line and remembers it for the summary file."""
    print(text)
    summary_lines.append(text)


def average_runs(num_stations, payload_bytes, use_rts, hidden, num_runs):
    """Runs the simulation num_runs times and returns the average of each metric."""
    total_throughput = 0.0
    total_collision = 0.0
    total_delay = 0.0
    total_dropped = 0.0

    for run_number in range(num_runs):
        seed = run_number + 1
        result = run_simulation(num_stations=num_stations,
                                payload_bytes=payload_bytes,
                                use_rts=use_rts,
                                hidden_terminals=hidden,
                                sim_time_s=SIM_TIME_S,
                                seed=seed)
        total_throughput += result["throughput_mbps"]
        total_collision += result["collision_rate"]
        total_delay += result["avg_delay_ms"]
        total_dropped += result["dropped"]

    averages = {}
    averages["throughput_mbps"] = total_throughput / num_runs
    averages["collision_rate"] = total_collision / num_runs
    averages["avg_delay_ms"] = total_delay / num_runs
    averages["dropped"] = total_dropped / num_runs
    return averages


def run_one_experiment(experiment):
    """Runs every value of one experiment, for RTS/CTS off and on. Returns the rows."""
    rows = []

    for value in experiment["values"]:
        # Decide the station count and packet size for this value
        if experiment["vary"] == "stations":
            num_stations = value
            payload_bytes = DEFAULT_PAYLOAD
        else:
            num_stations = DEFAULT_STATIONS
            payload_bytes = value

        for use_rts in (False, True):
            if use_rts:
                mode = "on"
            else:
                mode = "off"

            print("  running:", experiment["vary"], "=", value, "| RTS/CTS", mode)

            averages = average_runs(num_stations, payload_bytes,
                                    use_rts, experiment["hidden"],
                                    experiment["runs"])

            row = {}
            row["value"] = value
            row["rts"] = mode
            row["throughput_mbps"] = round(averages["throughput_mbps"], 3)
            row["collision_rate"] = round(averages["collision_rate"], 2)
            row["avg_delay_ms"] = round(averages["avg_delay_ms"], 3)
            row["dropped"] = round(averages["dropped"], 1)
            rows.append(row)

    return rows


def save_csv(experiment_name, rows):
    """Saves the rows to results/<experiment_name>.csv."""
    if not os.path.exists(RESULTS_FOLDER):
        os.makedirs(RESULTS_FOLDER)

    file_path = os.path.join(RESULTS_FOLDER, experiment_name + ".csv")
    column_names = ["value", "rts", "throughput_mbps", "collision_rate",
                    "avg_delay_ms", "dropped"]

    # newline="" stops blank lines between rows on Windows
    with open(file_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=column_names)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)

    return file_path


def print_table(experiment, rows):
    """Prints the results as a table."""
    log()
    log("Results: " + experiment["name"])
    log("-" * 72)
    log(f"{experiment['vary']:<10}{'RTS/CTS':<10}{'Throughput':<14}"
        f"{'Collisions':<14}{'Delay':<12}{'Dropped':<8}")
    log(f"{'':<10}{'':<10}{'(Mbps)':<14}{'(%)':<14}{'(ms)':<12}{'(avg)':<8}")
    log("-" * 72)

    for row in rows:
        log(f"{row['value']:<10}{row['rts']:<10}{row['throughput_mbps']:<14}"
            f"{row['collision_rate']:<14}{row['avg_delay_ms']:<12}{row['dropped']:<8}")
    log("-" * 72)


def print_winners(experiment, rows):
    """For each value, says whether RTS/CTS gave higher throughput."""
    log("Which is better for throughput?")

    # Rows come in pairs: first "off", then "on" for the same value
    index = 0
    while index < len(rows):
        row_off = rows[index]
        row_on = rows[index + 1]

        if row_on["throughput_mbps"] > row_off["throughput_mbps"]:
            winner = "RTS/CTS ON"
        else:
            winner = "RTS/CTS OFF"

        log("   " + experiment["vary"] + " = " + str(row_off["value"]) + " -> " + winner
            + " (off: " + str(row_off["throughput_mbps"]) + " Mbps, on: "
            + str(row_on["throughput_mbps"]) + " Mbps)")
        index += 2
    log()


def print_crossover(experiment, rows):
    """
    Looks for the value where RTS/CTS ON changes from worse to better
    (or better to worse) than OFF. Estimates the crossing point by
    drawing a straight line between the two values around the change.
    """
    values = []
    differences = []   # throughput on minus throughput off

    index = 0
    while index < len(rows):
        row_off = rows[index]
        row_on = rows[index + 1]
        values.append(row_off["value"])
        differences.append(row_on["throughput_mbps"] - row_off["throughput_mbps"])
        index += 2

    found = False
    for i in range(len(values) - 1):
        d1 = differences[i]
        d2 = differences[i + 1]
        x1 = values[i]
        x2 = values[i + 1]

        # The sign changes between these two points
        if (d1 < 0 and d2 >= 0) or (d1 >= 0 and d2 < 0):
            crossing = x1 + (0 - d1) * (x2 - x1) / (d2 - d1)
            if d1 < 0:
                direction = "RTS/CTS OFF is ahead before this, RTS/CTS ON is ahead after"
            else:
                direction = "RTS/CTS ON is ahead before this, RTS/CTS OFF is ahead after"
            log("Crossover estimate: between " + str(x1) + " and " + str(x2)
                + ", at about " + str(round(crossing)) + " (" + direction + ")")
            found = True

    if not found:
        if differences[0] >= 0:
            log("No crossover: RTS/CTS ON is ahead at every tested value.")
        else:
            log("No crossover: RTS/CTS OFF is ahead at every tested value.")
    log()


def print_focus(experiment, rows):
    """Prints only the values the teacher asked about, side by side (off vs on)."""
    if experiment["name"] not in FOCUS_VALUES:
        return

    log("Teacher's focus values for " + experiment["name"] + ":")
    for focus_value in FOCUS_VALUES[experiment["name"]]:
        row_off = None
        row_on = None
        for row in rows:
            if row["value"] == focus_value:
                if row["rts"] == "off":
                    row_off = row
                else:
                    row_on = row

        if row_off is None or row_on is None:
            log("  " + experiment["vary"] + " = " + str(focus_value) + ": not tested")
            continue

        log("  " + experiment["vary"] + " = " + str(focus_value))
        log("     RTS/CTS off: throughput " + str(row_off["throughput_mbps"])
            + " Mbps | collisions " + str(row_off["collision_rate"])
            + " % | delay " + str(row_off["avg_delay_ms"])
            + " ms | dropped " + str(row_off["dropped"]))
        log("     RTS/CTS on : throughput " + str(row_on["throughput_mbps"])
            + " Mbps | collisions " + str(row_on["collision_rate"])
            + " % | delay " + str(row_on["avg_delay_ms"])
            + " ms | dropped " + str(row_on["dropped"]))
    log()


def save_summary():
    """Saves everything that was printed with log() to results/summary.txt."""
    if not os.path.exists(RESULTS_FOLDER):
        os.makedirs(RESULTS_FOLDER)

    file_path = os.path.join(RESULTS_FOLDER, "summary.txt")
    with open(file_path, "w") as f:
        for line in summary_lines:
            f.write(line + "\n")
    return file_path


def main():
    log("Settings: runs per setting = " + str(NUM_RUNS) + " (zoom: " + str(ZOOM_RUNS)
        + ") | simulated seconds = " + str(SIM_TIME_S))
    start_time = time.time()

    for experiment in EXPERIMENTS:
        print()
        print("=== Starting", experiment["name"], "===")
        rows = run_one_experiment(experiment)
        print_table(experiment, rows)
        print_winners(experiment, rows)
        print_crossover(experiment, rows)
        print_focus(experiment, rows)
        saved_path = save_csv(experiment["name"], rows)
        print("Saved:", saved_path)

    elapsed = time.time() - start_time
    log()
    log("All experiments done in " + str(round(elapsed, 1)) + " seconds.")

    summary_path = save_summary()
    print("Summary saved:", summary_path)


if __name__ == "__main__":
    main()