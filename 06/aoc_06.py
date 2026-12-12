""" AOC 2026 day 6 """
import numpy as np
import networkx as nx

def input_reader(file_name: str):
    with open(file_name, 'r', encoding='utf-8') as f:
        return [l.replace('\n', '') for l in f.readlines()]

def run_part1(input_file: str):
    data = input_reader(input_file)
    connection_list = [[int(row.split('-')[0]), [int(i) for i in row.split('-')[1].split(',')]]  for row in data]
    """NOTES:
    - Assumption: no holes in the grid-graph
    - corners: nodes of rank 2
    - edges: nodes of rank 3
    - inner: nodes of rank 4
    - center node: highest distance to the 4 corners
    - convert the grid-graph into a 2D-matrix (translation node_id->grid_position)
    - in the 2D-matrix: center_pos = (w//2, h//2) -> translate grid_position->node_id
    """
    # convert into two value sets (ordered, highest value first -> avoids duplications in set)
    con = set()
    for c1, cl in connection_list:
        for c2 in cl:
            if c1 > c2:
                con.add((c1, c2))
            elif c1 < c2:
                con.add((c2, c1))
    G = nx.Graph(list(con))
    return list(nx.center(G))[0]


def run_part2(input_file: str):
    data = input_reader(input_file)
    connection_list = [[int(row.split('-')[0]), [int(i) for i in row.split('-')[1].split(',')]] for row in data]
    """NOTES:
    - Assumption: no holes in the grid-graph
    - corners: nodes of rank 2
    - edges: nodes of rank 3
    - inner: nodes of rank 4
    - center node: highest distance to the 4 corners
    - convert the grid-graph into a 2D-matrix (translation node_id->grid_position)
    - in the 2D-matrix: center_pos = (w//2, h//2) -> translate grid_position->node_id
    """
    # convert into two value sets (ordered, highest value first -> avoids duplications in set)
    con = set()
    for c1, cl in connection_list:
        for c2 in cl:
            if c1 > c2:
                con.add((c1, c2))
            elif c1 < c2:
                con.add((c2, c1))
    # G = nx.Graph(list(con))
    nodes, ranks = np.unique_counts(np.asarray(list(con)))
    corners = set(nodes[ranks==2])
    edges = set(nodes[ranks==3])
    inner = set(nodes[ranks==4])
    # build grid
    grid_size = int(np.sqrt(len(nodes)))
    grid = np.zeros(shape=(grid_size, grid_size), dtype=int)
    # first row
    con_left = con.copy()
    for row in range(grid_size):
        for col in range(grid_size):
            if col == 0 and row == 0:
                # define a first element
                cs = list(corners)[0]
                grid[row, col] = cs
                corners.remove(cs)
            elif col == 0 and 0 < row < grid_size - 1:
                # left edge
                for e in edges:
                    if e > grid[row-1, col]:
                        if (e, grid[row-1, col]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row-1, col]))
                            edges.remove(e)
                            break
                    elif e < grid[row-1, col]:
                        if (grid[row-1, col], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row-1, col], e))
                            edges.remove(e)
                            break
            elif col == 0 and row == grid_size-1:
                # lower left corner
                for e in corners:
                    if e > grid[row-1, col]:
                        if (e, grid[row-1, col]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row-1, col]))
                            corners.remove(e)
                            break
                    elif e < grid[row-1, col]:
                        if (grid[row-1, col], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row-1, col], e))
                            corners.remove(e)
                            break
            elif 0 < col < grid_size-1  and row == 0:
                # upper edge
                for e in edges:
                    if e > grid[row, col-1]:
                        if (e, grid[row, col-1]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row, col-1]))
                            edges.remove(e)
                            break
                    elif e < grid[row, col-1]:
                        if (grid[row, col-1], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row, col-1], e))
                            edges.remove(e)
                            break
            elif col == grid_size-1 and row == 0:
                # upper right corner
                for e in corners:
                    if e > grid[row, col-1]:
                        if (e, grid[row, col-1]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row, col-1]))
                            corners.remove(e)
                            break
                    elif e < grid[row, col-1]:
                        if (grid[row, col-1], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row, col-1], e))
                            corners.remove(e)
                            break
            elif col == grid_size-1 and 0 < row < grid_size - 1:
                # right edge
                for e in edges:
                    if e > grid[row-1, col]:
                        if (e, grid[row-1, col]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row-1, col]))
                            edges.remove(e)
                            break
                    elif e < grid[row-1, col]:
                        if (grid[row-1, col], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row-1, col], e))
                            edges.remove(e)
                            break
            elif col == grid_size-1 and row == grid_size-1:
                # lower right corner
                for e in corners:
                    if e > grid[row, col-1]:
                        if (e, grid[row, col-1]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row, col-1]))
                            if e > grid[row-1, col]:
                                con_left.remove((e, grid[row-1, col]))
                            else:
                                con_left.remove((grid[row - 1, col], e))
                            corners.remove(e)
                            break
                    elif e < grid[row, col-1]:
                        if (grid[row, col-1], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row, col-1], e))
                            if e > grid[row-1, col]:
                                con_left.remove((e, grid[row-1, col]))
                            else:
                                con_left.remove((grid[row - 1, col], e))
                            corners.remove(e)
                            break
            elif 0 < col < grid_size-1  and row == grid_size-1:
                # lower edge
                for e in edges:
                    if e > grid[row, col-1]:
                        if (e, grid[row, col-1]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row, col-1]))
                            edges.remove(e)
                            break
                    elif e < grid[row, col-1]:
                        if (grid[row, col-1], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row, col-1], e))
                            edges.remove(e)
                            break
            elif 0 < col < grid_size-1 and 0 < row < grid_size-1:
                # inner nodes
                # special: two connections
                for e in inner:
                    if e > grid[row, col-1] and e > grid[row-1, col]:
                        if (e, grid[row, col-1]) in con_left and (e, grid[row-1, col]) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row, col-1]))
                            con_left.remove((e, grid[row-1, col]))
                            inner.remove(e)
                            break
                    elif e < grid[row, col-1] and e < grid[row-1, col]:
                        if (grid[row, col-1], e) in con_left and (grid[row-1, col], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row, col-1], e))
                            con_left.remove((grid[row-1, col], e))
                            inner.remove(e)
                            break
                    elif e < grid[row, col-1] and e > grid[row-1, col]:
                        if (grid[row, col-1], e) in con_left and (e, grid[row-1, col]) in con_left:
                            grid[row, col] = e
                            con_left.remove((grid[row, col-1], e))
                            con_left.remove((e, grid[row-1, col]))
                            inner.remove(e)
                            break
                    elif e > grid[row, col-1] and e < grid[row-1, col]:
                        if (e, grid[row, col-1]) in con_left and (grid[row-1, col], e) in con_left:
                            grid[row, col] = e
                            con_left.remove((e, grid[row, col-1]))
                            con_left.remove((grid[row-1, col], e))
                            inner.remove(e)
                            break
    # rotate (np.rot90), transpose grid.T, ... until the elements are at the desired positions
    fixed_positions = {1: (47, 30),
                       2: (29, 59),
                       3: (56, 35)}
    # example
    # fixed_positions = {1: (11, 20),
    #                    2: (10, 22),
    #                    3: (12, 20)}
    p1, p2, p3 = [fixed_positions[k] for k in fixed_positions.keys()]
    for i in range(4):
        # T
        new_grid = grid.T
        nx1, ny1 = np.argwhere(new_grid==1)[0]
        nx2, ny2 = np.argwhere(new_grid==2)[0]
        nx3, ny3 = np.argwhere(new_grid == 3)[0]
        if nx1 - nx2 == p1[0] - p2[0] and nx2 - nx3 == p2[0] - p3[0] and nx3 - nx1 == p3[0] - p1[0] and ny1 - ny2 == p1[1] - p2[1] and ny2 - ny3 == p2[1] - p3[1] and ny3 - ny1 == p3[1] - p1[1]:
            # correct orientation found
            x_diff = p1[0] - nx1
            y_diff = p1[1] - ny1
            break
        # rot*i
        new_grid = np.rot90(grid, k=i)
        nx1, ny1 = np.argwhere(new_grid==1)[0]
        nx2, ny2 = np.argwhere(new_grid==2)[0]
        nx3, ny3 = np.argwhere(new_grid == 3)[0]
        if nx1 - nx2 == p1[0] - p2[0] and nx2 - nx3 == p2[0] - p3[0] and nx3 - nx1 == p3[0] - p1[0] and ny1 - ny2 == p1[1] - p2[1] and ny2 - ny3 == p2[1] - p3[1] and ny3 - ny1 == p3[1] - p1[1]:
            # correct orientation found
            x_diff = p1[0] - nx1
            y_diff = p1[1] - ny1
            break
        # rot*i, T
        new_grid = np.rot90(grid, k=i).T
        nx1, ny1 = np.argwhere(new_grid==1)[0]
        nx2, ny2 = np.argwhere(new_grid==2)[0]
        nx3, ny3 = np.argwhere(new_grid == 3)[0]
        if nx1 - nx2 == p1[0] - p2[0] and nx2 - nx3 == p2[0] - p3[0] and nx3 - nx1 == p3[0] - p1[0] and ny1 - ny2 == p1[1] - p2[1] and ny2 - ny3 == p2[1] - p3[1] and ny3 - ny1 == p3[1] - p1[1]:
            # correct orientation found
            x_diff = p1[0] - nx1
            y_diff = p1[1] - ny1
            break
    out_posx, out_posy = np.argwhere(new_grid==2026)[0]
    out_posx += x_diff
    out_posy += y_diff
    return str(f"{out_posx},{out_posy}")

if __name__ == '__main__':
    # print(f'Solution to task 6.1 is {run_part1(input_file="aoc_06_input.txt")}')
    print(f'Solution to task 6.2 is {run_part2(input_file="aoc_06_input.txt")}')