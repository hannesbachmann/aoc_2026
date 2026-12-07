""" AOC 2026 day 3 """
import numpy as np
from scipy.signal import convolve2d

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    translator = {'#': 1, '.': 0}
    data = input_reader(input_file)
    grid = np.asarray([[translator[i] for i in row] for row in data], dtype=np.uint8)
    sum_squares = 0
    for square_size in range(2, min(grid.shape)+1, 1):
        kernel = np.zeros(shape=(square_size, square_size), dtype=np.uint8)
        kernel[0, 0] = 1
        kernel[0, square_size-1] = 1
        kernel[square_size-1, square_size-1] = 1
        kernel[square_size-1, 0] = 1
        sum_squares += (convolve2d(grid, kernel, mode='same') == 4).astype(np.uint8).sum()
        print(f"current square_size: {square_size} out of {min(grid.shape)}")
    return sum_squares

def run_part2(input_file: str):
    return 0

if __name__ == '__main__':
    print(f'Solution to task 3.1 is {run_part1(input_file="aoc_03_input.txt")}')
    print(f'Solution to task 3.2 is {run_part2(input_file="aoc_03_example.txt")}')