"""Shortest synchronized instruction sequence for split labyrinths.

Every instruction (right/down/left/up) is applied to every robot at once.
A robot moves one cell if the destination is open; otherwise it stays put.

The solver uses Numba-compiled A* with:
  * mixed-radix encoding for a complete joint state,
  * an admissible heuristic: max individual maze distance to the goal,
  * a sparse open-addressed hash table (no dense product-state allocation),
  * a dynamically growing binary heap.

The amount of memory therefore depends on the number of states actually
visited by A*, not on the theoretical Cartesian-product size.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np

try:
    from numba import njit
    NUMBA_AVAILABLE = True
except ImportError:  # pragma: no cover
    NUMBA_AVAILABLE = False

    def njit(*args, **kwargs):
        def decorate(func):
            return func
        return decorate


# Direction indices: right, down, left, up.
DIRECTIONS: Tuple[Tuple[int, int], ...] = (
    (0, 1),
    (1, 0),
    (0, -1),
    (-1, 0),
)


@njit(cache=True)
def _find_slot(keys: np.ndarray, values: np.ndarray, key: np.uint64) -> Tuple[int, bool]:
    """Find key or its first empty slot in a power-of-two hash table."""
    mask = np.uint64(keys.shape[0] - 1)
    # Multiplicative hashing. uint64 overflow is intentional.
    index = np.int64((key * np.uint64(11400714819323198485)) & mask)
    while values[index] != 0:
        if keys[index] == key:
            return index, True
        index = (index + 1) & np.int64(keys.shape[0] - 1)
    return index, False


@njit(cache=True)
def _heuristic(
    state: np.uint64,
    radices: np.ndarray,
    multipliers: np.ndarray,
    distances: np.ndarray,
    pairs: np.ndarray,
    pair_distances: np.ndarray,
) -> int:
    """Admissible pattern-database bound from exact two-robot distances."""
    h = 0
    if pairs.shape[0] > 0:
        for pair_index in range(pairs.shape[0]):
            first = int(pairs[pair_index, 0])
            second = int(pairs[pair_index, 1])
            pos_first = int(
                (state // np.uint64(multipliers[first])) % np.uint64(radices[first])
            )
            pos_second = int(
                (state // np.uint64(multipliers[second])) % np.uint64(radices[second])
            )
            distance = int(pair_distances[pair_index, pos_first, pos_second])
            if distance < 0:
                return 2147483647
            if distance > h:
                h = distance
    else:
        for robot in range(radices.shape[0]):
            position = int(
                (state // np.uint64(multipliers[robot])) % np.uint64(radices[robot])
            )
            distance = int(distances[robot, position])
            if distance < 0:
                return 2147483647
            if distance > h:
                h = distance
    return h


@njit(cache=True)
def _heap_push(
    heap_keys: np.ndarray,
    heap_g: np.ndarray,
    heap_f: np.ndarray,
    size: int,
    key: np.uint64,
    g: int,
    f: int,
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, int]:
    """Push into a min-heap; ties prefer larger g (deeper A* nodes)."""
    if size == heap_keys.shape[0]:
        new_capacity = heap_keys.shape[0] * 2
        new_keys = np.empty(new_capacity, dtype=np.uint64)
        new_g = np.empty(new_capacity, dtype=np.int32)
        new_f = np.empty(new_capacity, dtype=np.int32)
        new_keys[:size] = heap_keys
        new_g[:size] = heap_g
        new_f[:size] = heap_f
        heap_keys = new_keys
        heap_g = new_g
        heap_f = new_f

    index = size
    while index > 0:
        parent = (index - 1) // 2
        parent_f = int(heap_f[parent])
        parent_g = int(heap_g[parent])
        # Existing parent has higher priority if it has lower f, or equal f
        # and greater/equal g. Otherwise move it down.
        if parent_f < f or (parent_f == f and parent_g >= g):
            break
        heap_keys[index] = heap_keys[parent]
        heap_g[index] = heap_g[parent]
        heap_f[index] = heap_f[parent]
        index = parent

    heap_keys[index] = key
    heap_g[index] = g
    heap_f[index] = f
    return heap_keys, heap_g, heap_f, size + 1


@njit(cache=True)
def _heap_pop(
    heap_keys: np.ndarray,
    heap_g: np.ndarray,
    heap_f: np.ndarray,
    size: int,
) -> Tuple[np.uint64, int, np.ndarray, np.ndarray, np.ndarray, int]:
    """Pop the minimum-priority element from the heap."""
    result_key = heap_keys[0]
    result_g = int(heap_g[0])
    size -= 1

    if size > 0:
        last_key = heap_keys[size]
        last_g = int(heap_g[size])
        last_f = int(heap_f[size])
        index = 0

        while True:
            left = 2 * index + 1
            if left >= size:
                break
            right = left + 1
            child = left
            if right < size:
                left_f = int(heap_f[left])
                right_f = int(heap_f[right])
                left_g = int(heap_g[left])
                right_g = int(heap_g[right])
                if right_f < left_f or (right_f == left_f and right_g > left_g):
                    child = right

            child_f = int(heap_f[child])
            child_g = int(heap_g[child])
            # The last element belongs here if it has higher/equal priority.
            if last_f < child_f or (last_f == child_f and last_g >= child_g):
                break

            heap_keys[index] = heap_keys[child]
            heap_g[index] = heap_g[child]
            heap_f[index] = heap_f[child]
            index = child

        heap_keys[index] = last_key
        heap_g[index] = last_g
        heap_f[index] = last_f

    return result_key, result_g, heap_keys, heap_g, heap_f, size


@njit(cache=True)
def _astar_min_steps(
    next_position: np.ndarray,
    radices: np.ndarray,
    start_positions: np.ndarray,
    goal_positions: np.ndarray,
    multipliers: np.ndarray,
    distances: np.ndarray,
    pairs: np.ndarray,
    pair_distances: np.ndarray,
    max_visited_states: int,
) -> Tuple[int, int]:
    """Sparse A*. Return (minimum steps, number of discovered joint states).

    max_visited_states <= 0 means unlimited. The hash table stores best g+1;
    zero marks an unused slot, allowing joint state zero to be represented.
    """
    robot_count = radices.shape[0]
    start_state = np.uint64(0)
    goal_state = np.uint64(0)
    for robot in range(robot_count):
        start_state += np.uint64(start_positions[robot]) * np.uint64(multipliers[robot])
        goal_state += np.uint64(goal_positions[robot]) * np.uint64(multipliers[robot])

    if start_state == goal_state:
        return 0, 1

    # Sparse state -> best path length. Capacity is independent of the full
    # Cartesian product and grows only as A* discovers new states.
    table_keys = np.zeros(2048, dtype=np.uint64)
    table_values = np.zeros(2048, dtype=np.int32)  # stored g + 1
    table_size = 0

    start_h = _heuristic(start_state, radices, multipliers, distances, pairs, pair_distances)
    if start_h == 2147483647:
        return -1, 0

    heap_keys = np.empty(1024, dtype=np.uint64)
    heap_g = np.empty(1024, dtype=np.int32)
    heap_f = np.empty(1024, dtype=np.int32)
    heap_size = 0

    slot, _ = _find_slot(table_keys, table_values, start_state)
    table_keys[slot] = start_state
    table_values[slot] = 1
    table_size = 1
    heap_keys, heap_g, heap_f, heap_size = _heap_push(
        heap_keys, heap_g, heap_f, heap_size, start_state, 0, start_h
    )

    positions = np.empty(robot_count, dtype=np.int32)

    while heap_size > 0:
        state, current_g, heap_keys, heap_g, heap_f, heap_size = _heap_pop(
            heap_keys, heap_g, heap_f, heap_size
        )

        slot, found = _find_slot(table_keys, table_values, state)
        if not found or int(table_values[slot]) != current_g + 1:
            continue  # stale heap entry after a better route was found

        if state == goal_state:
            return current_g, table_size

        for robot in range(robot_count):
            positions[robot] = int(
                (state // np.uint64(multipliers[robot])) % np.uint64(radices[robot])
            )

        next_g = current_g + 1
        for direction in range(4):
            next_state = np.uint64(0)
            for robot in range(robot_count):
                new_position = next_position[robot, positions[robot], direction]
                next_state += np.uint64(new_position) * np.uint64(multipliers[robot])

            if next_state == state:
                continue

            slot, found = _find_slot(table_keys, table_values, next_state)
            if found and int(table_values[slot]) <= next_g:
                continue

            h = _heuristic(next_state, radices, multipliers, distances, pairs, pair_distances)
            if h == 2147483647:
                continue

            if not found:
                # Keep the open-addressed table below 70% load.
                if (table_size + 1) * 10 >= table_keys.shape[0] * 7:
                    old_capacity = table_keys.shape[0]
                    new_capacity = old_capacity * 2
                    new_keys = np.zeros(new_capacity, dtype=np.uint64)
                    new_values = np.zeros(new_capacity, dtype=np.int32)
                    for old_index in range(old_capacity):
                        if table_values[old_index] != 0:
                            old_key = table_keys[old_index]
                            new_slot, _ = _find_slot(new_keys, new_values, old_key)
                            new_keys[new_slot] = old_key
                            new_values[new_slot] = table_values[old_index]
                    table_keys = new_keys
                    table_values = new_values
                    slot, found = _find_slot(table_keys, table_values, next_state)

                table_size += 1

            table_keys[slot] = next_state
            table_values[slot] = next_g + 1

            if max_visited_states > 0 and table_size > max_visited_states:
                return -2, table_size

            heap_keys, heap_g, heap_f, heap_size = _heap_push(
                heap_keys, heap_g, heap_f, heap_size,
                next_state, next_g, next_g + h,
            )

    return -1, table_size


def read_mazes(file_name: str | Path) -> List[np.ndarray]:
    """Read blank-line-separated rectangular mazes."""
    mazes: List[np.ndarray] = []
    rows: List[str] = []

    with open(file_name, "r", encoding="utf-8") as handle:
        for raw_line in handle:
            line = raw_line.rstrip("\r\n")
            if line == "":
                if rows:
                    width = len(rows[0])
                    if any(len(row) != width for row in rows):
                        raise ValueError("Maze rows must all have the same width")
                    mazes.append(np.asarray([list(row) for row in rows], dtype="U1"))
                    rows = []
            else:
                rows.append(line)

    if rows:
        width = len(rows[0])
        if any(len(row) != width for row in rows):
            raise ValueError("Maze rows must all have the same width")
        mazes.append(np.asarray([list(row) for row in rows], dtype="U1"))

    return mazes


def split_robot_fields(maze: np.ndarray) -> List[np.ndarray]:
    """Split at uniform columns, retaining the shared separator column."""
    _, width = maze.shape
    separators = [
        col for col in range(1, width)
        if np.all(maze[:, col] == maze[0, col])
    ]
    if not separators or separators[-1] != width - 1:
        separators.append(width - 1)

    blocks: List[np.ndarray] = []
    left = 0
    for right in separators:
        block = maze[:, left:right + 1]
        if block.size:
            blocks.append(block)
        left = right

    return blocks if blocks else [maze]


def _deduplicate_identical_blocks(blocks: Sequence[np.ndarray]) -> List[np.ndarray]:
    """Collapse exact duplicate robot mazes; their positions always coincide."""
    unique: List[np.ndarray] = []
    seen = set()
    for block in blocks:
        key = (block.shape, block.tobytes())
        if key not in seen:
            seen.add(key)
            unique.append(block)
    return unique


def _build_transition_table(
    blocks: Sequence[np.ndarray],
) -> Tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """Build compact move tables and mixed-radix state encoding."""
    robot_count = len(blocks)
    open_cells: List[List[Tuple[int, int]]] = []
    cell_to_id: List[np.ndarray] = []
    starts = np.empty(robot_count, dtype=np.int32)
    goals = np.empty(robot_count, dtype=np.int32)

    for robot, block in enumerate(blocks):
        traversable = block != "#"
        coordinates = [tuple(map(int, rc)) for rc in np.argwhere(traversable)]
        if not coordinates:
            raise ValueError(f"Block {robot} has no traversable cells")

        lookup = np.full(block.shape, -1, dtype=np.int32)
        for position_id, (row, col) in enumerate(coordinates):
            lookup[row, col] = position_id

        start_locations = np.argwhere(block == "@")
        goal_locations = np.argwhere(block == "S")
        if len(start_locations) != 1:
            raise ValueError(
                f"Block {robot} must contain exactly one '@'; found {len(start_locations)}"
            )
        if len(goal_locations) != 1:
            raise ValueError(
                f"Block {robot} must contain exactly one 'S'; found {len(goal_locations)}"
            )

        starts[robot] = lookup[tuple(start_locations[0])]
        goals[robot] = lookup[tuple(goal_locations[0])]
        open_cells.append(coordinates)
        cell_to_id.append(lookup)

    radices = np.asarray([len(cells) for cells in open_cells], dtype=np.int64)
    total_states = 1
    for radix in radices:
        total_states *= int(radix)
        if total_states > np.iinfo(np.int64).max:
            raise OverflowError(
                "The theoretical joint state count exceeds 64-bit state encoding."
            )

    multipliers = np.ones(robot_count, dtype=np.int64)
    for robot in range(1, robot_count):
        multipliers[robot] = multipliers[robot - 1] * radices[robot - 1]

    max_open_cells = int(radices.max())
    next_position = np.zeros((robot_count, max_open_cells, 4), dtype=np.int32)

    for robot, (block, coordinates, lookup) in enumerate(
        zip(blocks, open_cells, cell_to_id)
    ):
        height, width = block.shape
        for position_id, (row, col) in enumerate(coordinates):
            for direction, (dr, dc) in enumerate(DIRECTIONS):
                new_row = row + dr
                new_col = col + dc
                if (
                    0 <= new_row < height
                    and 0 <= new_col < width
                    and block[new_row, new_col] != "#"
                ):
                    next_position[robot, position_id, direction] = lookup[new_row, new_col]
                else:
                    next_position[robot, position_id, direction] = position_id

    return next_position, radices, starts, goals, multipliers


def _individual_distances(
    next_position: np.ndarray,
    radices: np.ndarray,
    goals: np.ndarray,
) -> np.ndarray:
    """BFS distances from every open cell to its robot's goal."""
    robot_count = len(radices)
    distances = np.full(
        (robot_count, int(radices.max())), -1, dtype=np.int32
    )

    for robot in range(robot_count):
        count = int(radices[robot])
        queue = np.empty(count, dtype=np.int32)
        goal = int(goals[robot])
        distances[robot, goal] = 0
        head = 0
        tail = 1
        queue[0] = goal

        while head < tail:
            position = int(queue[head])
            head += 1
            next_distance = distances[robot, position] + 1
            for direction in range(4):
                neighbor = int(next_position[robot, position, direction])
                if neighbor != position and distances[robot, neighbor] < 0:
                    distances[robot, neighbor] = next_distance
                    queue[tail] = neighbor
                    tail += 1

    return distances


def _build_pair_pattern_database(
    next_position: np.ndarray,
    radices: np.ndarray,
    goals: np.ndarray,
    max_entries: int = 20_000_000,
) -> Tuple[np.ndarray, np.ndarray]:
    """Precompute exact synchronized distances for every robot pair.

    For a pair of robots, the abstract state is (position_a, position_b), and
    the same four global instructions are applied to both. Its exact distance
    to the pair of goals is a lower bound for the full multi-robot problem.
    Reverse BFS computes all pair distances efficiently. If the database
    would exceed max_entries int32 values, this strengthening is skipped.
    """
    robot_count = len(radices)
    max_cells = int(radices.max())
    pair_count = robot_count * (robot_count - 1) // 2
    if pair_count == 0 or pair_count * max_cells * max_cells > max_entries:
        return np.empty((0, 2), dtype=np.int32), np.empty(
            (0, max_cells, max_cells), dtype=np.int32
        )

    # For each robot, cell and direction, list all one-step predecessors.
    # Under a fixed direction there are at most two: the adjacent cell that
    # moves into this cell, and this cell itself when that move is blocked.
    predecessors = np.full(
        (robot_count, max_cells, 4, 2), -1, dtype=np.int32
    )
    predecessor_count = np.zeros((robot_count, max_cells, 4), dtype=np.int8)
    for robot in range(robot_count):
        for source in range(int(radices[robot])):
            for direction in range(4):
                destination = int(next_position[robot, source, direction])
                count = int(predecessor_count[robot, destination, direction])
                if count >= 2:
                    raise RuntimeError("Unexpected predecessor count above two")
                predecessors[robot, destination, direction, count] = source
                predecessor_count[robot, destination, direction] = count + 1

    pairs_list = []
    for first in range(robot_count):
        for second in range(first + 1, robot_count):
            pairs_list.append((first, second))
    pairs = np.asarray(pairs_list, dtype=np.int32)
    pair_distances = np.full(
        (pair_count, max_cells, max_cells), -1, dtype=np.int32
    )

    for pair_index, (first, second) in enumerate(pairs_list):
        n_first = int(radices[first])
        n_second = int(radices[second])
        queue = np.empty(n_first * n_second, dtype=np.int32)
        goal_first = int(goals[first])
        goal_second = int(goals[second])
        pair_distances[pair_index, goal_first, goal_second] = 0
        head = 0
        tail = 1
        queue[0] = goal_first * n_second + goal_second

        while head < tail:
            encoded = int(queue[head])
            head += 1
            pos_first = encoded // n_second
            pos_second = encoded % n_second
            next_distance = int(
                pair_distances[pair_index, pos_first, pos_second]
            ) + 1

            for direction in range(4):
                count_first = int(
                    predecessor_count[first, pos_first, direction]
                )
                count_second = int(
                    predecessor_count[second, pos_second, direction]
                )
                for a in range(count_first):
                    prev_first = int(
                        predecessors[first, pos_first, direction, a]
                    )
                    for b in range(count_second):
                        prev_second = int(
                            predecessors[second, pos_second, direction, b]
                        )
                        if pair_distances[
                            pair_index, prev_first, prev_second
                        ] < 0:
                            pair_distances[
                                pair_index, prev_first, prev_second
                            ] = next_distance
                            queue[tail] = prev_first * n_second + prev_second
                            tail += 1

    return pairs, pair_distances


def minimum_synchronized_steps(
    blocks: Sequence[np.ndarray],
    max_visited_states: int = 0,
    return_stats: bool = False,
):
    """Return the minimum shared instructions for all blocks.

    max_visited_states=0 means no explicit search cap. If a positive cap is
    reached, MemoryError is raised with the actual number of visited states.
    Exact duplicate blocks are collapsed automatically.
    """
    if not blocks:
        raise ValueError("At least one robot block is required")

    blocks = _deduplicate_identical_blocks(blocks)
    next_position, radices, starts, goals, multipliers = _build_transition_table(blocks)
    distances = _individual_distances(next_position, radices, goals)
    pairs, pair_distances = _build_pair_pattern_database(
        next_position, radices, goals
    )

    result, visited = _astar_min_steps(
        next_position,
        radices,
        starts,
        goals,
        multipliers,
        distances,
        pairs,
        pair_distances,
        int(max_visited_states),
    )

    if result == -2:
        raise MemoryError(
            f"A* reached the configured limit of {visited:,} visited joint states. "
            "Increase --max-visited, or leave it at 0 to disable the explicit cap. "
            "A* memory still grows with the number of states actually discovered."
        )

    if return_stats:
        return int(result), int(visited), int(np.prod(radices, dtype=object))
    return int(result)


def solve_file(
    file_name: str | Path,
    max_visited_states: int = 0,
) -> List[int]:
    """Solve all blank-line-separated mazes in the input file."""
    answers: List[int] = []
    for maze_index, maze in enumerate(read_mazes(file_name), start=1):
        blocks = split_robot_fields(maze)
        raw_robot_count = len(blocks)
        result, visited, theoretical = minimum_synchronized_steps(
            blocks,
            max_visited_states=max_visited_states,
            return_stats=True,
        )
        answers.append(result)
        reduced_count = len(_deduplicate_identical_blocks(blocks))
        result_text = str(result) if result >= 0 else "no solution"
        print(
            f"Maze {maze_index}: {raw_robot_count} blocks "
            f"({reduced_count} unique), {result_text} steps; "
            f"visited {visited:,} states (theoretical product: {theoretical:,})"
        )
    return answers


def main() -> None:
    print(f"Numba: {'enabled' if NUMBA_AVAILABLE else 'not installed (Python fallback)'}")
    a = solve_file("aoc_10_input.txt", 1000000)
    print(np.prod(a))


if __name__ == "__main__":
    main()
