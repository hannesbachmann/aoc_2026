""" AOC 2026 day 5 """
from itertools import product
import math
from functools import lru_cache
import sys

sys.setrecursionlimit(10**6)

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    instructions = [i[1:-1] for i in data[0].split(sep=' ')]
    """Notes:
    - one solution is no button -> res=0
    - a single digit needs to be at the start OR a instruction 0->X
    - all single digit instructions are a solution -> res=digit
    - - - - - - - - - - - - - - - - - - - - - 
    - create all combinations of instruction chains up to length 2 (single digit + instruction chain)
    - evaluate instruction chain starting from single digit
    - add chain result to set if not already contained
    - sum(result_set) is the result
    """
    # add default cases
    starting_instr = [i for i in instructions if i.isdigit()]
    for i in instructions:
        if i.startswith('0->'):
            starting_instr.append(int(i[-1]))
    res_set = set()
    res_set.add(0)
    for i in starting_instr:
        res_set.add(int(i))
    # add at most two length instruction combinations
    for chain_len in range(1, 3, 1):
        for s in starting_instr:
            i_chain = list(product(instructions, repeat=chain_len))
            for c in i_chain:
                res_set.add(calc_num(c, int(s)))
    return sum(res_set)

def calc_num(instructions, start):
    # execute instructions
    total = start
    for i in instructions:
        if i.startswith('*'):
            total *= int(i[1:])
        elif i.startswith('/'):
            total = math.floor(total / int(i[1:]))
        elif i.isdigit():
            total = int(str(total) + i)
        elif i == 'oct':
            total = int(oct(total)[2:])
        elif i == 'bksp':
            total = int(str(total)[:-1]) if total > 9 else 0
        else:
            total = int(str(total).replace(i[0], i[-1]))
    return total


def run_part2(input_file: str):
    data = input_reader(input_file)
    global instructions
    instructions = [i[1:-1] for i in data[0].split(sep=' ')]
    """Notes:
    - one solution is no button -> res=0
    - a single digit needs to be at the start OR a instruction 0->X
    - all single digit instructions are a solution -> res=digit
    - RULES:
    - total>5000 -> [*X] can be skipped
    - total==0 -> [*X] can be skipped
    - total>999 -> [X] can be skipped
    - total>4095 -> [oct] can be skipped (oct(4096)=10000 and oct(4095)=7777)
    - total==0 -> [oct] can be skipped
    - total<10 -> [bksp] results in 0
    - total==0 -> [bksp] can be skipped
    - total<N -> [/N] results in 0
    - total==0 -> [/N] can be skipped
    - total does not contain N -> [N->X] can be skipped
    - avoid loops: result of a evaluation is already in set -> skip
    - - - - - - - - - - - - - - - - - - - - -
    """
    global curr_set
    curr_set = set()
    curr_set.add(0)
    # gather start instructions
    starting_instr = [int(i) for i in instructions if i.isdigit()]
    for i in instructions:
        if i.startswith('0->'):
            starting_instr.append(int(i[-1]))
    # run recursive instruction calls with curr_set as cache
    for s in starting_instr:
        curr_set.add(s)
        eval_instructions(s)
    return sum(curr_set)

#@lru_cache(maxsize=None)
def eval_instructions(total):
    # execute all instructions
    for i in instructions:
        tmp_res = execute(i, total)
        # result already exist -> loop found -> skip for this instruction
        if tmp_res != total and not tmp_res in curr_set:
            # result is new -> add value and recursive call instructions on that value
            curr_set.add(tmp_res)
            eval_instructions(tmp_res)

def execute(i, total):
    # execute a single instruction, do nothing if result > 9999
    new_total = total
    if i.startswith('*'):
        new_total *= int(i[1:])
    elif i.startswith('/'):
        new_total = math.floor(total / int(i[1:]))
    elif i.isdigit():
        new_total = int(str(total) + i)
    elif i == 'oct':
        new_total = int(oct(total)[2:])
    elif i == 'bksp':
        new_total = int(str(total)[:-1]) if total > 9 else 0
    else:
        new_total = int(str(total).replace(i[0], i[-1]))
    if new_total > 9999:
        return total
    return new_total

if __name__ == '__main__':
    print(f'Solution to task 5.1 is {run_part1(input_file="aoc_05_input.txt")}')
    print(f'Solution to task 5.2 is {run_part2(input_file="aoc_05_input.txt")}')