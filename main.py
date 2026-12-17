"""Fastest maze shortest-path solver (pure Python 3.13 standard library).

For every maze in the input file, write the number of moves in a shortest
path from S to E, or -1 when E cannot be reached. Mazes are separated by
one empty line; one answer line is written per maze, in order.

Method: bidirectional breadth-first search over a flat grid.

The grid needs no bounds checks. A maze block's own newlines become a wall
column at the end of every row (stride = width + 1), and a wall row is
padded above and below, so stepping left from column 0 lands on the
previous row's newline-wall, stepping right from the last column lands on
its own newline-wall, and stepping off the top or bottom row lands in the
padding. One bytes.translate turns the whole block into 0 (open) / 1
(wall) in C, and list() of that gives fast integer cells.

Cells are marked 2 when reached from S and 3 when reached from E, with
their distance from that side in a parallel list. Each step expands the
smaller frontier by one whole level. The first time an expansion touches
a cell marked by the other side, the sum of the two distances is the
shortest path: before the expansion every S-E path was longer than
da + db (otherwise the searches would already have met), and the touching
cell gives a path of da + 1 + dist_other <= da + db + 1, so it is exact.
Expanding the smaller frontier also settles pocketed, unreachable targets
almost immediately, because the trapped side's frontier empties first.

Reads /input/<id>.in and writes /output/<id>.out. For local use:
python3 main.py <infile> <outfile>.
"""

import os
import sys

# '#' and '\n' become walls (1); '.', 'S' and 'E' become open cells (0).
_TABLE = bytes(1 if b in (35, 10) else 0 for b in range(256))


def solve(block):
    """Shortest S->E move count for one maze block, or -1."""
    nl = block.find(b"\n")
    width = (nl if nl >= 0 else len(block)) + 1  # stride incl. newline wall
    pad = b"\x01" * width
    grid = list(pad + block.translate(_TABLE) + pad)
    start = block.find(b"S") + width
    goal = block.find(b"E") + width
    dist = [0] * len(grid)
    grid[start] = 2
    grid[goal] = 3
    front_a = [start]  # frontier reached from S, all at distance da
    front_b = [goal]   # frontier reached from E, all at distance db
    da = 0
    db = 0
    while front_a and front_b:
        if len(front_a) <= len(front_b):
            da += 1
            nxt = []
            append = nxt.append
            for cell in front_a:
                nb = cell - width
                v = grid[nb]
                if v == 0:
                    grid[nb] = 2
                    dist[nb] = da
                    append(nb)
                elif v == 3:
                    return da + dist[nb]
                nb = cell - 1
                v = grid[nb]
                if v == 0:
                    grid[nb] = 2
                    dist[nb] = da
                    append(nb)
                elif v == 3:
                    return da + dist[nb]
                nb = cell + 1
                v = grid[nb]
                if v == 0:
                    grid[nb] = 2
                    dist[nb] = da
                    append(nb)
                elif v == 3:
                    return da + dist[nb]
                nb = cell + width
                v = grid[nb]
                if v == 0:
                    grid[nb] = 2
                    dist[nb] = da
                    append(nb)
                elif v == 3:
                    return da + dist[nb]
            front_a = nxt
        else:
            db += 1
            nxt = []
            append = nxt.append
            for cell in front_b:
                nb = cell - width
                v = grid[nb]
                if v == 0:
                    grid[nb] = 3
                    dist[nb] = db
                    append(nb)
                elif v == 2:
                    return db + dist[nb]
                nb = cell - 1
                v = grid[nb]
                if v == 0:
                    grid[nb] = 3
                    dist[nb] = db
                    append(nb)
                elif v == 2:
                    return db + dist[nb]
                nb = cell + 1
                v = grid[nb]
                if v == 0:
                    grid[nb] = 3
                    dist[nb] = db
                    append(nb)
                elif v == 2:
                    return db + dist[nb]
                nb = cell + width
                v = grid[nb]
                if v == 0:
                    grid[nb] = 3
                    dist[nb] = db
                    append(nb)
                elif v == 2:
                    return db + dist[nb]
            front_b = nxt
    return -1


def run(data):
    """Answer lines for a whole input file's bytes."""
    if b"\r" in data:  # spec is LF-only; tolerate CRLF anyway
        data = data.replace(b"\r\n", b"\n")
    return "\n".join(str(solve(block)) for block in data.strip().split(b"\n\n")) + "\n"


def main():
    if len(sys.argv) > 2:
        with open(sys.argv[1], "rb") as fh:
            data = fh.read()
        with open(sys.argv[2], "w") as fh:
            fh.write(run(data))
        return
    for name in os.listdir("/input"):
        if name.endswith(".in"):
            with open("/input/" + name, "rb") as fh:
                data = fh.read()
            with open("/output/" + name[:-3] + ".out", "w") as fh:
                fh.write(run(data))


if __name__ == "__main__":
    main()
