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
    # get the order of the different instructions
    spacing_dist = 0
    best_values = []
    left = list(available.values)
    prev_val = 1    # start symbol
    while len(left) > 0:
        prev_val, dist = find_best(prev_val, left)
        left.remove(prev_val)
        best_values.append(prev_val)
        spacing_dist += dist
    # fill with instruction duplications
    base_dist = (available.counts - 1).sum()*6      # all in-between same instruction
    return base_dist + spacing_dist

def find_best(prev_val, options):
    best_score = 0
    best_val = 0
    for o in options:
        if o < prev_val:
            dist = 6 - prev_val + o
        elif o > prev_val:
            dist = o - prev_val
        else:
            dist = 6
        if dist > best_score:
            best_score = dist
            best_val = o
    return best_val, best_score


if __name__ == '__main__':
    print(f'Solution to task 2.1 is {run_part1(input_file="aoc_02_input.txt")}')
    print(f'Solution to task 2.2 is {run_part2(input_file="aoc_02_input.txt")}')