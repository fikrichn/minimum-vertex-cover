import os
import sys

sys.setrecursionlimit(10000)


def max_clique(adj, verts, cand):
    """Size of a maximum clique inside the bitmask cand; adj[i] is a
    bitmask of i's neighbours (global vertex numbers). Bit-parallel
    branch and bound: greedy colouring of the candidate set gives the
    bound, vertices are tried from the highest colour down."""
    # Greedy clique for a starting lower bound.
    best = 0
    rest = cand
    while rest:
        v = max(verts, key=lambda i: (adj[i] & rest).bit_count() if rest >> i & 1 else -1)
        best += 1
        rest &= adj[v]

    def colour_sort(p):
        order = []
        colours = []
        colour = 0
        while p:
            colour += 1
            avail = p
            while avail:
                bit = avail & -avail
                order.append(bit.bit_length() - 1)
                colours.append(colour)
                p &= ~bit
                avail &= ~bit
                avail &= ~adj[order[-1]]
        return order, colours

    def expand(order, colours, depth):
        nonlocal best
        prefix = [0] * (len(order) + 1)
        for i, v in enumerate(order):
            prefix[i + 1] = prefix[i] | (1 << v)
        for i in range(len(order) - 1, -1, -1):
            if depth + colours[i] <= best:
                return
            nxt = prefix[i] & adj[order[i]]
            if nxt:
                ordered, cols = colour_sort(nxt)
                expand(ordered, cols, depth + 1)
            elif depth + 1 > best:
                best = depth + 1

    ordered, cols = colour_sort(cand)
    expand(ordered, cols, 0)
    return best


def min_cover(n, adj):
    """Minimum vertex cover size = sum over components of (size - max
    independent set), and a max independent set is a max clique of the
    complement graph."""
    remaining = 0
    for i in range(n):
        if adj[i]:
            remaining |= 1 << i
    total = 0
    while remaining:
        # extract one connected component
        seed = remaining & -remaining
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            f = frontier
            while f:
                bit = f & -f
                nxt |= adj[bit.bit_length() - 1]
                f ^= bit
            frontier = nxt & remaining & ~comp
            comp |= frontier
        remaining &= ~comp
        verts = [i for i in range(n) if comp >> i & 1]
        k = len(verts)
        if k == 2:
            total += 1
            continue
        # complement adjacency, still in global vertex numbers
        comp_adj = [0] * n
        for v in verts:
            comp_adj[v] = comp & ~adj[v] & ~(1 << v)
        total += k - max_clique(comp_adj, verts, comp)
    return total


def main():
    name = os.listdir('/input')[0]
    numbers = iter(map(int, open('/input/' + name, 'rb').read().split()))
    answers = []
    for _ in range(next(numbers)):
        n = next(numbers)
        m = next(numbers)
        adj = [0] * n
        for _ in range(m):
            u = next(numbers)
            v = next(numbers)
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        answers.append(str(min_cover(n, adj)))
    with open('/output/' + name[:-2] + 'out', 'w') as out:
        out.write('\n'.join(answers) + '\n')


if __name__ == '__main__':
    main()
