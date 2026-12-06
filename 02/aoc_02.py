""" AOC 2026 day 2 """
import numpy as np

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    program = input_reader(input_file)[0]
    translater = {'r': 1, 'o': 2, 'y': 3, 'g': 4, 'b': 5, 'v': 6}
    program = np.asarray([int(translater[i]) for i in program])
    # dist_arr = []
    dist_sum = 0
    prev_val = 1
    for val in program:
        if val > prev_val:
            # dist_arr.append(val - prev_val)
            dist_sum += (val - prev_val)
        elif val == prev_val:
            # dist_arr.append(6)
            dist_sum += 6
        elif val < prev_val:
            # dist_arr.append(6 - prev_val + val)
            dist_sum += (6 - prev_val + val)
        prev_val = val
    return dist_sum

def run_part2(input_file: str):
    program = input_reader(input_file)[0]
    translater = {'r': 1, 'o': 2, 'y': 3, 'g': 4, 'b': 5, 'v': 6}
    program = np.asarray([int(translater[i]) for i in program])
    available = np.unique_counts(program)
    # best option: same or reverse order (max dist in the cycle)
    # duplicates are filled (cycle distance 6)
    base_dist = (available.counts - 1).sum()*6      # all in-between
    return 0

if __name__ == '__main__':
    print(f'Solution to task 2.1 is {run_part1(input_file="aoc_02_input.txt")}')
    print(f'Solution to task 2.2 is {run_part2(input_file="aoc_02_example.txt")}')