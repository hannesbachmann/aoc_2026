""" AOC 2026 day 10 """
import numpy as np
import networkx as nx
import matplotlib.pyplot as plt
import copy
import sys

sys.setrecursionlimit(10**6)


def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    # plit into field matrices
    fields = []
    start = 0
    for i in range(len(data)):
        if data[i] == '' or i == len(data) - 1:
            fields.append(np.asarray([[c for c in r] for r in data[start:i+1] if r != '']))
            start = i
    # split fields further on robot level
    r_fields = []
    for i, field in enumerate(fields):
        r_fields.append([])
        start = 0
        for j in range(field.shape[1]):
            if len(np.unique(field[:, j])) == 1 and j != 0:
                r_fields[i].append(np.asarray([[c for c in r] for r in field[:, start:j+1]]))
                start = j
    path_lengths = []
    for i in range(len(r_fields)):
        # first split
        path_lengths.append([])
        for j in range(len(r_fields[i])):
            # single robot level split
            field = r_fields[i][j]
            # shortest path from robot @ to goal S
            G, r, s = create_grid_graph(field)
            # draw_graph(G)
            p_len = len(nx.shortest_path(G, r, s))-1
            path_lengths[i].append(p_len)
            pass
    l_total = np.prod([sum([p_len for p_len in path_lengths[i]]) for i in range(len(path_lengths))])
    return l_total

def create_grid_graph(field):
    tmp_field = field.copy()
    robot = np.argwhere(tmp_field == '@')[0]
    goal = np.argwhere(tmp_field == 'S')[0]
    robot_node = f"{robot[0]},{robot[1]}"
    goal_node = f"{goal[0]},{goal[1]}"
    tmp_field[tmp_field == '@'] = '.'
    tmp_field[tmp_field == 'S'] = '.'
    edges = set()
    for i in range(len(tmp_field)-1):
        for j in range(len(tmp_field[i])-1):
            if tmp_field[i][j] == '.' and tmp_field[i+1][j] == '.':
                edges.add((f"{i},{j}", f"{i+1},{j}"))
            if tmp_field[i][j] == '.' and tmp_field[i][j+1] == '.':
                edges.add((f"{i},{j}", f"{i},{j+1}"))
    G = nx.Graph()
    G.add_edges_from(edges)
    return G, robot_node, goal_node

def draw_graph(G):
    import matplotlib.pyplot as plt
    nx.draw(G)
    plt.show()

def convert_to_image(fields1, r_pos):
    translater = {'#': 0, '@': 1, 'S': 2, '.': 3}
    h, w = fields1[0].shape
    np_field = np.zeros(shape=(len(fields1), h, w))
    for i in range(len(fields1)):
        for j in range(len(fields1[i])):
            for k in range(len(fields1[i][j])):
                if r_pos[i][0] == j and r_pos[i][1] == k:
                    np_field[i, j, k] = 1
                else:
                    np_field[i, j, k] = translater[fields1[i][j][k]]
    fig, axs = plt.subplots(nrows=1, ncols=len(fields1))
    for i in range(len(fields1)):
        axs[i].imshow(np_field[i], cmap='gray')
    plt.show(block=True)
    pass
sw = [1000, 1000]
res_sw = [1]

def rec_walk(fields, r_pos, configs, l):
    #convert_to_image([f for f in fields.copy()], r_pos)
    # execute movement
    if l > sw[0] or l > 28:
        # print(sw[0], 'break')
        return None
    if all([fields[i][r_pos[i][0], r_pos[i][1]] == 'S' for i in range(len(fields))]):
        # path found
        if l < sw[0]:
            sw[0] = l
            print(sw[0], 'better')
        print(sw[0], 'found')
        return None
    # select new direction
    tmp_rpos = copy.deepcopy(r_pos)
    if any([fields[i][r_pos[i][0], r_pos[i][1] + 1] != '#' for i in range(len(fields))]):
        for i in range(len(fields)):
            if fields[i][r_pos[i][0], r_pos[i][1] + 1] != '#':
                tmp_rpos[i][1] = r_pos[i][1] + 1
        string_pos = ','.join([str(tmp_rpos[i]) for i in range(len(fields))])
        if string_pos not in configs:
            # don't explore this branch further, already explored
            rconfigs = configs.copy()
            rconfigs.append(string_pos)
            res = rec_walk(fields, tmp_rpos, rconfigs, l + 1)
    tmp_rpos = copy.deepcopy(r_pos)
    if any([fields[i][r_pos[i][0] + 1, r_pos[i][1]] != '#' for i in range(len(fields))]):
        for i in range(len(fields)):
            if fields[i][r_pos[i][0] + 1, r_pos[i][1]] != '#':
                tmp_rpos[i][0] = r_pos[i][0] + 1
        string_pos = ','.join([str(tmp_rpos[i]) for i in range(len(fields))])
        if string_pos not in configs:
            # don't explore this branch further, already explored
            rconfigs = configs.copy()
            rconfigs.append(string_pos)
            res = rec_walk(fields, tmp_rpos, rconfigs, l + 1)
    tmp_rpos = copy.deepcopy(r_pos)
    if any([fields[i][r_pos[i][0], r_pos[i][1] - 1] != '#' for i in range(len(fields))]):
        for i in range(len(fields)):
            if fields[i][r_pos[i][0], r_pos[i][1] - 1] != '#':
                tmp_rpos[i][1] = r_pos[i][1] - 1
        string_pos = ','.join([str(tmp_rpos[i]) for i in range(len(fields))])
        if string_pos not in configs:
            # don't explore this branch further, already explored
            rconfigs = configs.copy()
            rconfigs.append(string_pos)
            res = rec_walk(fields, tmp_rpos, rconfigs, l + 1)
    tmp_rpos = copy.deepcopy(r_pos)
    if any([fields[i][r_pos[i][0] - 1, r_pos[i][1]] != '#' for i in range(len(fields))]):
        for i in range(len(fields)):
            if fields[i][r_pos[i][0] - 1, r_pos[i][1]] != '#':
                tmp_rpos[i][0] = r_pos[i][0] - 1
        string_pos = ','.join([str(tmp_rpos[i]) for i in range(len(fields))])
        if string_pos not in configs:
            # don't explore this branch further, already explored
            rconfigs = configs.copy()
            rconfigs.append(string_pos)
            res = rec_walk(fields, tmp_rpos, rconfigs, l + 1)
    #convert_to_image([f for f in fields.copy()], r_pos)
    # explore next direction
    return None

def run_part2(input_file: str):
    data = input_reader(input_file)
    # plit into field matrices
    fields = []
    start = 0
    for i in range(len(data)):
        if data[i] == '' or i == len(data) - 1:
            fields.append(np.asarray([[c for c in r] for r in data[start:i+1] if r != '']))
            start = i
    # split fields further on robot level
    r_fields = []
    for i, field in enumerate(fields):
        r_fields.append([])
        start = 0
        for j in range(field.shape[1]):
            if len(np.unique(field[:, j])) == 1 and j != 0:
                r_fields[i].append(np.asarray([[c for c in r] for r in field[:, start:j+1]]))
                start = j
    path_lengths = []
    for j in range(len(r_fields)):
        # first split
        string_pos = ','.join([str([[1, 1] for _ in range(len(fields))][i]) for i in range(len(fields))])
        con = [string_pos]
        p = rec_walk(r_fields[j].copy(), [[1, 1] for _ in range(len(fields))], con.copy(), 0)
        pass
        print(sw)
        res_sw[0] = res_sw[0] * sw[0]
    return res_sw[0]

if __name__ == '__main__':
    print(f'Solution to task 10.1 is {run_part1(input_file="aoc_10_input.txt")}')
    print(f'Solution to task 10.2 is {run_part2(input_file="aoc_10_input.txt")}')