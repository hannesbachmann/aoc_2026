""" AOC 2026 day 8 """
from numba import njit


def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    seed = data[0].split(' ')[-1]
    pw_start = int(data[1].split(' ')[-1])
    pw_len = int(data[2].split(' ')[-1])
    min_len = pw_len + pw_start
    # expand string
    expanded = seed
    n = 0
    while len(expanded) <= min_len:
        expanded = expanded + expanded[n:n+n+1][::-1]
        # print(n, expanded)
        n += 1
    pw = expanded[pw_start-1:pw_start+pw_len+-1]
    return pw

def run_part2(input_file: str):
    addition = 100000000000000
    data = input_reader(input_file)
    seed = data[0].split(' ')[-1]
    pw_start = int(data[1].split(' ')[-1]) + addition
    pw_len = int(data[2].split(' ')[-1])
    min_len = pw_len + pw_start
    # calc max length and iterations needed
    n = 0
    l = len(seed)
    rel_seed = seed
    while l <= min_len:
        l = l+n+1
        n = n+1
    max_i = n+n
    used_n = n
    n = 0
    # expand only necessary steps
    while len(rel_seed) < max_i+pw_len:
        rel_seed = expand(rel_seed, n)
        # expanded = expand(expanded, n)[:]
        if n % 1000 == 0:
            print(n, len(rel_seed))
        n += 1
    # derive pw from last expansion snipped
    rel_pw_prev = rel_seed[used_n-2:used_n+used_n-2][::-1]
    rel_pw = rel_seed[used_n-1:used_n+used_n-1][::-1]
    full = rel_pw_prev + rel_pw
    pw = full[len(full) - (l-pw_start)-1:len(full)-(l-pw_start)+pw_len-1]
    return pw

@njit()
def expand(expanded, n):
    return expanded + expanded[n:n+n+1][::-1]

if __name__ == '__main__':
    print(f'Solution to task 8.1 is {run_part1(input_file="aoc_08_input.txt")}')
    print(f'Solution to task 8.2 is {run_part2(input_file="aoc_08_input.txt")}')