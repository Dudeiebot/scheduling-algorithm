import random
import statistics
import copy
import matplotlib.pyplot as plt
import numpy as np

# --- 1. SET SEED ---
random.seed(42)

# --- 2. ALGORITHMS ---


def generate_uniform_processes(num_processes, burst_min, burst_max):
    processes = []
    for i in range(num_processes):
        processes.append(
            {
                "id": f"P{i+1}",
                "burst_time": random.randint(burst_min, burst_max),
                "arrival_time": 0,
                "remaining_time": 0,
                "waiting_time": 0,
                "completion_time": 0,
            }
        )
    return processes


def run_fcfs(processes):
    current_time = 0
    procs = copy.deepcopy(processes)
    for p in procs:
        # Waiting Time = Time when it finally gets the CPU
        p["waiting_time"] = current_time
        current_time += p["burst_time"]
        p["completion_time"] = current_time
    return procs


def run_rr(processes, quantum):
    current_time = 0
    procs = copy.deepcopy(processes)
    for p in procs:
        p["remaining_time"] = p["burst_time"]
    queue = [p for p in procs]

    # For RR, Waiting Time = Turnaround Time - Burst Time
    while queue:
        p = queue.pop(0)
        if p["remaining_time"] > quantum:
            current_time += quantum
            p["remaining_time"] -= quantum
            queue.append(p)
        else:
            current_time += p["remaining_time"]
            p["remaining_time"] = 0
            p["completion_time"] = current_time
            # Calculate Wait Time immediately
            p["waiting_time"] = (p["completion_time"] - p["arrival_time"]) - p[
                "burst_time"
            ]
    return procs


def run_dynamic(processes):
    current_time = 0
    procs = copy.deepcopy(processes)
    for p in procs:
        p["remaining_time"] = p["burst_time"]
    active_procs = [p for p in procs]

    while active_procs:
        # Sort by Remaining Time (SJF Attempt)
        active_procs.sort(key=lambda x: x["remaining_time"])
        count = len(active_procs)

        # Calculate Quantum
        if count % 2 != 0:
            quantum = active_procs[count // 2]["remaining_time"]
        else:
            mid1 = (count // 2) - 1
            mid2 = count // 2
            quantum = (
                active_procs[mid1]["remaining_time"]
                + active_procs[mid2]["remaining_time"]
            ) / 2

        quantum = max(1, int(quantum))

        round_queue = list(active_procs)
        active_procs = []
        for p in round_queue:
            if p["remaining_time"] > quantum:
                current_time += quantum
                p["remaining_time"] -= quantum
                active_procs.append(p)
            else:
                current_time += p["remaining_time"]
                p["remaining_time"] = 0
                p["completion_time"] = current_time
                p["waiting_time"] = (p["completion_time"] - p["arrival_time"]) - p[
                    "burst_time"
                ]
    return procs


def generate_bursts(n):
    return [random.randint(101, 200) for _ in range(n)]


process_counts = list(range(20, 220, 20))

print(f"{'='*60}")
print(f"{'N (Procs)':<10} | {'Fixed Quantum (RR)':<20} | {'First Dynamic Quantum':<20}")
print(f"{'-'*60}")

for n in process_counts:
    bursts = generate_bursts(n)

    # 1. Standard RR Quantum (Mean)
    fixed_q = int(statistics.mean(bursts))

    # 2. Dynamic RR Initial Quantum (Median/Mid-Avg)
    # We sort to find the median, just like the algorithm does
    sorted_bursts = sorted(bursts)
    count = len(sorted_bursts)

    if count % 2 != 0:  # Odd
        dyn_q = sorted_bursts[count // 2]
    else:  # Even
        mid1 = sorted_bursts[(count // 2) - 1]
        mid2 = sorted_bursts[count // 2]
        dyn_q = (mid1 + mid2) / 2

    print(f"{n:<10} | {fixed_q:<20} | {dyn_q:<20.1f}")

print(f"{'='*60}")

# --- 3. RUNNING SIMULATION ---

process_counts = list(range(20, 220, 20))
data_store = {}

print(f"{'='*60}")
print(f"WAITING TIME SIMULATION (Uniform 101-200)")
print(f"{'='*60}")

for n in process_counts:
    dataset = generate_uniform_processes(n, 101, 200)
    bursts = [p["burst_time"] for p in dataset]

    # Print sample data
    print(f"\n[N={n}] Bursts: {bursts[:10]}... (Total {n})")

    # 1. FCFS
    fcfs_res = run_fcfs(dataset)
    fcfs_wt = statistics.mean([p["waiting_time"] for p in fcfs_res])

    # 2. RR
    fixed_q = int(statistics.mean(bursts))
    rr_res = run_rr(dataset, fixed_q)
    rr_wt = statistics.mean([p["waiting_time"] for p in rr_res])

    # 3. Dynamic
    dyn_res = run_dynamic(dataset)
    dyn_wt = statistics.mean([p["waiting_time"] for p in dyn_res])

    data_store[n] = {"FCFS": fcfs_wt, "RR": rr_wt, "Dynamic": dyn_wt}

# --- 4. PLOTTING ---

# FIGURE 1: GRID OF BAR CHARTS
fig1, axs = plt.subplots(5, 2, figsize=(16, 25))
fig1.suptitle("Comparison: Average Waiting Time per Process Count", fontsize=16)
axs = axs.flatten()

labels = ["FCFS", "RR", "Dynamic"]
width = 0.6

for i, n in enumerate(process_counts):
    ax = axs[i]
    wts = [data_store[n]["FCFS"], data_store[n]["RR"], data_store[n]["Dynamic"]]

    bars = ax.bar(labels, wts, width, color=["#1f77b4", "#ff7f0e", "#2ca02c"])

    ax.set_title(f"N = {n} Processes")
    ax.set_ylabel("Waiting Time (ms)")
    ax.bar_label(bars, fmt="%.0f")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout(rect=[0, 0.03, 1, 0.95])
plt.show()

# FIGURE 2: LINE TREND
plt.figure(figsize=(12, 6))
plt.plot(
    process_counts, [d["FCFS"] for d in data_store.values()], marker="o", label="FCFS"
)
plt.plot(
    process_counts,
    [d["RR"] for d in data_store.values()],
    marker="s",
    label="Round Robin",
)
plt.plot(
    process_counts,
    [d["Dynamic"] for d in data_store.values()],
    marker="^",
    label="Dynamic RR",
    color="green",
)

plt.title("Waiting Time Trend (FCFS vs RR vs Dynamic)")
plt.xlabel("Number of Processes")
plt.ylabel("Average Waiting Time (ms)")
plt.legend()
plt.grid(True)
plt.show()
