import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from typing import List, Dict


class Process:
    def __init__(self, pid: str, arrival_time: int, burst_time: int):
        self.pid = pid
        self.arrival_time = arrival_time
        self.burst_time = burst_time
        self.remaining_time = burst_time
        self.waiting_time = 0
        self.turnaround_time = 0
        self.completion_time = 0


class CPUScheduler:
    def __init__(self, num_processes: int = 10, seed: int = 50):
        self.num_processes = num_processes
        self.seed = seed
        np.random.seed(seed)
        self.processes = self.generate_processes()

    def generate_processes(self) -> List[Process]:
        """Generate processes with uniform distribution burst times (101-200)"""
        processes = []
        burst_times = np.random.randint(101, 201, self.num_processes)
        print(f"Running with {self.num_processes} processes")

        for i in range(self.num_processes):
            pid = f"P{i+1}"
            processes.append(Process(pid, 0, int(burst_times[i])))

        return processes

    def fcfs_schedule(self) -> List[Dict]:
        """First-Come-First-Served Scheduling"""
        processes = [
            Process(p.pid, p.arrival_time, p.burst_time) for p in self.processes
        ]
        current_time = 0
        results = []

        for p in processes:
            p.waiting_time = current_time - p.arrival_time
            p.turnaround_time = p.waiting_time + p.burst_time
            p.completion_time = current_time + p.burst_time
            current_time += p.burst_time

            results.append(
                {
                    "pid": p.pid,
                    "burst_time": p.burst_time,
                    "waiting_time": p.waiting_time,
                    "turnaround_time": p.turnaround_time,
                    "completion_time": p.completion_time,
                }
            )

        return results

    def rr_schedule(self, quantum: int = 50) -> List[Dict]:
        """Round Robin Scheduling"""
        processes = [
            Process(p.pid, p.arrival_time, p.burst_time) for p in self.processes
        ]
        queue = processes.copy()
        current_time = 0

        for p in queue:
            p.remaining_time = p.burst_time

        while any(p.remaining_time > 0 for p in queue):
            for p in queue:
                if p.remaining_time > 0:
                    time_slice = min(quantum, p.remaining_time)
                    p.remaining_time -= time_slice
                    current_time += time_slice

                    if p.remaining_time == 0:
                        p.completion_time = current_time
                        p.turnaround_time = p.completion_time - p.arrival_time
                        p.waiting_time = p.turnaround_time - p.burst_time

        results = []
        for p in processes:
            results.append(
                {
                    "pid": p.pid,
                    "burst_time": p.burst_time,
                    "waiting_time": p.waiting_time,
                    "turnaround_time": p.turnaround_time,
                    "completion_time": p.completion_time,
                }
            )

        return results

    def dynamic_rr_schedule(
        self, even_quantum: int = 40, odd_quantum: int = 55
    ) -> List[Dict]:
        """Dynamic Round Robin with Even-Odd Quantum"""
        processes = [
            Process(p.pid, p.arrival_time, p.burst_time) for p in self.processes
        ]
        queue = processes.copy()
        current_time = 0

        for p in queue:
            p.remaining_time = p.burst_time

        while any(p.remaining_time > 0 for p in queue):
            for p in queue:
                if p.remaining_time > 0:
                    # Determine quantum based on burst time (even or odd)
                    quantum = even_quantum if p.burst_time % 2 == 0 else odd_quantum
                    time_slice = min(quantum, p.remaining_time)
                    p.remaining_time -= time_slice
                    current_time += time_slice

                    if p.remaining_time == 0:
                        p.completion_time = current_time
                        p.turnaround_time = p.completion_time - p.arrival_time
                        p.waiting_time = p.turnaround_time - p.burst_time

        results = []
        for p in processes:
            results.append(
                {
                    "pid": p.pid,
                    "burst_time": p.burst_time,
                    "waiting_time": p.waiting_time,
                    "turnaround_time": p.turnaround_time,
                    "completion_time": p.completion_time,
                }
            )

        return results

    def calculate_averages(self, results: List[Dict]) -> Dict:
        """Calculate average waiting time and turnaround time"""
        avg_waiting = np.mean([r["waiting_time"] for r in results])
        avg_turnaround = np.mean([r["turnaround_time"] for r in results])

        return {"avg_waiting_time": avg_waiting, "avg_turnaround_time": avg_turnaround}

    def plot_results(self, fcfs_results, rr_results, dynamic_results):
        """Generate comprehensive plots"""
        num_processes = len(fcfs_results)

        # Adjust based on process count
        if num_processes <= 30:
            fig_width, fig_height = 16, 12
        elif num_processes <= 50:
            fig_width, fig_height = 24, 14
        else:  # 50-100 processes
            fig_width, fig_height = 32, 16

        fig = plt.figure(figsize=(fig_width, fig_height))
        # 1. Process Burst Times Table
        # ax1 = plt.subplot(3, 2, 1)
        # ax1.axis("tight")
        # ax1.axis("off")
        #
        # # process_data = [
        # #     [p.pid, p.burst_time, "Even" if p.burst_time % 2 == 0 else "Odd"]
        # #     for p in self.processes
        # # ]
        #
        # # without type
        # process_data = [
        #     [
        #         p["pid"],
        #         p["burst_time"],
        #         p["waiting_time"],
        #         p["turnaround_time"],
        #         p["completion_time"],
        #     ]
        #     for p in dynamic_results
        # ]
        #
        # table = ax1.table(
        #     cellText=process_data,
        #     # colLabels=["Process ID", "Burst Time", "Type"],
        #     colLabels=[
        #         "Process ID",
        #         "Burst Time",
        #         "Waiting Time",
        #         "Turnaround Time",
        #         "Completion Time",
        #     ],
        #     loc="center",
        #     # colWidths=[0.3, 0.3, 0.3],
        #     colWidths=[0.2, 0.2, 0.2, 0.2, 0.2],
        # )
        # table.auto_set_font_size(False)
        # table.set_fontsize(9)
        # table.scale(1, 2)
        # ax1.set_title(
        #     "Generated Processes (Uniform: 101-200)",
        #     fontsize=12,
        #     fontweight="bold",
        #     pad=50,
        # )
        #
        # 2. Algorithm Comparison - Bar Chart
        ax2 = plt.subplot(3, 2, 1)
        #
        fcfs_avg = self.calculate_averages(fcfs_results)
        rr_avg = self.calculate_averages(rr_results)
        dynamic_avg = self.calculate_averages(dynamic_results)
        #
        algorithms = ["FCFS", "Round Robin", "Dynamic RR"]
        # algorithms = ["Dynamic RR"]
        waiting_times = [
            fcfs_avg["avg_waiting_time"],
            rr_avg["avg_waiting_time"],
            dynamic_avg["avg_waiting_time"],
        ]
        turnaround_times = [
            fcfs_avg["avg_turnaround_time"],
            rr_avg["avg_turnaround_time"],
            dynamic_avg["avg_turnaround_time"],
        ]
        #
        x = np.arange(len(algorithms))
        width = 0.15

        bars1 = ax2.bar(
            x - width / 2,
            waiting_times,
            width,
            label="Avg Waiting Time",
            color="#3b82f6",
        )
        bars2 = ax2.bar(
            x + width / 2,
            turnaround_times,
            width,
            label="Avg Turnaround Time",
            color="#10b981",
        )

        ax2.set_xlabel("Algorithm", fontweight="bold")
        ax2.set_ylabel("Time Units", fontweight="bold")
        ax2.set_title("Algorithm Performance Comparison", fontsize=8, fontweight="bold")
        ax2.set_xticks(x)
        ax2.set_xticklabels(algorithms)
        ax2.legend()
        ax2.grid(axis="y", alpha=0.1)
        # ax2.set_xlim(-0.5, 0.5)
        # Add value labels on bars
        for bars in [bars1, bars2]:
            for bar in bars:
                height = bar.get_height()
                ax2.text(
                    bar.get_x() + bar.get_width() / 2.0,
                    height,
                    f"{height:.1f}",
                    ha="center",
                    va="bottom",
                    fontsize=8,
                )

        # 3. Histogram for P10 and P20
        # ax3 = plt.subplot(3, 2, 3)
        #
        # processes_to_compare = []
        # indices_to_compare = [9, 19]  # P10 and P20 (0-indexed)
        #
        # for idx in indices_to_compare:
        #     if idx < len(fcfs_results):
        #         processes_to_compare.append(fcfs_results[idx]["pid"])
        #
        # if processes_to_compare:
        #     comparison_data = {
        #         "Process": [],
        #         "FCFS": [],
        #         "Round Robin": [],
        #         "Dynamic RR": [],
        #     }
        #
        #     for idx in indices_to_compare:
        #         if idx < len(fcfs_results):
        #             comparison_data["Process"].append(fcfs_results[idx]["pid"])
        #             comparison_data["FCFS"].append(fcfs_results[idx]["waiting_time"])
        #             comparison_data["Round Robin"].append(
        #                 rr_results[idx]["waiting_time"]
        #             )
        #             comparison_data["Dynamic RR"].append(
        #                 dynamic_results[idx]["waiting_time"]
        #             )
        #
        #     x = np.arange(len(comparison_data["Process"]))
        #     width = 0.25
        #
        #     bars1 = ax3.bar(
        #         x - width, comparison_data["FCFS"], width, label="FCFS", color="#ef4444"
        #     )
        #     bars2 = ax3.bar(
        #         x,
        #         comparison_data["Round Robin"],
        #         width,
        #         label="Round Robin",
        #         color="#3b82f6",
        #     )
        #     bars3 = ax3.bar(
        #         x + width,
        #         comparison_data["Dynamic RR"],
        #         width,
        #         label="Dynamic RR",
        #         color="#8b5cf6",
        #     )
        #
        #     ax3.set_xlabel("Process", fontweight="bold")
        #     ax3.set_ylabel("Waiting Time", fontweight="bold")
        #     ax3.set_title(
        #         f'Waiting Time for {" and ".join(processes_to_compare)}',
        #         fontsize=12,
        #         fontweight="bold",
        #     )
        #     ax3.set_xticks(x)
        #     ax3.set_xticklabels(comparison_data["Process"])
        #     ax3.legend()
        #     ax3.grid(axis="y", alpha=0.3)
        #
        #     # Add value labels
        #     for bars in [bars1, bars2, bars3]:
        #         for bar in bars:
        #             height = bar.get_height()
        #             ax3.text(
        #                 bar.get_x() + bar.get_width() / 2.0,
        #                 height,
        #                 f"{int(height)}",
        #                 ha="center",
        #                 va="bottom",
        #                 fontsize=8,
        #             )

        # 4. Waiting Time Distribution - Line Chart
        ax4 = plt.subplot(3, 2, 2)

        pids = [r["pid"] for r in fcfs_results]
        fcfs_wt = [r["waiting_time"] for r in fcfs_results]
        rr_wt = [r["waiting_time"] for r in rr_results]
        dynamic_wt = [r["waiting_time"] for r in dynamic_results]

        ax4.plot(pids, fcfs_wt, marker="o", label="FCFS", color="#ef4444", linewidth=2)
        ax4.plot(
            pids, rr_wt, marker="s", label="Round Robin", color="#3b82f6", linewidth=2
        )
        ax4.plot(
            pids,
            dynamic_wt,
            marker="^",
            label="Dynamic RR",
            color="#8b5cf6",
            linewidth=2,
        )

        ax4.set_xlabel("Process ID", fontweight="bold")
        ax4.set_ylabel("Waiting Time", fontweight="bold")
        ax4.set_title(
            "Waiting Time Distribution Across Processes", fontsize=12, fontweight="bold"
        )
        # ax4.set_title(
        #     "Waiting Time Distribution Dynamic RR", fontsize=12, fontweight="bold"
        # )
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        ax4.tick_params(axis="x", rotation=45)

        # 5. Turnaround Time Distribution - Line Chart
        ax5 = plt.subplot(3, 2, 3)

        fcfs_tt = [r["turnaround_time"] for r in fcfs_results]
        rr_tt = [r["turnaround_time"] for r in rr_results]
        dynamic_tt = [r["turnaround_time"] for r in dynamic_results]

        ax5.plot(pids, fcfs_tt, marker="o", label="FCFS", color="#ef4444", linewidth=2)
        ax5.plot(
            pids, rr_tt, marker="s", label="Round Robin", color="#3b82f6", linewidth=2
        )
        ax5.plot(
            pids,
            dynamic_tt,
            marker="^",
            label="Dynamic RR",
            color="#8b5cf6",
            linewidth=2,
        )

        ax5.set_xlabel("Process ID", fontweight="bold")
        ax5.set_ylabel("Turnaround Time", fontweight="bold")
        ax5.set_title(
            "Turnaround Time Distribution Across Processes",
            fontsize=12,
            fontweight="bold",
        )
        # ax5.set_title(
        #     "Turnaround Time Distribution Across Dynamic RR",
        #     fontsize=12,
        #     fontweight="bold",
        # )
        ax5.legend()
        ax5.grid(True, alpha=0.3)
        ax5.tick_params(axis="x", rotation=45)

        # 6. Summary Statistics Table
        ax6 = plt.subplot(3, 2, 4)
        ax6.axis("tight")
        ax6.axis("off")

        summary_data = [
            [
                "FCFS",
                f"{fcfs_avg['avg_waiting_time']:.2f}",
                f"{fcfs_avg['avg_turnaround_time']:.2f}",
            ],
            [
                "Round Robin",
                f"{rr_avg['avg_waiting_time']:.2f}",
                f"{rr_avg['avg_turnaround_time']:.2f}",
            ],
            [
                "Dynamic RR",
                f"{dynamic_avg['avg_waiting_time']:.2f}",
                f"{dynamic_avg['avg_turnaround_time']:.2f}",
            ],
        ]

        table = ax6.table(
            cellText=summary_data,
            colLabels=["Algorithm", "Avg Waiting Time", "Avg Turnaround Time"],
            cellLoc="center",
            loc="center",
            colWidths=[0.35, 0.35, 0.35],
        )
        table.auto_set_font_size(False)
        table.set_fontsize(10)
        table.scale(1, 3)

        # Color code the cells
        for i in range(1, 4):
            table[(i, 0)].set_facecolor("#f0f0f0")
            table[(i, 1)].set_facecolor("#e3f2fd")
            table[(i, 2)].set_facecolor("#e8f5e9")

        ax6.set_title("Summary Statistics", fontsize=12, fontweight="bold", pad=20)

        plt.tight_layout()
        plt.savefig("cpu_scheduling_analysis2.png", dpi=300, bbox_inches="tight")
        print("Plot saved as 'cpu_scheduling_analysis2.png'")
        plt.show()

    def print_results(self, algorithm_name: str, results: List[Dict]):
        """Print detailed results for an algorithm"""
        print(f"\n{'='*60}")
        print(f"{algorithm_name} Scheduling Results")
        print(f"{'='*60}")

        df = pd.DataFrame(results)
        print(df.to_string(index=False))

        averages = self.calculate_averages(results)
        print(f"\nAverage Waiting Time: {averages['avg_waiting_time']:.2f}")
        print(f"Average Turnaround Time: {averages['avg_turnaround_time']:.2f}")


# Main execution
if __name__ == "__main__":
    # Initialize scheduler with 10 processes and seed 42
    scheduler = CPUScheduler(num_processes=50, seed=50)

    print("CPU SCHEDULING ALGORITHM SIMULATOR")
    print("=" * 60)
    print(f"Number of Processes: {scheduler.num_processes}")
    print(f"Burst Time Range: 101-200 (Uniform Distribution)")
    print(f"Random Seed: {scheduler.seed}")

    # Run all three scheduling algorithms
    fcfs_results = scheduler.fcfs_schedule()
    rr_results = scheduler.rr_schedule(quantum=25)
    dynamic_results = scheduler.dynamic_rr_schedule(even_quantum=25, odd_quantum=35)

    # Print results
    scheduler.print_results("FCFS (First-Come-First-Served)", fcfs_results)
    scheduler.print_results("Round Robin (Quantum=30)", rr_results)
    scheduler.print_results("Dynamic RR (Even=25, Odd=35)", dynamic_results)

    # Generate plots
    scheduler.plot_results(fcfs_results, rr_results, dynamic_results)

    # You can also run with 20 processes
    # print("\n" + "=" * 60)
    # print("RUNNING WITH 20 PROCESSES")
    # print("=" * 60)
    # scheduler20 = CPUScheduler(num_processes=10, seed=42)
    # fcfs_20 = scheduler20.fcfs_schedule()
    # rr_20 = scheduler20.rr_schedule(quantum=30)
    # dynamic_20 = scheduler20.dynamic_rr_schedule(even_quantum=25, odd_quantum=35)
    # scheduler20.plot_results(fcfs_20, rr_20, dynamic_20)
