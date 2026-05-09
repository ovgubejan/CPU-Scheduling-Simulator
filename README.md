CPU Process Scheduling Simulator

Student Name: Övgü Bejan Taburoğlu
Student ID: 230201020
Section: 3

Project Overview

This project simulates 6 different CPU scheduling algorithms in Python 3. It calculates metrics like Waiting Time, Turnaround Time, and Response Time, and generates comparison graphs.

Dependencies

Python 3.x

matplotlib (pip install matplotlib)

How to Run

1. Run a Single Algorithm 

-FCFS
python scheduler.py --input processes.txt --algo FCFS

-SJF
python scheduler.py --input processes.txt --algo SJF

-SRTF
python scheduler.py --input processes.txt --algo SRTF

-RR
python scheduler.py --input processes.txt --algo RR --quantum 4

-PRIO_NP
python scheduler.py --input processes.txt --algo PRIO_NP

-PRIO_P
python scheduler.py --input processes.txt --algo PRIO_P


2. Run All Algorithms & Generate Graphs

python scheduler.py --input processes.txt --algo FCFS
python scheduler.py --input processes.txt --algo SJF
python scheduler.py --input processes.txt --algo SRTF
python scheduler.py --input processes.txt --algo RR --quantum 4
python scheduler.py --input processes.txt --algo PRIO_NP
python scheduler.py --input processes.txt --algo PRIO_P


Algorithms Implemented

This simulator implements the following algorithms using a modular approach:

FCFS (First-Come, First-Served): Processes are executed strictly in the order of their arrival time.

SJF (Shortest Job First - Non-Preemptive): Selects the waiting process with the smallest burst time. Once started, it runs to completion.

SRTF (Shortest Remaining Time First - Preemptive): If a new process arrives with a shorter remaining time than the current one, the CPU preempts the current process.

RR (Round Robin): Processes are executed in a cyclic queue. Each process runs for a maximum of the time quantum (Q) before being switched out.

Priority (Non-Preemptive): Selects the process with the highest priority (lowest numerical value).

Priority (Preemptive): If a process arrives with a higher priority (lower value) than the current one, the CPU preempts the current process.

Discussion of Results

Which Algorithm Performed Best?

SRTF (Shortest Remaining Time First) performed the best in this simulation, achieving the lowest Average Waiting Time of 6.50s.

Reason: By prioritizing processes with the least amount of work left, SRTF clears short jobs quickly, which drastically reduces the length of the ready queue and the total time other processes spend waiting.

Surprising Behaviours / Key Observations

Round Robin (RR) had the worst performance in this specific test case (Average Waiting Time: 12.75s).

Observation: With a small time quantum (Q=2), the Round Robin algorithm triggered 12 Context Switches, which is significantly higher than any other algorithm (most had 3 or 4).

Conclusion: This demonstrates the trade-off of Round Robin: while it provides fair response times, a quantum that is too small (relative to burst times) introduces high overhead due to frequent context switching, increasing the total waiting time for all processes.