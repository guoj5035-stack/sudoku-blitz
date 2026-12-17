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
# per cell: the 3 unit cell-tuples (avoids UNITS[base // 9] in propagate)
CELL_UNIT_CELLS = tuple((UNITS[ROW[i]], UNITS[9 + COL[i]], UNITS[18 + BOX[i]])
                        for i in range(81))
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
# per cell: (peer, base_a, unit_a, base_b, unit_b) for the peer's two
# units not shared with the cell; the shared unit's count for the placed
# digit is already -99, so updating it would be wasted work.
PEER_INFO = []
for _i in range(81):
    _r, _c = ROW[_i], COL[_i]
    _info = []
    for _p in PEERS[_i]:
        _pr, _pc = ROW[_p], COL[_p]
        _pb = CELL_UNITS[_p]
        _pu = CELL_UNIT_CELLS[_p]
        if _pr == _r:
            _info.append((_p, _pb[1], _pu[1], _pb[2], _pu[2]))
        elif _pc == _c:
            _info.append((_p, _pb[0], _pu[0], _pb[2], _pu[2]))
        else:
            _info.append((_p, _pb[0], _pu[0], _pb[1], _pu[1]))
    PEER_INFO.append(tuple(_info))
PEER_INFO = tuple(PEER_INFO)
BIT_BYTE = [0] * 512
BIT_D = [0] * 512
for _d in range(9):
    BIT_BYTE[1 << _d] = _d + 49
    BIT_D[1 << _d] = _d
POP = [bin(_i).count('1') for _i in range(512)]
BITS = [tuple(1 << _d for _d in range(9) if _i >> _d & 1) for _i in range(512)]
BITS_D = [tuple((1 << _d, _d) for _d in range(9) if _i >> _d & 1)
          for _i in range(512)]


def propagate(grid, cand, counts, q, empties,
              PEER_INFO=PEER_INFO, CELL_UNITS=CELL_UNITS,
              CELL_UNIT_CELLS=CELL_UNIT_CELLS,
              BIT_BYTE=BIT_BYTE, BIT_D=BIT_D, BITS_D=BITS_D):
    # q holds encoded assignments: cell << 9 | bit
    q_pop = q.pop
    q_append = q.append
    while q:
        x = q_pop()
        cell = x >> 9
        bit = x & 511
        bb = BIT_BYTE[bit]
        g = grid[cell]
        if g:
            if g != bb:
                return -1
            continue
        cm = cand[cell]
        if not cm & bit:
            return -1
        grid[cell] = bb
        others = cm & ~bit
        cand[cell] = 0
        empties -= 1
        d = BIT_D[bit]
        b0, b1, b2 = CELL_UNITS[cell]
        counts[b0 + d] = -99
        counts[b1 + d] = -99
        counts[b2 + d] = -99
        u0, u1, u2 = CELL_UNIT_CELLS[cell]
        for ob, od in BITS_D[others]:
            idx = b0 + od
            counts[idx] -= 1
            if counts[idx] == 1:
                for cc in u0:
                    if cand[cc] & ob:
                        q_append(cc << 9 | ob)
                        break
            elif counts[idx] == 0:
                return -1
            idx = b1 + od
            counts[idx] -= 1
            if counts[idx] == 1:
                for cc in u1:
                    if cand[cc] & ob:
                        q_append(cc << 9 | ob)
                        break
            elif counts[idx] == 0:
                return -1
            idx = b2 + od
            counts[idx] -= 1
            if counts[idx] == 1:
                for cc in u2:
                    if cand[cc] & ob:
                        q_append(cc << 9 | ob)
                        break
            elif counts[idx] == 0:
                return -1
        for peer, pa, ua, pb, ub in PEER_INFO[cell]:
            c = cand[peer]
            if c & bit:
                c &= ~bit
                cand[peer] = c
                if not c:
                    return -1
                idx = pa + d
                counts[idx] -= 1
                if counts[idx] == 1:
                    for cc in ua:
                        if cand[cc] & bit:
                            q_append(cc << 9 | bit)
                            break
                idx = pb + d
                counts[idx] -= 1
                if counts[idx] == 1:
                    for cc in ub:
                        if cand[cc] & bit:
                            q_append(cc << 9 | bit)
                            break
                if not c & (c - 1):
                    q_append(peer << 9 | c)
    return empties


class Restart(Exception):
    pass


def solve(grid, cand, counts, empties, q, order, budget,
          POP=POP, BITS=BITS, CELL_UNITS=CELL_UNITS, BIT_D=BIT_D,
          PEERS=PEERS):
    empties = propagate(grid, cand, counts, q, empties)
    if empties <= 0:
        return grid if empties == 0 else None
    budget[0] -= 1
    if budget[0] < 0:
        raise Restart
    # MRV; ties broken by degree (sum of peers' candidate counts),
    # which cuts guess nodes sharply on hard puzzles.
    best_n = 10
    ties = []
    for i in range(81):
        c = cand[i]
        if c:
            n = POP[c]
            if n < best_n:
                best_n = n
                ties = [i]
            elif n == best_n:
                ties.append(i)
    if len(ties) == 1:
        best = ties[0]
    else:
        # cap degree evaluation: on sparse boards ties are numerous and
        # the heuristic rarely pays for evaluating all of them
        best = ties[0]
        best_deg = -1
        for i in ties[:8]:
            deg = 0
            for p in PEERS[i]:
                deg += POP[cand[p]]
            if deg > best_deg:
                best_deg = deg
                best = i
    bits = BITS[cand[best]]
    if order == 2:
        bits = bits[::-1]
    elif len(bits) == 2:
        # least-constraining first (order 1 flips it: restart fallback)
        b0, b1, b2 = CELL_UNITS[best]
        d0 = BIT_D[bits[0]]
        d1 = BIT_D[bits[1]]
        w0 = counts[b0 + d0] + counts[b1 + d0] + counts[b2 + d0]
        w1 = counts[b0 + d1] + counts[b1 + d1] + counts[b2 + d1]
        if (w0 > w1) != (order == 1):
            bits = (bits[1], bits[0])
    else:
        b0, b1, b2 = CELL_UNITS[best]
        bits = sorted(bits, key=lambda bit: counts[b0 + BIT_D[bit]]
                      + counts[b1 + BIT_D[bit]] + counts[b2 + BIT_D[bit]],
                      reverse=(order == 1))
    base_q = best << 9
    for bit in bits:
        g2 = bytearray(grid)
        c2 = cand[:]
        n2 = counts[:]
        r = solve(g2, c2, n2, empties, [base_q | bit], order, budget)
        if r is not None:
            return r
    return None


def init_state(puz):
    grid = bytearray(puz)
    rows = [0] * 9
    cols = [0] * 9
    boxes = [0] * 9
    empties = 0
    conflict = False
    for i, v in enumerate(puz):
        if v == 46:
            grid[i] = 0
            empties += 1
        else:
            bit = 1 << (v - 49)
            if rows[ROW[i]] & bit or cols[COL[i]] & bit \
                    or boxes[BOX[i]] & bit:
                conflict = True
            rows[ROW[i]] |= bit
            cols[COL[i]] |= bit
            boxes[BOX[i]] |= bit
    cand = [0] * 81
    counts = [0] * 243
    q = []
    q_append = q.append
    for i in range(81):
        if not grid[i]:
            m = FULL & ~(rows[ROW[i]] | cols[COL[i]] | boxes[BOX[i]])
            cand[i] = m
            if not m & (m - 1):
                q_append(i << 9 | m)
            b0, b1, b2 = CELL_UNITS[i]
            for bit, d in BITS_D[m]:
                counts[b0 + d] += 1
                counts[b1 + d] += 1
                counts[b2 + d] += 1
    for u in range(27):
        base = u * 9
        unit = UNITS[u]
        for d in range(9):
            if counts[base + d] == 1:
                bit = 1 << d
                for cc in unit:
                    if cand[cc] & bit:
                        if cand[cc] != bit:
                            q_append(cc << 9 | bit)
                        break
    return grid, cand, counts, empties, q, conflict


def solve_puzzle(puz):
    if 48 in puz:
        puz = puz.replace(b'0', b'.')
    if b'.' not in puz:
        return bytes(puz)
    # Digit order can make search explode on rare hard puzzles; cap the
    # guess nodes per ordering and restart with another ordering.
    # Unsolvable or conflicting givens return the puzzle unchanged
    # (one 81-char line) instead of crashing the whole batch.
    for order, cap in ((0, 600), (1, 600), (2, 1 << 30)):
        grid, cand, counts, empties, q, conflict = init_state(puz)
        if conflict:
            return bytes(puz)
        try:
            r = solve(grid, cand, counts, empties, q, order, [cap])
        except Restart:
            continue
        return bytes(r) if r is not None else bytes(puz)
    return bytes(puz)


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
