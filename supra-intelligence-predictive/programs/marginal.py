"""Exact model averaging on up to six public Boolean questions and 16 masks."""
import ctypes as ct
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
engine = ct.CDLL(str(ROOT / 'forest.so')).replay
index = np.ctypeslib.ndpointer(dtype=np.int32, ndim=1, flags='C_CONTIGUOUS')
output = np.ctypeslib.ndpointer(dtype=np.float64, ndim=2, flags='C_CONTIGUOUS')
engine.argtypes = [ct.c_int] * 4 + [ct.c_double, index, index, output]
engine.restype = ct.c_double


def replay(bits, observed, batch=16, table=False, eta=1.5):
    """Return all pre-update predictive masses and log normalizer."""
    bits = np.asarray(bits)
    labels = np.asarray(observed)
    if bits.ndim != 2 or not 1 <= bits.shape[1] <= 6 or not np.isin(bits, [0, 1]).all():
        raise ValueError('one to six binary predicates required')
    n, d = bits.shape
    if labels.shape != (n,) or not np.isin(labels, np.arange(-1, 16)).all():
        raise ValueError('one label per round, -1 for missing or 0..15')
    if table not in (0, 1, 2):
        raise ValueError('tree, saturated or constant-plus-saturated required')
    if not isinstance(batch, int) or batch < 0 or not np.isfinite(eta) or eta < 0:
        raise ValueError('invalid run length unit or learning rate')
    x = np.ascontiguousarray(bits @ (1 << np.arange(d)), np.int32)
    y = np.ascontiguousarray(labels, np.int32)
    result = np.zeros((n, 16))
    logz = engine(d, n, batch, int(table), eta, x, y, result)
    if not np.allclose(result.sum(axis=1), 1., atol=1e-10, rtol=0):
        raise ArithmeticError('predictive mass lost')
    return result, logz
