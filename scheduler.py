import argparse
import sys
import matplotlib.pyplot as plt
import os
from scheduler_utils import parse_input, print_gantt_chart, print_statistics
import algorithms

def main():
    parser = argparse.ArgumentParser(description="CPU Process Scheduling Simulator")
    parser.add_argument("--input", type=str, required=True, help="Path to input file")
    parser.add_argument("--algo", type=str, required=True, 
                        choices=["FCFS", "SJF", "SRTF", "RR", "PRIO_NP", "PRIO_P", "ALL"],
                        help="Scheduling Algorithm")
    parser.add_argument("--quantum", type=int, default=2, help="Time quantum for RR")
    
    args = parser.parse_args()
    
    # Load processes
    processes = parse_input(args.input)
    
    # Mapping algo names to functions
    algo_map = {
        "FCFS": algorithms.run_fcfs,
        "SJF": algorithms.run_sjf,
        "SRTF": algorithms.run_srtf,
        "RR": algorithms.run_rr,
        "PRIO_NP": algorithms.run_priority_np,
        "PRIO_P": algorithms.run_priority_p
    }

    if args.algo == "ALL":
        run_comparison(processes, args.quantum, algo_map, args.input)
    else:
        print(f"Running {args.algo} Scheduling...")
        run_single_algo(processes, args.algo, algo_map[args.algo], args.quantum)

def run_single_algo(processes, name, func, quantum):
    # Deep copy or reset processes to ensure clean state
    for p in processes:
        p.reset()
        
    if name == "RR":
        completed, timeline, switches = func(processes, quantum)
    else:
        completed, timeline, switches = func(processes)
        
    print_gantt_chart(timeline)
    print("\nProcess Statistics:")
    print_statistics(completed, switches)

def run_comparison(processes, quantum, algo_map, input_filename):
    results = {
        "Algorithm": [],
        "Avg_Wait": [],
        "Avg_Turnaround": [],
        "Context_Switches": []
    }
    
    # We will collect the rows and print them neatly at the end
    print("\n--- Running All Algorithms ---\n")
    
    for name, func in algo_map.items():
        print(f"Simulating {name}...", end=" ")
        # Reset processes for each run
        for p in processes:
            p.reset()
            
        # Run algorithm (suppress output if desired, or keep logs)
        # We keep logs but separate them visually
        print(f"\n[{name} Logs]")
        if name == "RR":
            completed, _, switches = func(processes, quantum)
        else:
            completed, _, switches = func(processes)
            
        total_turn = 0
        total_wait = 0
        for p in completed:
            p.turnaround_time = p.completion_time - p.arrival_time
            p.waiting_time = p.turnaround_time - p.burst_time
            total_turn += p.turnaround_time
            total_wait += p.waiting_time
            
        avg_turn = total_turn / len(processes)
        avg_wait = total_wait / len(processes)
        
        results["Algorithm"].append(name)
        results["Avg_Wait"].append(avg_wait)
        results["Avg_Turnaround"].append(avg_turn)
        results["Context_Switches"].append(switches)
        print("-" * 30)

    # FINAL SUMMARY PRINTING
    print("\n" + "="*60)
    print(f"{'Algorithm':<15} {'Avg Turn':<10} {'Avg Wait':<10} {'Switches':<10}")
    print("="*60)
    
    for i in range(len(results["Algorithm"])):
        name = results["Algorithm"][i]
        turn = results["Avg_Turnaround"][i]
        wait = results["Avg_Wait"][i]
        sw = results["Context_Switches"][i]
        print(f"{name:<15} {turn:<10.2f} {wait:<10.2f} {sw:<10}")
    print("="*60)

    # Generate Graphs
    if not os.path.exists("graphs"):
        os.makedirs("graphs")
    
    plt.figure(figsize=(10, 6))
    plt.bar(results["Algorithm"], results["Avg_Wait"], color='skyblue')
    plt.xlabel("Algorithm")
    plt.ylabel("Time")
    plt.title(f"Average Waiting Time vs Algorithm (Input: {input_filename})")
    plt.savefig("graphs/waiting_time.png")
    plt.close()
    
    plt.figure(figsize=(10, 6))
    plt.bar(results["Algorithm"], results["Avg_Turnaround"], color='salmon')
    plt.xlabel("Algorithm")
    plt.ylabel("Time")
    plt.title(f"Average Turnaround Time vs Algorithm (Input: {input_filename})")
    plt.savefig("graphs/turnaround_time.png")
    plt.close()
    
    print(f"\nGraphs generated in 'graphs/' folder.")

if __name__ == "__main__":
    main()