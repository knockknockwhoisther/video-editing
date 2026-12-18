"""ZINDAGI — master timeline dispatcher: film frame -> section renderer."""
import film_a as A, film_b as B, film_c as C
LAST = C.TAIL_END - 1
def frame(n):
    if n < A.F_DROP: return A.frame(n)
    if n < B.B(8): return B.frame(n)
    return C.frame(n)
