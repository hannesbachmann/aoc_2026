""" AOC 2026 day 9 """
import numpy as np
from numba import njit
import sys

sys.setrecursionlimit(10**6)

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
    dir_list = [top, bottom, left, right, ntop, nbottom, nleft, nright]

    # build field for all traces that can be definitely set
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
                field, changed = check_placement(field, '7', ntop + ['.'], bottom, left, nright + ['.'], changed, 7)
                field, changed = check_placement(field, '7', ntop, bottom + ['.'], left + ['.'], nright, changed, 7)
            elif o == 'L':
                field, changed = check_placement(field, 'L', top + ['.'], nbottom, nleft, right + ['.'], changed, 11)
                field, changed = check_placement(field, 'L', top, nbottom + ['.'], nleft + ['.'], right, changed, 11)
            elif o == 'J':
                field, changed = check_placement(field, 'J', top + ['.'], nbottom, left + ['.'], nright, changed, 13)
                field, changed = check_placement(field, 'J', top, nbottom + ['.'], left, nright + ['.'], changed, 13)
            pass
        diff = len(changed) - len_before
    n_coding = {options[i]: i for i in range(6)}

    # try to place additional traces recursively
    h, w = field.shape
    field_options = np.zeros(shape=(h, w, 6), dtype=np.uint8)
    for i in range(h):
        for j in range(w):
            if field[j, i] in n_coding.keys():
                field_options[j, i, n_coding[field[j, i]]] = 1
    h, w = field.shape
    full_field = field.copy()
    nv, nc = np.unique_counts(field)
    nc_sum = sum(nc[nv != '#'])

    def rec_placement(curr_field, r_counter, c_counter):
        if r_counter == h-2:
            c_counter += 1
            r_counter = 1
        else:
            r_counter += 1
        if c_counter == w-1:
            visited_nodes = np.zeros(shape=nc_sum, dtype=int)  # collection of all visited positions
            if not no_cycle(curr_field, visited_nodes, nc_sum, 1, 1):
                print('----cycle----')
                return None
            print('----no cycle----')
            return curr_field
        # print(r_counter, c_counter, curr_field[r_counter, c_counter])
        j = r_counter
        i = c_counter
        if field[j, i] == '.':
            # not already filled
            c = single_check(curr_field, i, j, top + ['.'], bottom + ['.'], nleft + ['.'], nright + ['.'])
            if c:
                tmp_field = curr_field.copy()
                tmp_field[j, i] = '|'
                visited_nodes = np.zeros(shape=nc_sum, dtype=int)
                if no_cycle(tmp_field, visited_nodes, nc_sum, j, i):
                    tmp_field = rec_placement(tmp_field, r_counter, c_counter)
                    if tmp_field is not None:
                        full_field[j, i] = '|'
                        return tmp_field
            c = single_check(curr_field, i, j, ntop + ['.'], nbottom + ['.'], left + ['.'], right + ['.'])
            if c:
                tmp_field = curr_field.copy()
                tmp_field[j, i] = '-'
                visited_nodes = np.zeros(shape=nc_sum, dtype=int)
                if no_cycle(tmp_field, visited_nodes, nc_sum, j, i):
                    tmp_field = rec_placement(tmp_field, r_counter, c_counter)
                    if tmp_field is not None:# and check_cycle(tmp_field):
                        full_field[j, i] = '-'
                        return tmp_field
            c = single_check(curr_field, i, j, ntop + ['.'], bottom + ['.'], nleft + ['.'], right + ['.'])
            if c:
                tmp_field = curr_field.copy()
                tmp_field[j, i] = 'F'
                visited_nodes = np.zeros(shape=nc_sum, dtype=int)
                if no_cycle(tmp_field, visited_nodes, nc_sum, j, i):
                    tmp_field = rec_placement(tmp_field, r_counter, c_counter)
                    if tmp_field is not None:# and check_cycle(tmp_field):
                        full_field[j, i] = 'F'
                        return tmp_field
            c = single_check(curr_field, i, j, ntop + ['.'], bottom + ['.'], left + ['.'], nright + ['.'])
            if c:
                tmp_field = curr_field.copy()
                tmp_field[j, i] = '7'
                visited_nodes = np.zeros(shape=nc_sum, dtype=int)
                if no_cycle(tmp_field, visited_nodes, nc_sum, j, i):
                    tmp_field = rec_placement(tmp_field, r_counter, c_counter)
                    if tmp_field is not None:# and check_cycle(tmp_field):
                        full_field[j, i] = '7'
                        return tmp_field
            c = single_check(curr_field, i, j, top + ['.'], nbottom + ['.'], nleft + ['.'], right + ['.'])
            if c:
                tmp_field = curr_field.copy()
                tmp_field[j, i] = 'L'
                visited_nodes = np.zeros(shape=nc_sum, dtype=int)
                if no_cycle(tmp_field, visited_nodes, nc_sum, j, i):
                    tmp_field = rec_placement(tmp_field, r_counter, c_counter)
                    if tmp_field is not None:# and no_cycle(tmp_field):
                        full_field[j, i] = 'L'
                        return tmp_field
            c = single_check(curr_field, i, j, top + ['.'], nbottom + ['.'], left + ['.'], nright + ['.'])
            if c:
                tmp_field = curr_field.copy()
                tmp_field[j, i] = 'J'
                visited_nodes = np.zeros(shape=nc_sum, dtype=int)
                if no_cycle(tmp_field, visited_nodes, nc_sum, j, i):
                    tmp_field = rec_placement(tmp_field, r_counter, c_counter)
                    if tmp_field is not None:# and no_cycle(tmp_field):
                        full_field[j, i] = 'J'
                        return tmp_field
            # dead end, no tile can be placed at this position
            return None
        else:
            tmp_field = rec_placement(curr_field, r_counter, c_counter)
            if tmp_field is not None:# and no_cycle(tmp_field):
                return tmp_field
            return None
        print('~~~~~~~~~~~~~~~~~~~~~')
    r_counter_s = 0
    c_counter_s = 1
    res_field = rec_placement(field, r_counter_s, c_counter_s)
    for i in range(h):
        print(full_field[i])
    res_total = calc_print_time(full_field)
    return res_total

@njit()
def single_check(field, i, j, cont, conb, conl, conr):
    t = field[j - 1, i]
    b = field[j + 1, i]
    l = field[j, i - 1]
    r = field[j, i + 1]
    if t in cont and b in conb and l in conl and r in conr:
        return True
    return False

@njit()
def no_cycle(field, visited_nodes, nc_sum, px, py):
    # check it the field contains a cycle
    # w, h = field.shape
    if field[px, py] == '|':
        # start down
        out = (1, 0)
    elif field[px, py] == '-':
        # start right
        out = (0, 1)
    elif field[px, py] == 'F':
        # start down
        out = (1, 0)
    elif field[px, py] == '7':
        # start down
        out = (1, 0)
    elif field[px, py] == 'L':
        # start up
        out = (-1, 0)
    elif field[px, py] == 'J':
        # start up
        out = (-1, 0)
    else:
        print('fail')
        out = (1, 0)
    c = 0
    for i in range(nc_sum):
    # while not dupl and len(visited_nodes) < nc_sum:
        px = px + out[0]
        py = py + out[1]
        curr = field[px, py]
        # print(curr, px, py, out)
        if curr == '#':
            print(px, py)
        if curr == '.':
            return True
        if out == (-1, 0) and curr == '|':
            # enter bottom, leave top
            out = (-1, 0)
        elif out == (1, 0) and curr == '|':
            # enter top, leave down
            out = (1, 0)
        elif out == (0, -1) and curr == '-':
            # enter right leave left
            out = (0, -1)
        elif out == (0, 1) and curr == '-':
            # enter left, leave right
            out = (0, 1)
        elif out == (-1, 0) and curr == 'F':
            # enter bottom, leave right
            out = (0, 1)
        elif out == (0, -1) and curr == 'F':
            # enter right, leave down
            out = (1, 0)
        elif out == (-1, 0) and curr == '7':
            # enter bottom, leave left
            out = (0, -1)
        elif out == (0, 1) and curr == '7':
            # enter left, leave down
            out = (1, 0)
        elif out == (1, 0) and curr == 'L':
            # enter top, leave right
            out = (0, 1)
        elif out == (0, -1) and curr == 'L':
            out = (-1, 0)
        elif out == (1, 0) and curr == 'J':
            # enter top, leave left
            out = (0, -1)
        elif out == (0, 1) and curr == 'J':
            # enter left, leave top
            out = (-1, 0)
        # tmp_field = field.copy()
        # tmp_field[px, py] = 'X'
        visited_nodes[c] = 1000*px + py
        c += 1
    if has_duplicates(visited_nodes):
        # cycle found or not all visited
        return False
    return True

@njit
def has_duplicates(arr):
    n = arr.size
    if n < 2:
        return False
    sorted_arr = np.sort(arr)
    for i in range(1, n):
        if sorted_arr[i] == sorted_arr[i - 1]:
            return True
    return False


if __name__ == '__main__':
    # print(f'Solution to task 9.1 is {run_part1(input_file="aoc_09_input.txt")}')
    print(f'Solution to task 9.2 is {run_part2(input_file="aoc_09_input.txt")}')