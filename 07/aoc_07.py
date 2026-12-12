""" AOC 2026 day 7 """
import sys
import numpy as np

sys.setrecursionlimit(10**8)

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    data_sep = [i.split(' ') for i in data]
    """NOTES:
    - 3 rules
    -- X is at 123,456      -> location X is at position (123, 456)
    -- Y is -2,+8 from X    -> location Y is at position (X_x-2, X_y+8)
    -- Z is between X and Y -> location Z is at position ((X_x + Y_x)//2, (X_y + Y_y)//2)
    - where to find SHOVEL?
    """
    #global rel_pos
    #global between
    global known_pos
    known_pos = {rule[0]: [int(rule[-1].split(',')[0]), int(rule[-1].split(',')[1])] for rule in data_sep if 'at' in rule}
    rel_pos = {rule[0]: [rule[-1], [int(rule[2].split(',')[0]), int(rule[2].split(',')[1])]] for rule in data_sep if 'from' in rule}
    between = {rule[0]: [rule[3], rule[-1]] for rule in data_sep if 'between' in rule}

    shovel_pos = resolve_pos("SHOVEL")
    return str(f"{shovel_pos[0]},{shovel_pos[1]}")


def run_part2(input_file: str):
    data = input_reader(input_file)
    data_sep = [i.split(' ') for i in data]
    """NOTES:
    - 3 rules
    -- X is at 123,456      -> location X is at position (123, 456)
    -- Y is -2,+8 from X    -> location Y is at position (X_x-2, X_y+8)
    -- Z is between X and Y -> location Z is at position ((X_x + Y_x)//2, (X_y + Y_y)//2)
    - we can also add the reverse position rules:
    -- Y is -2,+8 from X    -> location X is at position (Y_x+ -1*(-2), Y_y+ -1*(8))
    -- Z is between X and Y -> location X is at position (Y_x+ 2*Z_x, Y_y+ 2*Z_y)
    -- Z is between X and Y -> location Y is at position (X_x+ 2*Z_x, X_y+ 2*Z_y)
    - where to find X?
    """
    # global known_pos
    abs_pos = {rule[0]: [int(rule[-1].split(',')[0]), int(rule[-1].split(',')[1])] for rule in data_sep if
                 'at' in rule}
    # unknown, known, (rel_x, rel_y)
    rel_pos = [[rule[0], rule[-1], [int(rule[2].split(',')[0]), int(rule[2].split(',')[1])]] for rule in data_sep if
               'from' in rule]
    k = len(rel_pos)
    for i in range(k):
        s, t, (tx, ty) = rel_pos[i]
        rel_pos.append([t, s, [-1*tx, -1*ty]])
    # unknown, known, known
    between = [[rule[0], rule[3], rule[-1]] for rule in data_sep if 'between' in rule]
    expand = []
    for i in range(len(between)):
        center, left, right = between[i]
        # unknown, known, known
        expand.append([left, center, right])
        expand.append([right, center, left])
    nodes = set(abs_pos.keys())
    for a, b, (x, y) in rel_pos:
        nodes.add(a)
        nodes.add(b)
    for a, b, c in between:
        nodes.add(a)
        nodes.add(b)
        nodes.add(c)
    for a, b, c in expand:
        nodes.add(a)
        nodes.add(b)
        nodes.add(c)

    build_grid(abs_pos, rel_pos, between, expand, nodes)
    # x_pos = resolve_pos("X", rel_pos, between, expand)
    return str(f"{x_pos[0]},{x_pos[1]}")


def build_grid(abs_pos, rel_pos, between, expand, nodes):
    # grid = np.zeros(shape=(100000, 100000), dtype=str)
    cn = set()
    rn = set([i[0] for i in rel_pos])
    bn = set([i[0] for i in between])
    en = set([i[0] for i in expand])
    # view coordinates separately
    # relative position == 0 in one direction: one coordinate can be set as equal.
    # between a, b, c: rel_a_b_x == 0 and a is known -> cx = (ax, ?)
    # between a, b, c: rel_b_c_y == 0 additionally -> cx = (ax, ay)

    while len(nodes) > 0 and 'X' not in cn:
        nc = nodes.copy()
        for n in nc:
            if n in abs_pos:
                # grid[abs_pos[n][0], abs_pos[n][1]] = n
                abs_pos[n] = [abs_pos[n][0], abs_pos[n][1]]
                nodes.remove(n)
                cn.add(n)
            for a, b, (rx, ry) in rel_pos:
                if a == n and b in cn:
                    t_pos = abs_pos[b]
                    abs_pos[n] = [t_pos[0] + rx, t_pos[1] + ry]
                    #nodes.remove(n)
                    cn.add(n)
            for a, b, c in between:
                if a == n:
                    for d, e, (rx, ry) in rel_pos:
                        if d == a and e == b:
                            if rx == 0 and c in cn:
                                print('~~')
                            if ry == 0 and c in cn:
                                print('~~')
                if a == n and b in cn and c in cn:
                    t1_pos = abs_pos[b]
                    t2_pos = abs_pos[c]
                    abs_pos[n] = [(t1_pos[0] + t2_pos[0]) // 2, (t1_pos[1] + t2_pos[1]) // 2]
                    #nodes.remove(n)
                    cn.add(n)
            for a, b, c in expand:
                if a == n:
                    for d, e, (rx, ry) in rel_pos:
                        if d == a and e == b:
                            if rx == 0 and c in cn:
                                print('~~')
                            if ry == 0 and c in cn:
                                print('~~')
                if a == n and b in cn and c in cn:
                    t1_pos = abs_pos[b]
                    t2_pos = abs_pos[c]
                    abs_pos[n] = [t1_pos[0] + 2 * (t1_pos[0] - t2_pos[0]), t1_pos[1] + 2 * (t1_pos[1] - t2_pos[1])]
                    #nodes.remove(n)
                    cn.add(n)
    pass

def resolve_pos(symbol, rel_pos, between, expand):
    if symbol in known_pos:
        # end reached
        return known_pos[symbol]
    if symbol in rel_pos:
        # one unknown
        rp = rel_pos[symbol]
        #rel_pos.pop(symbol)
        target, [rx, ry] = rp
        res = resolve_pos(target, rel_pos, between, expand)
        if res is not None:
            tx, ty = res
            symbol_pos = [tx+rx, ty+ry]
            known_pos[symbol] = symbol_pos
            return symbol_pos
    if symbol in between:
        # two unknown
        target1, target2 = between[symbol]
        #between.pop(symbol)
        res1 = resolve_pos(target1, rel_pos, between, expand)
        res2 = resolve_pos(target2, rel_pos, between, expand)
        if res2 is not None and res1 is not None:
            tx1, ty1 = res1
            tx2, ty2 = res2
            symbol_pos = [(tx1+tx2)//2, (ty1+ty2)//2]
            known_pos[symbol] = symbol_pos
            return symbol_pos
    if symbol in expand:
        # this rule is only for part 2 and should not trigger in part 1
        target1, target2 = expand[symbol]
        #expand.pop(symbol)
        res1 = resolve_pos(target1, rel_pos, between, expand)
        res2 = resolve_pos(target2, rel_pos, between, expand)
        if res2 is not None and res1 is not None:
            tx1, ty1 = res1
            tx2, ty2 = res2
            symbol_pos = [tx1 + 2*(tx1-tx2), ty1 + 2*(ty1-ty2)]
            known_pos[symbol] = symbol_pos
            return symbol_pos
    return None

if __name__ == '__main__':
    #print(f'Solution to task 7.1 is {run_part1(input_file="aoc_07_input.txt")}')
    print(f'Solution to task 7.2 is {run_part2(input_file="aoc_07_input.txt")}')