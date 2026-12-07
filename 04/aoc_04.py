""" AOC 2026 day 1 """


def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    return 0

def run_part2(input_file: str):
    return 0

if __name__ == '__main__':
    print(f'Solution to task 1.1 is {run_part1(input_file="aoc_01_input.txt")}')
    print(f'Solution to task 1.2 is {run_part2(input_file="aoc_01_input.txt")}')