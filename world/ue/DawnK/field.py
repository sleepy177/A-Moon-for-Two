"""Rebuild the exclusion grid with the 13c0785 routes, leaving G2 tests intact."""
import sys
from pathlib import Path
root=Path.cwd();sys.path[:0]=[str(root/'Tests'),str(root)]
import MeadowField as field
trace,work=map(Path,sys.argv[-2:])
field.FEET='26fb04d35e15d4ae3049fc730ebc5c857af4bc25473af19d62e040279d09682e'
if '--' in sys.argv:
    import MeadowInputs
    MeadowInputs.TRACE_SHA=field.FEET
    MeadowInputs.bake(trace/'all.csv',work/'actual.npz')
else:
    field.PAIR='0b6f508ef46d6bab45d709ee9c4e5e9f91bbe5a4b867bd4e76d1d331cc898718'
    paths=field.route_arrays(trace/'all.csv',trace/'paired/pair.csv')
    field.build(field.Ground(work/'actual.npz',work/'field.so'),paths,work/'field.npz')
