""" AOC 2026 day 1 """
import numpy as np
import networkx as nx
from collections import defaultdict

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
    #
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
    G = nx.Graph(list(con))
    return 0

if __name__ == '__main__':
    print(f'Solution to task 6.1 is {run_part1(input_file="aoc_06_input.txt")}')
    print(f'Solution to task 6.2 is {run_part2(input_file="aoc_06_input.txt")}')