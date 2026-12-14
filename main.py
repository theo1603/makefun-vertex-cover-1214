"""Exact minimum vertex cover sizes for a batch of small graphs.

Reads the batch from the single file in the input directory (<id>.in)
and writes one answer per graph to <id>.out in the output directory.
The directories come from MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR when
set (the local grader's process driver), else /input and /output.
With no input file it falls back to stdin -> stdout, which is how the
public sample is checked.

Method: a minimum vertex cover is the complement of a maximum
independent set, so each graph is solved as a maximum independent set
problem over bitmask adjacency (Python ints, at most 40 vertices).

The search is a Tomita-style branch and bound.  At every node the
remaining vertices are partitioned greedily into cliques; an
independent set meets each clique at most once, so the clique index of
a vertex bounds what any branch through it can still add, and branches
that cannot beat the incumbent are pruned.  Vertices are branched on
from the last clique backwards, each branch taking the vertex into the
set and deleting it together with its neighbours and with every vertex
already passed over.

Three cheap specialisations help on the sparse side, where the clique
bound is weakest: vertices are relabelled by increasing degree (so the
greedy clique partition starts from low-degree vertices), disconnected
components are solved separately and summed, and on sparse graphs a
leaf reduction runs first -- some maximum independent set contains any
given leaf (or isolated vertex), so it can be taken at once together
with its neighbour.  A greedy independent set seeds the incumbent.
"""

import os
import sys


def solve(n, adj):
    """Return the minimum vertex cover size of the graph (n, adj).

    adj[v] is a bitmask of v's neighbours; duplicate edges have already
    collapsed into the mask.
    """
    if n == 0:
        return 0
    degs = [a.bit_count() for a in adj]
    avg_deg = sum(degs) / n
    min_deg = min(degs)

    # Relabel by increasing degree when degrees actually vary and the
    # graph is not dense (relabelling costs one pass over the edges).
    if avg_deg <= 12 and max(degs) - min_deg > 1:
        order = sorted(range(n), key=degs.__getitem__)
        pos = [0] * n
        for i, v in enumerate(order):
            pos[v] = i
        new_adj = [0] * n
        for v in range(n):
            m = 0
            mm = adj[v]
            while mm:
                lsb = mm & -mm
                m |= 1 << pos[lsb.bit_length() - 1]
                mm ^= lsb
            new_adj[pos[v]] = m
        adj = new_adj
    adj = tuple(adj)
    full = (1 << n) - 1
    non_adj = tuple(full & ~adj[v] & ~(1 << v) for v in range(n))
    # Leaf reduction pays when leaves are plausibly present: very sparse
    # graphs, or sparse graphs that already have a vertex of degree <= 1.
    use_leaf = avg_deg < 4.5 or (avg_deg < 7 and min_deg <= 1)

    # Split into connected components on sparse graphs; dense graphs
    # are essentially always connected, so skip the check there.
    components = [full]
    if avg_deg < 7 and n > 1:
        components = []
        rest = full
        while rest:
            lsb = rest & -rest
            comp = lsb
            frontier = lsb
            while frontier:
                nb = 0
                mm = frontier
                while mm:
                    bit = mm & -mm
                    nb |= adj[bit.bit_length() - 1]
                    mm ^= bit
                frontier = nb & rest & ~comp
                comp |= frontier
            components.append(comp)
            rest &= ~comp

    alpha = 0  # size of a maximum independent set, summed over parts
    for comp in components:
        if comp & (comp - 1) == 0:
            alpha += 1
            continue
        # Greedy incumbent: scan vertices in increasing-degree order
        # (the relabelling) and in reverse, keep the larger set.
        best = 0
        for order in (range(n), range(n - 1, -1, -1)):
            chosen = 0
            cnt = 0
            for v in order:
                if comp >> v & 1 and not adj[v] & chosen:
                    chosen |= 1 << v
                    cnt += 1
            if cnt > best:
                best = cnt
        best_box = [best]

        def expand(mask, cur, adj=adj, non_adj=non_adj, best_box=best_box):
            if use_leaf:
                # Take leaves (and isolated vertices) into the set.
                while mask:
                    leaf = -1
                    leaf_nb = 0
                    mm = mask
                    while mm:
                        lsb = mm & -mm
                        v = lsb.bit_length() - 1
                        mm ^= lsb
                        nb = adj[v] & mask
                        if nb.bit_count() <= 1:
                            leaf = v
                            leaf_nb = nb
                            break
                    if leaf < 0:
                        break
                    cur += 1
                    mask &= ~((1 << leaf) | leaf_nb)
                if not mask:
                    if cur > best_box[0]:
                        best_box[0] = cur
                    return
                if cur + mask.bit_count() <= best_box[0]:
                    return
            # Greedy partition of the remaining vertices into cliques.
            # colors[i] is the 1-based clique index of ordered[i], an
            # upper bound on what ordered[:i+1] can add to the set.
            ordered = []
            colors = []
            add_v = ordered.append
            add_c = colors.append
            rest = mask
            color = 0
            while rest:
                color += 1
                cand = rest
                while cand:
                    lsb = cand & -cand
                    v = lsb.bit_length() - 1
                    rest &= ~lsb
                    cand &= adj[v]
                    add_v(v)
                    add_c(color)
            if cur + color <= best_box[0]:
                return
            # Branch from the last vertex backwards.  pref is the mask
            # of vertices before the current one; taking v into the
            # set leaves only its non-neighbours among them.
            pref = mask
            i = len(ordered) - 1
            while i >= 0:
                if cur + colors[i] <= best_box[0]:
                    return
                v = ordered[i]
                pref ^= 1 << v
                new_mask = pref & non_adj[v]
                if new_mask:
                    expand(new_mask, cur + 1)
                elif cur + 1 > best_box[0]:
                    best_box[0] = cur + 1
                i -= 1

        expand(comp, 0)
        alpha += best_box[0]
    return n - alpha


def run(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    answers = []
    idx = 1
    for _ in range(nums[0]):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        adj = [0] * n
        for _ in range(m):
            u = nums[idx]
            v = nums[idx + 1]
            idx += 2
            if u != v:
                adj[u] |= 1 << v
                adj[v] |= 1 << u
        answers.append(str(solve(n, adj)))
    return ("\n".join(answers) + "\n").encode()


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(input_dir)
    except OSError:
        names = []
    if names:
        name = names[0]
        with open(os.path.join(input_dir, name), "rb") as fh:
            data = fh.read()
        out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
        os.makedirs(output_dir, exist_ok=True)
        with open(os.path.join(output_dir, out_name), "wb") as fh:
            fh.write(run(data))
    else:
        sys.stdout.buffer.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
