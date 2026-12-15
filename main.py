import os

FULL = 0x1FF
ROW = [i // 9 for i in range(81)]
COL = [i % 9 for i in range(81)]
BOX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]
CELL_UNITS = tuple((ROW[i] * 9, (9 + COL[i]) * 9, (18 + BOX[i]) * 9)
                   for i in range(81))
UNITS = []
for _r in range(9):
    UNITS.append(tuple(_r * 9 + _c for _c in range(9)))
for _c in range(9):
    UNITS.append(tuple(_r * 9 + _c for _r in range(9)))
for _br in range(0, 9, 3):
    for _bc in range(0, 9, 3):
        UNITS.append(tuple((_br + _dr) * 9 + _bc + _dc
                           for _dr in range(3) for _dc in range(3)))
UNITS = tuple(UNITS)
PEERS = []
for _i in range(81):
    _r, _c = ROW[_i], COL[_i]
    _p = set()
    for _k in range(9):
        _p.add(_r * 9 + _k)
        _p.add(_k * 9 + _c)
    _br, _bc = _r - _r % 3, _c - _c % 3
    for _dr in range(3):
        for _dc in range(3):
            _p.add((_br + _dr) * 9 + _bc + _dc)
    _p.discard(_i)
    PEERS.append(tuple(_p))
PEERS = tuple(PEERS)
BIT_BYTE = [0] * 512
BIT_D = [0] * 512
for _d in range(9):
    BIT_BYTE[1 << _d] = _d + 49
    BIT_D[1 << _d] = _d
POP = [bin(_i).count('1') for _i in range(512)]
BITS = [tuple(1 << _d for _d in range(9) if _i >> _d & 1) for _i in range(512)]


def propagate(grid, cand, counts, qc, qb, empties,
              PEERS=PEERS, CELL_UNITS=CELL_UNITS, UNITS=UNITS,
              BIT_BYTE=BIT_BYTE, BIT_D=BIT_D, BITS=BITS):
    qc_pop = qc.pop
    qb_pop = qb.pop
    qc_append = qc.append
    qb_append = qb.append
    while qc:
        cell = qc_pop()
        bit = qb_pop()
        g = grid[cell]
        if g:
            if g != BIT_BYTE[bit]:
                return -1
            continue
        if not cand[cell] & bit:
            return -1
        grid[cell] = BIT_BYTE[bit]
        others = cand[cell] & ~bit
        cand[cell] = 0
        empties -= 1
        d = BIT_D[bit]
        bases = CELL_UNITS[cell]
        for base in bases:
            counts[base + d] = -99
        for ob in BITS[others]:
            od = BIT_D[ob]
            for base in bases:
                idx = base + od
                counts[idx] -= 1
                if counts[idx] == 1:
                    for cc in UNITS[base // 9]:
                        if cand[cc] & ob:
                            qc_append(cc)
                            qb_append(ob)
                            break
                elif counts[idx] == 0:
                    return -1
        for peer in PEERS[cell]:
            c = cand[peer]
            if c & bit:
                c &= ~bit
                cand[peer] = c
                if not c:
                    return -1
                for base in CELL_UNITS[peer]:
                    idx = base + d
                    counts[idx] -= 1
                    if counts[idx] == 1:
                        for cc in UNITS[base // 9]:
                            if cand[cc] & bit:
                                qc_append(cc)
                                qb_append(bit)
                                break
                if not c & (c - 1):
                    qc_append(peer)
                    qb_append(c)
    return empties


class Restart(Exception):
    pass


def solve(grid, cand, counts, empties, qc, qb, order, budget,
          POP=POP, BITS=BITS, CELL_UNITS=CELL_UNITS, BIT_D=BIT_D):
    empties = propagate(grid, cand, counts, qc, qb, empties)
    if empties <= 0:
        return grid if empties == 0 else None
    budget[0] -= 1
    if budget[0] < 0:
        raise Restart
    best = -1
    best_c = 0
    best_n = 10
    for i in range(81):
        c = cand[i]
        if c:
            n = POP[c]
            if n < best_n:
                best_n = n
                best = i
                best_c = c
                if n == 2:
                    break
    bits = BITS[best_c]
    if order == 1:
        bits = bits[::-1]
    elif order == 2:
        bases = CELL_UNITS[best]
        bits = sorted(bits, key=lambda bit: counts[bases[0] + BIT_D[bit]]
                      + counts[bases[1] + BIT_D[bit]]
                      + counts[bases[2] + BIT_D[bit]])
    for bit in bits:
        g2 = bytearray(grid)
        c2 = cand[:]
        n2 = counts[:]
        r = solve(g2, c2, n2, empties, [best], [bit], order, budget)
        if r is not None:
            return r
    return None


def init_state(puz):
    grid = bytearray(puz)
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    empties = 0
    for i, v in enumerate(puz):
        if v == 46:
            grid[i] = 0
            empties += 1
        else:
            bit = 1 << (v - 49)
            rows[ROW[i]] |= bit
            cols[COL[i]] |= bit
            boxes[BOX[i]] |= bit
    cand = [0] * 81
    counts = [0] * 243
    qc = []
    qb = []
    for i in range(81):
        if not grid[i]:
            m = FULL & ~(rows[ROW[i]] | cols[COL[i]] | boxes[BOX[i]])
            cand[i] = m
            if not m & (m - 1):
                qc.append(i)
                qb.append(m)
            for bit in BITS[m]:
                d = BIT_D[bit]
                for base in CELL_UNITS[i]:
                    counts[base + d] += 1
    for u in range(27):
        base = u * 9
        for d in range(9):
            if counts[base + d] == 1:
                bit = 1 << d
                for cc in UNITS[u]:
                    if cand[cc] & bit:
                        if cand[cc] != bit:
                            qc.append(cc)
                            qb.append(bit)
                        break
    return grid, cand, counts, empties, qc, qb


def solve_puzzle(puz):
    if b'.' not in puz:
        return bytes(puz)
    # Digit order can make search explode on rare hard puzzles; cap the
    # guess nodes per ordering and restart with another ordering.
    for order, cap in ((0, 600), (1, 600), (2, 1 << 30)):
        grid, cand, counts, empties, qc, qb = init_state(puz)
        try:
            return bytes(solve(grid, cand, counts, empties, qc, qb,
                               order, [cap]))
        except Restart:
            continue


def main():
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    name = os.listdir(in_dir)[0]
    with open(in_dir + '/' + name, 'rb') as f:
        data = f.read().split()
    cache = {}
    out = []
    for puz in data[1:]:
        sol = cache.get(puz)
        if sol is None:
            sol = solve_puzzle(puz)
            cache[puz] = sol
        out.append(sol)
    with open(out_dir + '/' + name[:-3] + '.out', 'wb') as f:
        f.write(b'\n'.join(out) + b'\n')


main()
