import os
import sys


def solve_puzzle(n, grid, ineqs):
    full = (1 << n) - 1
    size = n * n
    masks = [full] * size

    for i, v in enumerate(grid):
        if v:
            masks[i] = 1 << (v - 1)

    peers = [[] for _ in range(size)]
    for r in range(n):
        base = r * n
        for c in range(n):
            i = base + c
            p = peers[i]
            for cc in range(n):
                if cc != c:
                    p.append(base + cc)
            for rr in range(n):
                if rr != r:
                    p.append(rr * n + c)

    units = [[r * n + c for c in range(n)] for r in range(n)]
    units += [[r * n + c for r in range(n)] for c in range(n)]

    ineq = [[] for _ in range(size)]
    for r1, c1, r2, c2 in ineqs:
        u = r1 * n + c1
        v = r2 * n + c2
        ineq[u].append((v, 0))
        ineq[v].append((u, 1))

    gt_allow = [full ^ ((1 << (k + 1)) - 1) for k in range(n)]
    lt_allow = [(1 << k) - 1 for k in range(n)]

    def propagate(m, seeds):
        inq = bytearray(size)
        q = []
        for i in seeds:
            if not inq[i]:
                inq[i] = 1
                q.append(i)
        head = 0
        while True:
            while head < len(q):
                i = q[head]
                head += 1
                inq[i] = 0
                mi = m[i]
                if mi == 0:
                    return False
                if is_singleton(mi):
                    clear = ~mi
                    for p in peers[i]:
                        mp = m[p]
                        nm = mp & clear
                        if nm != mp:
                            if nm == 0:
                                return False
                            m[p] = nm
                            if not inq[p]:
                                inq[p] = 1
                                q.append(p)
                for other, kind in ineq[i]:
                    if kind == 0:
                        low = (mi & -mi).bit_length() - 1
                        allow = gt_allow[low]
                    else:
                        allow = lt_allow[mi.bit_length() - 1]
                    mo = m[other]
                    nm = mo & allow
                    if nm != mo:
                        if nm == 0:
                            return False
                        m[other] = nm
                        if not inq[other]:
                            inq[other] = 1
                            q.append(other)
            changed = False
            for unit in units:
                ln = len(unit)
                for idx in range(ln):
                    a = unit[idx]
                    ma = m[a]
                    if is_singleton(ma):
                        continue
                    others = 0
                    for jdx in range(ln):
                        if jdx != idx:
                            others |= m[unit[jdx]]
                    uniq = ma & ~others
                    if uniq:
                        if uniq & (uniq - 1):
                            return False
                        m[a] = uniq
                        if not inq[a]:
                            inq[a] = 1
                            q.append(a)
                        changed = True
            if not changed:
                return True

    def search(m, seeds):
        if not propagate(m, seeds):
            return None
        best = -1
        best_count = n + 1
        for i, mask in enumerate(m):
            cnt = mask.bit_count()
            if 1 < cnt < best_count:
                best_count = cnt
                best = i
                if cnt == 2:
                    break
        if best < 0:
            return m

        bits = m[best]
        while bits:
            bit = bits & -bits
            bits ^= bit
            nm = m.copy()
            nm[best] = bit
            res = search(nm, (best,))
            if res is not None:
                return res
        return None

    result = search(masks, range(size))
    if result is None:
        return None
    return [mask.bit_length() for mask in result]


def is_singleton(mask):
    return mask != 0 and mask & (mask - 1) == 0


def read_puzzles(path):
    with open(path, "rb") as f:
        tokens = iter(f.read().split())
    count = int(next(tokens))
    puzzles = []
    for _ in range(count):
        n = int(next(tokens))
        k = int(next(tokens))
        grid = [int(next(tokens)) for _ in range(n * n)]
        ineqs = []
        for _ in range(k):
            r1 = int(next(tokens))
            c1 = int(next(tokens))
            r2 = int(next(tokens))
            c2 = int(next(tokens))
            ineqs.append((r1, c1, r2, c2))
        puzzles.append((n, grid, ineqs))
    return puzzles


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in sorted(os.listdir(in_dir)):
        if entry.endswith(".in"):
            name = entry
            break
    if name is None:
        return
    out_lines = []
    for n, grid, ineqs in read_puzzles(os.path.join(in_dir, name)):
        values = solve_puzzle(n, grid, ineqs)
        for r in range(n):
            row = values[r * n:(r + 1) * n]
            out_lines.append(" ".join(map(str, row)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w", encoding="utf-8") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
