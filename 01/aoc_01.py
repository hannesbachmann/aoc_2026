""" AOC 2026 day 1 """
import numpy as np

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = np.asarray([int(i) for i in input_reader(input_file)])
    ucount = np.unique_counts(data)
    return ucount.values[np.argsort(ucount.counts)][-3:].prod()

def run_part2(input_file: str):
    data = np.asarray([int(i) for i in input_reader(input_file)])
    ucount = np.unique_counts(data)
    return ucount.values[np.argsort(ucount.counts)][:3].prod()

if __name__ == '__main__':
    print(f'Solution to task 1.1 is {run_part1(input_file="aoc_01_input.txt")}')
    print(f'Solution to task 1.2 is {run_part2(input_file="aoc_01_input.txt")}')