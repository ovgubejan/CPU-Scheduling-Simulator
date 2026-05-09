import math

class Process:
    def __init__(self, pid, arrival_time, burst_time, priority):
        self.pid = pid
        self.arrival_time = int(arrival_time)
        self.burst_time = int(burst_time)
        self.priority = int(priority)
        
        # Dynamic attributes for simulation
        self.remaining_time = self.burst_time
        self.start_time = -1
        self.completion_time = 0
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = 0
        
        # State tracking
        self.first_run = False 

    def reset(self):
        """Resets dynamic attributes for a new simulation run."""
        self.remaining_time = self.burst_time
        self.start_time = -1
        self.completion_time = 0
        self.waiting_time = 0
        self.turnaround_time = 0
        self.response_time = 0
        self.first_run = False

def parse_input(filename):
    """Reads the process file and returns a list of Process objects."""
    processes = []
    try:
        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()
                # Skip empty lines or explicitly commented lines
                if not line or line.startswith('#'):
                    continue
                
                parts = line.split()
                if len(parts) >= 4:
                    # pid, arrival, burst, priority
                    try:
                        # Try to create the process. If these aren't numbers, it will fail gracefully now.
                        new_process = Process(parts[0], parts[1], parts[2], parts[3])
                        processes.append(new_process)
                    except ValueError:
                        # This block catches the "arrival_time" error you saw
                        print(f"Skipping invalid line (headers should start with #): {line}")
                        continue

        # Sort by arrival time by default for stability
        processes.sort(key=lambda x: x.arrival_time)
        return processes
    except FileNotFoundError:
        print(f"Error: File {filename} not found.")
        exit(1)

def print_gantt_chart(timeline):
    """
    Prints an ASCII Gantt chart.
    timeline: list of (start_time, end_time, pid)
    """
    if not timeline:
        return

    print("\n" + "="*50)
    print("ASCII Gantt Chart")
    print("="*50)

    # Print time markers
    time_str = "Time: "
    current_t = timeline[0][0]
    time_str += str(current_t)
    
    # Construct the bar
    bar_str = "|"
    
    for start, end, pid in timeline:
        # Visual scaling: 1 unit of time approx 3 chars if convenient, 
        # but for text output, simple spacing is safer.
        duration = end - start
        
        # Gap handling (idle time)
        if start > current_t:
            gap = start - current_t
            bar_str += f"{'*'*gap}|"
            time_str += " " * gap + str(start)
        
        # Process block
        block_label = f" {pid} "
        bar_str += f"{'-' * len(block_label)}|"
        
        # Spacing for time
        space_len = len(block_label) + 1 # +1 for the dash/pipe
        time_str += str(end).rjust(space_len + 1)
        
        current_t = end

    print(time_str)
    print(bar_str)
    print("\n")

def print_statistics(processes, context_switches):
    """Calculates and prints performance metrics."""
    print(f"{'PID':<6} {'Arr':<6} {'Burst':<8} {'Compl':<8} {'Turn':<8} {'Wait':<8} {'Resp':<8}")
    print("-" * 55)
    
    total_turnaround = 0
    total_waiting = 0
    total_response = 0
    n = len(processes)

    # Sort by PID for neat printing
    sorted_p = sorted(processes, key=lambda x: x.pid)

    for p in sorted_p:
        p.turnaround_time = p.completion_time - p.arrival_time
        p.waiting_time = p.turnaround_time - p.burst_time
        # Response time is calculated during simulation (start_time - arrival_time)
        
        total_turnaround += p.turnaround_time
        total_waiting += p.waiting_time
        total_response += p.response_time
        
        print(f"{p.pid:<6} {p.arrival_time:<6} {p.burst_time:<8} {p.completion_time:<8} "
              f"{p.turnaround_time:<8} {p.waiting_time:<8} {p.response_time:<8}")

    avg_turn = total_turnaround / n
    avg_wait = total_waiting / n
    avg_resp = total_response / n

    print("-" * 55)
    print(f"Average Turnaround Time: {avg_turn:.2f}")
    print(f"Average Waiting Time:    {avg_wait:.2f}")
    print(f"Average Response Time:   {avg_resp:.2f}")
    print(f"Total Context Switches:  {context_switches}")
    
    return avg_turn, avg_wait, avg_resp, context_switches