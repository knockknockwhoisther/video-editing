#!/bin/bash
# Iteration 2: every treatment rendered from the same code, selected by S7V (see film7/v7.py). 4 in parallel.
cd "$(dirname "$0")/../.."
D=stage7/iteration_02_visual_complexity
one() { IFS='|' read -r name env t0 t1 <<< "$1"; S7V="$env" python3 film7/run7.py render "$name" "$t0" "$t1" --iter iteration_02_visual_complexity > "$D/logs/$name.log" 2>&1; echo "$name done $?"; }
export -f one; export D
grep -v '^$' "$D/jobs.txt" | xargs -P 4 -I{} bash -c 'one "$@"' _ {}
