""" AOC 2026 day 11 """


def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    acc = 2026
    for instruction in data:
        acc = interpret_instruction(instruction, acc)
    return acc

def interpret_instruction(instruction: str, accumulator: int):
    segments = instruction.split(' ')
    execute = False
    if len(segments) == 5:
        # no condition
        execute = True
    else:
        # conditional instructions
        if '>' in segments and accumulator > int(segments[-1]):
            execute = True
        elif '<' in segments and accumulator < int(segments[-1]):
            execute = True
    if execute:
        if '+' in segments:
            # acc = acc + X
            accumulator += int(segments[4])
        else:
            # acc = X - acc
            accumulator = int(segments[2]) - accumulator
    return accumulator

def run_part2(input_file: str):
    return 0

if __name__ == '__main__':
    print(f'Solution to task 11.1 is {run_part1(input_file="aoc_11_input.txt")}')
    print(f'Solution to task 11.2 is {run_part2(input_file="aoc_11_input.txt")}')