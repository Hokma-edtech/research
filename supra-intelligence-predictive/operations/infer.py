"""Recover unknown operations from final-output queries, with optional abstention."""
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, permutations, product
import numpy as np

D, R = 16, 4
N, K = D**2, 16
EDGES = ((0,0), (1,0), (1,1), (2,1), (2,2))
TASKS = tuple(product(range(3), repeat=2))
TEST = tuple(e for e in TASKS if e not in EDGES)
# Four-coordinate inputs encoded in lexicographic order.
INPUTS = np.indices((D,)*4).reshape(4, -1).T
CUTS = (1,2,3)
LAYOUT = {}
ROWS = {}
for second in CUTS:
    axes = [0, second] + [i for i in CUTS if i != second]
    LAYOUT[second] = np.arange(N*N).reshape((D,)*4).transpose(axes).reshape(N,N)
    ROWS[second] = np.array(np.unravel_index(LAYOUT[second].ravel().argsort(), (N,N)))
PERM = list(permutations(range(R)))
ALIGN = np.array(list(product(PERM, repeat=2)))


class Uncertain(Exception):
    """Stop when the model fails a structural or observation check."""


@dataclass
class Program:
    cut: int
    left: dict
    right: dict
    top: np.ndarray

    def predict(self, edge, inputs):
        i,j = edge
        a,b = ROWS[self.cut][:, inputs]
        return self.top[self.left[i][a], self.right[j][b]]

    def check(self, book):
        for edge, y in book.cache.items():
            keys = np.flatnonzero(y >= 0)
            if not np.array_equal(self.predict(edge, keys), y[keys]):
                raise Uncertain('inconsistent observations')


def profiles(matrix):
    """Rows in order of first appearance, plus one representative per class."""
    _, first, inv = np.unique(matrix, axis=0, return_index=True, return_inverse=True)
    return first.argsort().argsort()[inv.reshape(-1)], np.sort(first)


def root(query, edge, rng):
    live = {c:[rng.permutation(N),rng.permutation(N),[],[]] for c in CUTS}
    classes = {}
    for t in range(K):
        for c in list(live):
            a,b,x,y = live[c]
            x.append(query(edge, LAYOUT[c][:,b[t]]))
            y.append(query(edge, LAYOUT[c][a[t],:]))
            left, ix = profiles(np.stack(x, axis=1))
            right, iy = profiles(np.stack(y, axis=1))
            if max(len(ix),len(iy)) > R:
                del live[c]
            else:
                classes[c] = (left,ix,right,iy)
        if not live:
            raise Uncertain('no valid pairing')
        if len(live) == 1:
            c = next(iter(live))
            left,ix,right,iy = classes[c]
            if len(ix) == len(iy) == R:
                top = query(edge, LAYOUT[c][np.ix_(ix,iy)])
                return Program(c, {edge[0]:left}, {edge[1]:right}, top)
    raise Uncertain('anchor limit')


def distinguishing(top):
    """Select a shortest list of columns separating all the rows."""
    for size in range(1, R+1):
        for subset in combinations(range(R), size):
            if len(np.unique(top[:,subset], axis=0)) == R:
                return np.array(subset)
    raise Uncertain('two latent states have identical responses')


def infer(book, edges, seed):
    model = root(book.ask, edges[0], np.random.default_rng(seed))
    for edge in edges[1:]:
        i,j = edge
        layout = LAYOUT[model.cut]
        if j in model.right and i not in model.left:
            parent, child, key, top = model.right[j], model.left, i, model.top
        elif i in model.left and j not in model.right:
            parent, child, key, top = model.left[i], model.right, j, model.top.T
            layout = layout.T
        else:
            raise ValueError('supply a rooted spanning tree in traversal order')
        columns = distinguishing(top)
        representatives = np.array([np.flatnonzero(parent == u)[0] for u in columns])
        seen = book.ask(edge, layout[:,representatives])
        match = (seen[:,None,:] == top[None,:,columns]).all(axis=2)
        if not np.all(match.sum(axis=1) == 1):
            raise Uncertain('invalid signature')
        child[key] = match.argmax(axis=1)
        if len(np.unique(child[key])) != R:
            raise Uncertain('unsaturated branch')
    model.check(book)
    return model


def alignments(h, other):
    """All relabellings of the second relation into coordinates of the first."""
    image = h[ALIGN[:,0,:,None], ALIGN[:,1,None,:]]
    return ALIGN[(image == other).all(axis=(1,2))]


def repair_plan(h, other):
    """Exact worst-case minimum depth using queries on one bridging edge."""
    lifts = alignments(h, other)
    if not len(lifts):
        raise Uncertain('incompatible shared relations')
    answers = np.stack([h[:,right].ravel() for _,right in lifts])

    @lru_cache(None)
    def solve(indices):
        if len(indices) == 1:
            return 0, int(indices[0])
        best = (float('inf'), None)
        for k in range(R*R):
            low = tuple(i for i in indices if answers[i,k] == 0)
            high = tuple(i for i in indices if answers[i,k] == 1)
            if not low or not high:
                continue
            a, b = solve(low), solve(high)
            depth = 1 + max(a[0],b[0])
            if depth < best[0]:
                best = (depth, (k,a[1],b[1]))
        if best[1] is None:
            raise Uncertain('indistinguishable alignments')
        return best
    depth, tree = solve(tuple(range(len(lifts))))
    return lifts, depth, tree


def bridge(first, second, query, edge=(1,1)):
    if first.cut != second.cut:
        raise Uncertain('incompatible pairings')
    lifts, depth, node = repair_plan(first.top, second.top)
    i,j = edge
    calls = 0
    while not isinstance(node, int):
        a,b = divmod(node[0], R)
        x = np.flatnonzero(first.left[i] == a)[0]
        y = np.flatnonzero(second.right[j] == b)[0]
        result = query(edge, LAYOUT[first.cut][x:x+1,y:y+1])
        node = node[1+int(result.item())]
        calls += 1
    u,v = lifts[node]
    left = {**first.left, **{i:u[g] for i,g in second.left.items()}}
    right = {**first.right, **{j:v[g] for j,g in second.right.items()}}
    return Program(first.cut,left,right,first.top), len(lifts), depth, calls

