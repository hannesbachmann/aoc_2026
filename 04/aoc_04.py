""" AOC 2026 day 4 """
from itertools import product, cycle, islice
import numpy as np
import math
from numba import njit

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def flatten_reduce(matrix):
    list = []
    for row in matrix:
        for col in row:
            list.append(col)
    return list

def run_part1(input_file: str):
    data = input_reader(input_file)
    translater = {'?': 0, 'r': 1, 'o': 2, 'y': 3, 'g': 4, 'b': 5, 'v': 6}
    # delete trailing ? symbols
    sequences = [np.asarray([translater[i] for i in row.rstrip('?')]) for row in data]
    """Notes:
    - trailing ? can be pruned
    - max length: first character to last non ?
    - min length: len(unique characters in seq)
    - - - - - - - - - - - - - - - - - - - - - - - -
    - only ? in the original seq: one symbol
    - ? can be replaced with: unique symbols in seq
    - Brute force generate options (factor up to max len with symbols)
    - Extend generated sequence by repetition until length
    - Fix known symbols at positions from original seq 
    - Test1: cross correlation substring over existing seq
    - Test2: lay generated and position-fixed string on original seq, text equal 
    """
    lengths = []
    for i, seq in enumerate(sequences):
        s_len = len(seq)
        if s_len == 0:
            lengths.append(1)
            continue
        # get num of ?
        n = np.count_nonzero(seq == 0)
        # get unique symbols
        if n > 0:
            u = np.unique(seq)[1:]
        else:
            u = np.unique(seq)
        min_len = len(u)
        # generate factor
        found = False
        for it in range(min_len, len(seq)+1):
            for p in product(u, repeat=it):
                extended = np.asarray(list(islice(cycle(p), s_len)))
                # extended[seq!=0] = seq[seq!=0]
                extended[seq==0] = 0
                if all(extended == seq):
                    lengths.append(it)
                    found = True
                    break
            if found:
                break
        print(f"{i} / {len(sequences)} sequences done.")
    return sum(lengths)

def run_part2(input_file: str):
    data = input_reader(input_file)
    translater = {'?': 0, 'r': 1, 'o': 2, 'y': 3, 'g': 4, 'b': 5, 'v': 6}
    # delete trailing ? symbols
    sequences = [np.asarray([translater[i] for i in row]) for row in data]
    long_seq = np.asarray(flatten_reduce(sequences))
    """Notes:
    - trailing ? can be pruned
    - max length: first character to last non ?
    - min length: len(unique characters in seq)
    - - - - - - - - - - - - - - - - - - - - - - - -
    - generated seq grows up to o. seq length
    - pad original seq with zeros to match multiple of generated seq length
    - split o. seq into segments of length g. seq, generates matrix of shape (o_seq//g_seq+1, g_seq) 
    - test for each column in the matrix, if all values are equal in that column, excluding zeros e.g. np.unique = 0, x or x
    """
    for l in range(1, len(long_seq), 1):
        # pad to a multiple of shifting seq
        padded = np.pad(long_seq, pad_width=(0, l - (len(long_seq) % l)), mode='constant', constant_values=0)        # split array into sequences of shifting seq length
        # split into generated seq
        split = np.reshape(padded, shape=(math.ceil(len(padded)/l), l))
        # check columns
        if check_col_same(split) == 1:
            return l
    return 0

# @njit(cache=True)
def check_col_same(matrix):
    for i in range(matrix.shape[1]):
        elem = np.unique(matrix[:, i])
        if len(elem) == 1:
            continue
        elif len(elem) == 2 and 0 in elem:
            continue
        else:
            return 0
    return 1


if __name__ == '__main__':
    # print(f'Solution to task 4.1 is {run_part1(input_file="aoc_04_input.txt")}')
    print(f'Solution to task 4.2 is {run_part2(input_file="aoc_04_input.txt")}')