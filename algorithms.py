from collections import deque

def run_fcfs(processes):
    """First-Come First-Served"""
    current_time = 0
    timeline = [] 
    context_switches = 0
    completed = []
    
    # Sort by arrival
    ready_queue = sorted(processes, key=lambda x: x.arrival_time)
    
    for p in ready_queue:
        if current_time < p.arrival_time:
            current_time = p.arrival_time
            
        start = current_time
        p.start_time = start
        p.response_time = start - p.arrival_time
        
        print(f"t={current_time}: {p.pid} starts running")
        
        current_time += p.burst_time
        p.completion_time = current_time
        p.remaining_time = 0
        
        print(f"t={current_time}: {p.pid} finishes")
        
        timeline.append((start, current_time, p.pid))
        completed.append(p)
        
        # In FCFS, switch happens after every process except the first
        if len(timeline) > 1:
            context_switches += 1
            
    return completed, timeline, context_switches

def run_sjf(processes):
    """Shortest Job First (Non-Preemptive)"""
    current_time = 0
    completed_count = 0
    n = len(processes)
    timeline = []
    context_switches = 0
    
    ready_pool = processes[:] 
    
    while completed_count < n:
        available = [p for p in ready_pool if p.arrival_time <= current_time and p.remaining_time > 0]
        
        if not available:
            current_time += 1
            continue
            
        shortest = min(available, key=lambda x: x.burst_time)
        
        start = current_time
        shortest.start_time = start
        shortest.response_time = start - shortest.arrival_time
        
        print(f"t={current_time}: {shortest.pid} starts running")
        
        current_time += shortest.burst_time
        shortest.remaining_time = 0
        shortest.completion_time = current_time
        
        print(f"t={current_time}: {shortest.pid} finishes")
        
        timeline.append((start, current_time, shortest.pid))
        completed_count += 1
        
        if len(timeline) > 1:
            context_switches += 1
            
    return processes, timeline, context_switches

def run_srtf(processes):
    """Shortest Remaining Time First (Preemptive)"""
    return _run_preemptive(processes, criteria="burst")

def run_priority_np(processes):
    """Priority Non-Preemptive (Lower value = Higher Priority)"""
    current_time = 0
    completed_count = 0
    n = len(processes)
    timeline = []
    context_switches = 0
    ready_pool = processes[:]
    
    while completed_count < n:
        available = [p for p in ready_pool if p.arrival_time <= current_time and p.remaining_time > 0]
        
        if not available:
            current_time += 1
            continue
            
        selected = min(available, key=lambda x: x.priority)
        
        start = current_time
        selected.start_time = start
        selected.response_time = start - selected.arrival_time
        
        print(f"t={current_time}: {selected.pid} starts running")
        
        current_time += selected.burst_time
        selected.remaining_time = 0
        selected.completion_time = current_time
        
        print(f"t={current_time}: {selected.pid} finishes")
        
        timeline.append((start, current_time, selected.pid))
        completed_count += 1
        
        if len(timeline) > 1:
            context_switches += 1
            
    return processes, timeline, context_switches

def run_priority_p(processes):
    """Priority Preemptive (Lower value = Higher Priority)"""
    return _run_preemptive(processes, criteria="priority")

def run_rr(processes, quantum):
    """Round Robin"""
    current_time = 0
    timeline = []
    context_switches = 0
    queue = deque()
    
    sorted_processes = sorted(processes, key=lambda x: x.arrival_time)
    process_index = 0
    n = len(processes)
    
    # Push initial processes
    while process_index < n and sorted_processes[process_index].arrival_time <= current_time:
        queue.append(sorted_processes[process_index])
        print(f"t={current_time}: {sorted_processes[process_index].pid} arrives")
        process_index += 1
        
    last_pid = None
    
    while queue or process_index < n:
        if not queue:
            current_time = sorted_processes[process_index].arrival_time
            while process_index < n and sorted_processes[process_index].arrival_time <= current_time:
                queue.append(sorted_processes[process_index])
                print(f"t={current_time}: {sorted_processes[process_index].pid} arrives")
                process_index += 1
        
        current_p = queue.popleft()
        
        # Robust Context Switch Tracking
        if last_pid != current_p.pid:
            if last_pid is not None:
                context_switches += 1
            if current_p.start_time == -1:
                current_p.start_time = current_time
                current_p.response_time = current_time - current_p.arrival_time
                print(f"t={current_time}: {current_p.pid} starts running")
            else:
                print(f"t={current_time}: {current_p.pid} starts running (resume)")
        
        last_pid = current_p.pid
        
        exec_time = min(quantum, current_p.remaining_time)
        start_exec = current_time
        current_time += exec_time
        current_p.remaining_time -= exec_time
        
        # Check for new arrivals
        while process_index < n and sorted_processes[process_index].arrival_time <= current_time:
            queue.append(sorted_processes[process_index])
            print(f"t={sorted_processes[process_index].arrival_time}: {sorted_processes[process_index].pid} arrives")
            process_index += 1
            
        timeline.append((start_exec, current_time, current_p.pid))
        
        if current_p.remaining_time > 0:
            queue.append(current_p)
        else:
            current_p.completion_time = current_time
            print(f"t={current_time}: {current_p.pid} finishes")
            
    return processes, timeline, context_switches

def _run_preemptive(processes, criteria="burst"):
    """
    Generic function for SRTF and Priority Preemptive.
    """
    current_time = 0
    completed_count = 0
    n = len(processes)
    timeline = []
    context_switches = 0
    
    last_process = None
    last_pid = None # Used strictly for context switch counting
    
    while completed_count < n:
        # 1. Identify available processes
        available = [p for p in processes if p.arrival_time <= current_time and p.remaining_time > 0]
        
        if not available:
            current_time += 1
            continue
            
        # 2. Select process
        if criteria == "burst":
            selected = min(available, key=lambda x: x.remaining_time)
        else:
            selected = min(available, key=lambda x: x.priority)
            
        # 3. Context Switch Detection
        # We check PID changes to capture switches even if the object is the same in memory
        if selected.pid != last_pid:
            if last_pid is not None:
                context_switches += 1
                
            # Log preemption only if the previous guy wasn't finished
            if last_process and last_process.remaining_time > 0 and last_process != selected:
                 print(f"t={current_time}: {last_process.pid} preempted by {selected.pid}")
            
            if selected.start_time == -1:
                selected.start_time = current_time
                selected.response_time = current_time - selected.arrival_time
                print(f"t={current_time}: {selected.pid} starts running")
            elif last_pid is not None:
                 print(f"t={current_time}: {selected.pid} starts running (resume)")
                 
            last_process = selected
            last_pid = selected.pid

        # 4. Execute for 1 tick
        selected.remaining_time -= 1
        
        if timeline and timeline[-1][2] == selected.pid and timeline[-1][1] == current_time:
             timeline[-1] = (timeline[-1][0], current_time + 1, selected.pid)
        else:
             timeline.append((current_time, current_time + 1, selected.pid))
             
        current_time += 1
        
        # 5. Check completion
        if selected.remaining_time == 0:
            selected.completion_time = current_time
            completed_count += 1
            print(f"t={current_time}: {selected.pid} finishes")
            # We do NOT reset last_pid here, so we remember who ran last
            # We only reset last_process to ensure we don't log "preempted" for a finished process
            last_process = None 
            
    return processes, timeline, context_switches