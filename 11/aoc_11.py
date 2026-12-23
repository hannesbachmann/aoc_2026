""" AOC 2026 day 11 """
from itertools import accumulate
import numba
from numba import njit
import re
import numpy as np


def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    acc = 2026
    for instruction in data:
        seg = np.asarray(instruction.split(' '))
        acc = interpret_instruction(acc, seg)
    return acc

def combine_instructions(instructions):
    dense_instructions = []
    inst = []
    for instruction in instructions:
        if '>' in instruction or '<' in instruction:
            if len(inst) > 0:
                op, value = combine(inst)
                if op == 0:
                    dense_instructions.append(f"acc = acc + {int(value)}")
                else:
                    dense_instructions.append(f"acc = {int(value)} - acc")
            inst = []
            dense_instructions.append(instruction)
        else:
            seg = np.asarray(instruction.split(' '))
            if '+' in seg:
                inst.append((0, int(seg[-1])))
            else:
                inst.append((0, int(seg[2])))
    if len(inst) > 0:
        op, value = combine(inst)
        if op == 0:
            dense_instructions.append(f"acc = acc + {int(value)}")
        else:
            dense_instructions.append(f"acc = {int(value)} - acc")
    return dense_instructions


#@njit
def combine(instructions):
    a = 1.0
    b = 0.0
    for op, value in instructions:
        if op == 0:       # acc = acc + value
            b += value
        elif op == 1:     # acc = value - acc
            a = -a
            b = value - b
    if a == 1.0:
        return 0, b       # acc = acc + b
    else:
        return 1, b       # acc = b - acc

#@jit
def interpret_instruction(accumulator: int, segments):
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

def inverse_interpret(accumulator: int, segments):
    if '+' in segments:
        # acc = acc + X
        p = accumulator - int(segments[4])
    else:
        # acc = X - acc
        p = int(segments[2]) + accumulator
    if len(segments) == 5:
        # no constraint -> only one prev value
        return p
    else:
        # conditional instructions
        if '>' in segments and p > int(segments[-1]):
            # acc = X - prev_acc if prev_acc > Y
            # prev_acc = X + acc
            return p
        elif '<' in segments and p < int(segments[-1]):
            return p
    return accumulator

def run_part2(input_file: str):
    data = input_reader(input_file)
    res = find_inputs(data, 2026)
    return len(res)


@numba.njit
def reverse_step(value, op, c, t):
    out = np.empty(2, dtype=np.int64)
    n = 0

    if op == 0:
        out[n] = value - c
        n += 1

    elif op == 1:
        out[n] = c - value
        n += 1

    elif op == 2 or op == 3:
        candidate = value - c

        if (op == 2 and candidate < t) or \
           (op == 3 and candidate > t):
            out[n] = candidate
            n += 1

        if (op == 2 and value >= t) or \
           (op == 3 and value <= t):
            out[n] = value
            n += 1

    elif op == 4 or op == 5:
        candidate = c - value

        if (op == 4 and candidate > t) or \
           (op == 5 and candidate < t):
            out[n] = candidate
            n += 1

        if (op == 4 and value <= t) or \
           (op == 5 and value >= t):
            out[n] = value
            n += 1

    return out, n


@numba.njit
def recurse(instructions, index, value, results):
    if index < 0:
        results.append(value)
        return

    op, c, t = instructions[index]

    candidates, n = reverse_step(value, op, c, t)

    for i in range(n):
        recurse(
            instructions,
            index - 1,
            candidates[i],
            results
        )


@numba.njit
def search(instructions, target):
    results = numba.typed.List.empty_list(
        numba.types.int64
    )

    recurse(
        instructions,
        len(instructions) - 1,
        target,
        results
    )

    return results


def find_inputs(instructions, target):
    parsed = parse_instructions(instructions)
    results = search(parsed, target)

    return sorted(set(results))


def parse_instructions(instructions):
    parsed = []

    for line in instructions:
        line = line.strip()

        m = re.fullmatch(
            r"acc\s*=\s*(?:(-?\d+)\s*-\s*acc|acc\s*\+\s*(-?\d+))"
            r"(?:\s+if\s+acc\s*([<>])\s*(-?\d+))?",
            line
        )

        if not m:
            raise ValueError(f"Invalid instruction: {line}")

        subtract, add, condition, threshold = m.groups()

        if subtract is not None:
            op = 1 if condition is None else (
                4 if condition == ">" else 5
            )
            constant = int(subtract)
        else:
            op = 0 if condition is None else (
                3 if condition == ">" else 2
            )
            constant = int(add)

        t = int(threshold) if threshold else 0
        parsed.append((op, constant, t))

    return np.array(parsed, dtype=np.int64)

if __name__ == '__main__':
    print(f'Solution to task 11.1 is {run_part1(input_file="aoc_11_input.txt")}')
    print(f'Solution to task 11.2 is {run_part2(input_file="aoc_11_input.txt")}')