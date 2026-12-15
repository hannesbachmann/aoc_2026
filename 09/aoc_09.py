""" AOC 2026 day 9 """
import numpy as np

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    """
    # is an obstruction; no traces can pass through this tile.
    . is a damaged trace. A trace clearly was supposed to be here, but you can't tell what shape it needs to be.
    | is a vertical trace. It connects to the tiles above and below it.
    - is a horizontal trace. It connects to its left and right.
    The last four types of tiles are all corner-shaped traces:
        F connects to the tile below it and the tile to the right.
        7 connects to the tile below it and the tile to the left.
        L connects to the tile above it and the tile to the right.
        J connects to the tile above it and the tile to the left.
    """
    options = ['|', '-', 'F', '7', 'L', 'J']
    # conditions
    top = ['|', 'F', '7']
    bottom = ['|', 'L', 'J']
    left = ['-', 'F', 'L']
    right = ['-', '7', 'J']
    ntop = list(set(options) - set(top)) + ['#']
    nleft = list(set(options) - set(left)) + ['#']
    nbottom = list(set(options) - set(bottom)) + ['#']
    nright = list(set(options) - set(right)) + ['#']

    field = np.asarray([[d for d in row] for row in data])
    field = np.pad(field, pad_width=1, mode='constant', constant_values='#')
    diff = 1
    changed = []
    while diff != 0:
        len_before = len(changed)
        for o in options:
            if o == '|':
                field, changed = check_placement(field, '|', top, bottom, nleft + ['.'], nright + ['.'], changed, 2)
                field, changed = check_placement(field, '|', top + ['.'], bottom + ['.'], nleft, nright, changed, 2)
            elif o == '-':
                field, changed = check_placement(field, '-', ntop + ['.'], nbottom + ['.'], left, right, changed, 3)
                field, changed = check_placement(field, '-', ntop, nbottom, left + ['.'], right + ['.'], changed, 3)
            elif o == 'F':
                field, changed = check_placement(field, 'F', ntop + ['.'], bottom, nleft + ['.'], right, changed, 5)
                field, changed = check_placement(field, 'F', ntop, bottom + ['.'], nleft, right + ['.'], changed, 5)
            elif o == '7':
                field, changed = check_placement(field, '7', ntop + ['.'], bottom, left, nright + ['.'], changed,7)
                field, changed = check_placement(field, '7', ntop, bottom + ['.'], left + ['.'], nright, changed, 7)
            elif o == 'L':
                field, changed = check_placement(field, 'L', top + ['.'], nbottom, nleft, right + ['.'], changed, 11)
                field, changed = check_placement(field, 'L', top, nbottom + ['.'], nleft + ['.'], right, changed, 11)
            elif o == 'J':
                field, changed = check_placement(field, 'J', top + ['.'], nbottom, left + ['.'], nright, changed, 13)
                field, changed = check_placement(field, 'J', top, nbottom + ['.'], left, nright + ['.'], changed, 13)
            pass
        diff = len(changed) - len_before
    total = calc_print_time(field)
    return total


def calc_print_time(board):
    sum_c = 0
    cost = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13}
    a, b = board.shape
    for row in range(1, a-1, 1):
        for col in range(1, b-1, 1):
            if board[row, col] not in ['#', '.']:
                tc = cost[board[row, col]] * (1 + (row - 1) + (col - 1) * 1000)
                sum_c += tc
    return sum_c

def check_placement(field, trace, cont, conb, conl, conr, change, cost):
    h, w = field.shape
    for i in range(1, h-1, 1):      # y - rows
        for j in range(1, w-1, 1):  # x - cols
            if field[j, i] == '.':
                t = field[j-1, i]
                b = field[j+1, i]
                l = field[j, i-1]
                r = field[j, i+1]
                # print(field[j, i], trace, i, j, t, b, l, r)
                if t in cont and b in conb and l in conl and r in conr:
                    field[j, i] = trace
                    tc = cost * (1 + (i-1) + (j-1)*1000)
                    change.append(tc)
    return field, change

def run_part2(input_file: str):
    return 0

if __name__ == '__main__':
    print(f'Solution to task 9.1 is {run_part1(input_file="aoc_09_input.txt")}')
    print(f'Solution to task 9.2 is {run_part2(input_file="aoc_09_input.txt")}')