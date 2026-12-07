""" AOC 2026 day 3 """
import numpy as np
from scipy.signal import convolve2d
from numba import jit

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    translator = {'#': 1, '.': 0}
    data = input_reader(input_file)
    grid = np.asarray([[translator[i] for i in row] for row in data], dtype=np.uint8)
    sum_squares = 0
    for square_size in range(2, min(grid.shape)+1, 1):
        a = [0, 0]
        b = [square_size - 1, 0]
        c = [square_size - 1, square_size - 1]
        d = [0, square_size - 1]
        sum_squares += four_element_convolve(grid, a, b, c, d, square_size)
        # print(f"current square_size: {square_size} out of {min(grid.shape)}")
    return sum_squares

def run_part2(input_file: str):
    translator = {'#': 1, '.': 0}
    data = input_reader(input_file)
    grid = np.asarray([[translator[i] for i in row] for row in data], dtype=np.uint8)
    sum_squares = 0
    for square_size in range(1, min(grid.shape)+1, 1):
        max_offset = square_size
        for r in range(0, max_offset-1, 1):
            a = [0+r, 0]
            b = [square_size - 1, 0 + r]
            c = [square_size - 1 - r, square_size - 1]
            d = [0, square_size-1 - r]
            sum_squares += four_element_convolve(grid, a, b, c, d, square_size)
        # print(f"current square_size: {square_size} out of {min(grid.shape)}")
    return sum_squares

@jit(nopython=True)
def four_element_convolve(grid, a, b, c, d, ksize):
    ax, ay = a
    bx, by = b
    cx, cy = c
    dx, dy = d
    sum_squares = 0
    for row in range(grid.shape[0]-(ksize-1)):
        for col in range(grid.shape[1]-(ksize-1)):
            if grid[col+ax, row+ay] == 1 and grid[col+bx, row+by] == 1 and grid[col+cx, row+cy] == 1 and grid[col+dx, row+dy] == 1:
                sum_squares += 1
    return sum_squares


if __name__ == '__main__':
    print(f'Solution to task 3.1 is {run_part1(input_file="aoc_03_input.txt")}')
    print(f'Solution to task 3.2 is {run_part2(input_file="aoc_03_input.txt")}')