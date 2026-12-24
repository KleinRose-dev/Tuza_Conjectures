"""Verify the circulant used in the Ramsey cone."""
from itertools import combinations

N = 105
DISTANCES = {5, 7, 13, 16, 27, 31, 33, 42, 52}
NEIGHBOURS = DISTANCES | {N - d for d in DISTANCES}
MASK = sum(1 << d for d in NEIGHBOURS)


def independent(candidates, chosen):
    if chosen == 19:
        return True
    while candidates.bit_count() >= 19 - chosen:
        bit = candidates & -candidates
        vertex = bit.bit_length() - 1
        if 19 * vertex > N * chosen:
            return False
        candidates ^= bit
        # All remaining positions are greater, so only positive forward differences matter.
        if independent(candidates & ~(MASK << vertex), chosen + 1):
            return True
    return False


assert len(NEIGHBOURS) == 18
assert all((b - a) % N not in NEIGHBOURS for a, b in combinations(NEIGHBOURS, 2))
assert 16 in NEIGHBOURS and len({i * 16 % N for i in range(N)}) == N
assert not independent((1 << N) - 1, 0)
print('Circulant: independence 18, matching 52; cone packing 52, cover 87.')
