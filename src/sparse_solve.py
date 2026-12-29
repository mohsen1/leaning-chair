"""Cross-platform symmetric sparse direct solver wrapper.
Uses Intel MKL PARDISO (pypardiso) when available (Linux/x86_64), otherwise SuiteSparse CHOLMOD via cvxopt
(supernodal Cholesky with cached symbolic factorization), falling back to SciPy SuperLU for indefinite systems.
All callers pass upper-triangular symmetric CSR matrices A (matching PARDISO mtype=2 / -2 convention)."""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

try:
    import pypardiso as _pp
    HAS_PARDISO = True
except Exception:
    _pp = None
    HAS_PARDISO = False

try:
    import cvxopt as _cvx
    import cvxopt.cholmod as _cm
    HAS_CHOLMOD = True
except Exception:
    _cvx = _cm = None
    HAS_CHOLMOD = False


class _FallbackSolver:
    """Drop-in subset of pypardiso.PyPardisoSolver backed by SuiteSparse CHOLMOD (or SuperLU for indefinite matrices)."""
    def __init__(self, mtype=2, **kw):
        self.mtype = mtype
        self._F = None
        self._lu = None
        self._phase = 13
        self._shape = None
        self._nnz = None
        self._row = None
        self._col = None

    def _to_cvx_lower(self, A):
        # A is upper-triangular CSR; its transpose A.T is lower-triangular CSC with identical indptr/indices/data.
        if not sp.isspmatrix_csr(A):
            A = A.tocsr()
        n = A.shape[0]
        if self._row is None or self._nnz != A.nnz or self._shape != A.shape:
            # Build COO indices for lower triangle (col of A.T = row of A, row of A.T = col of A)
            self._col = np.repeat(np.arange(n, dtype=np.int64), np.diff(A.indptr))
            self._row = A.indices.astype(np.int64, copy=False)
            self._shape = A.shape
            self._nnz = A.nnz
            self._F = None
        return _cvx.spmatrix(A.data.astype(np.float64, copy=False), self._row, self._col, A.shape)

    def factorize(self, A, symbolic=True):
        if HAS_CHOLMOD:
            try:
                X = self._to_cvx_lower(A)
                if symbolic or self._F is None:
                    self._F = _cm.symbolic(X, uplo='L')
                _cm.numeric(X, self._F)
                self._lu = None
                return
            except ArithmeticError:
                # Matrix is indefinite (e.g. shifted eigenvalue problem); fall back to SuperLU
                self._F = None
        Af = (A + sp.triu(A, 1).T).tocsc()
        self._lu = sla.splu(Af, permc_spec='MMD_AT_PLUS_A')

    def solve(self, A, b):
        if self._F is None and self._lu is None:
            self.factorize(A, symbolic=True)
        b = np.asarray(b, dtype=np.float64)
        if self._F is not None:
            if b.ndim == 1:
                B = _cvx.matrix(b, (b.shape[0], 1))
                _cm.solve(self._F, B)
                return np.asarray(B).ravel()
            B = _cvx.matrix(np.asfortranarray(b))
            _cm.solve(self._F, B)
            return np.asarray(B)
        if b.ndim == 1:
            return self._lu.solve(b)
        out = np.empty_like(b)
        for j in range(b.shape[1]):
            out[:, j] = self._lu.solve(b[:, j])
        return out

    def set_phase(self, phase):
        self._phase = phase

    def _call_pardiso(self, A, b):
        if self._phase in (11, 12):
            self.factorize(A, symbolic=True)
            return None
        if self._phase == 22:
            self.factorize(A, symbolic=(self._F is None))
            return None
        return self.solve(A, b)

    def free_memory(self, everything=False):
        self._F = None
        self._lu = None
        if everything:
            self._row = self._col = None


def Solver(mtype=2, **kw):
    if HAS_PARDISO:
        return _pp.PyPardisoSolver(mtype=mtype, **kw)
    return _FallbackSolver(mtype=mtype, **kw)
