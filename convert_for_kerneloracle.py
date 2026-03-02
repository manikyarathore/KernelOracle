import re
import csv

input_file = "./data/sched_script.txt"
output_file = "./data/scheduling_data_new.csv"

task_lookup = {}
task_counter = 1

with open(input_file, "r") as f:
    lines = f.readlines()

with open(output_file, "w", newline="") as csvfile:
    writer = csv.writer(csvfile)
    writer.writerow(["task_code", "time", "name", "pid"])

    for line in lines:
        if "sched_switch" not in line:
            continue

        # extract timestamp
        time_match = re.search(r'\d+\.\d+:', line)
        if not time_match:
            continue
        timestamp = time_match.group(0).strip(":")

        # extract next task (the one scheduled)
        match = re.search(r'==>\s(.+?)\s\[\d+\]', line)
        if not match:
            continue

        task = match.group(1)   # e.g. migration/0:18

        if ":" not in task:
            continue

        name, pid = task.rsplit(":",1)

        # assign numeric code
        if task not in task_lookup:
            task_lookup[task] = str(task_counter)
            task_counter += 1

        task_code = task_lookup[task]

        writer.writerow([task_code, timestamp, name, pid])

print("Dataset ready for KernelOracle model!")
