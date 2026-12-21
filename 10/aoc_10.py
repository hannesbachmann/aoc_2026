""" AOC 2026 day 10 """
import numpy as np
import networkx as nx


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
    sw = [1000, 1000]
    for j in range(len(r_fields)):
        # first split
        fields = r_fields[j]
        # ----------------------------------------------------------
        def rec_walk(r_pos, configs, l):
            # execute movement
            if all([fields[i][r_pos[i][0], r_pos[i][1]] == 'S' for i in range(len(fields))]):
                # path found
                if l < sw[0]:
                    sw[0] = l
                return None
            # select new direction
            if any([fields[i][r_pos[i][0], r_pos[i][1] + 1] != '#' for i in range(len(fields))]):
                for i in range(len(fields)):
                    if fields[i][r_pos[i][0], r_pos[i][1] + 1] != '#':
                        r_pos[i][1] += 1
                string_pos = ','.join([str(r_pos[i]) for i in range(len(fields))])+'R'
                if string_pos not in configs:
                    # don't explore this branch further, already explored
                    rconfigs = configs.copy()
                    rconfigs.append(string_pos)
                    res = rec_walk(r_pos, rconfigs, l+1)
            if any([fields[i][r_pos[i][0]+1, r_pos[i][1]] != '#' for i in range(len(fields))]):
                for i in range(len(fields)):
                    if fields[i][r_pos[i][0] + 1, r_pos[i][1]] != '#':
                        r_pos[i][0] += 1
                string_pos = ','.join([str(r_pos[i]) for i in range(len(fields))])+'D'
                if string_pos not in configs:
                    # don't explore this branch further, already explored
                    rconfigs = configs.copy()
                    rconfigs.append(string_pos)
                    res = rec_walk(r_pos, rconfigs, l + 1)
            if any([fields[i][r_pos[i][0], r_pos[i][1] - 1] != '#' for i in range(len(fields))]):
                for i in range(len(fields)):
                    if fields[i][r_pos[i][0], r_pos[i][1] - 1] != '#':
                        r_pos[i][1] -= 1
                string_pos = ','.join([str(r_pos[i]) for i in range(len(fields))])+'L'
                if string_pos not in configs:
                    # don't explore this branch further, already explored
                    rconfigs = configs.copy()
                    rconfigs.append(string_pos)
                    res = rec_walk(r_pos, rconfigs, l + 1)
            if any([fields[i][r_pos[i][0]-1, r_pos[i][1]] != '#' for i in range(len(fields))]):
                for i in range(len(fields)):
                    if fields[i][r_pos[i][0] - 1, r_pos[i][1]] != '#':
                        r_pos[i][0] -= 1
                string_pos = ','.join([str(r_pos[i]) for i in range(len(fields))])+'U'
                if string_pos not in configs:
                    # don't explore this branch further, already explored
                    rconfigs = configs.copy()
                    rconfigs.append(string_pos)
                    res = rec_walk(r_pos, rconfigs, l + 1)
            # explore next direction
            return None
        # ----------------------------------------------------------
        string_pos = ','.join([str([[1, 1] for _ in range(len(fields))][i]) for i in range(len(fields))])+'U'
        con = [string_pos]
        p = rec_walk([[1, 1] for _ in range(len(fields))], con.copy(), 0)
        pass
    return 0





if __name__ == '__main__':
    # print(f'Solution to task 10.1 is {run_part1(input_file="aoc_10_input.txt")}')
    print(f'Solution to task 10.2 is {run_part2(input_file="aoc_10_example.txt")}')