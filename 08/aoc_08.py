""" AOC 2026 day 8 """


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
    return 0

if __name__ == '__main__':
    print(f'Solution to task 8.1 is {run_part1(input_file="aoc_08_input.txt")}')
    print(f'Solution to task 8.2 is {run_part2(input_file="aoc_08_input.txt")}')