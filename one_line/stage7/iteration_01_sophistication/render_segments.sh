#!/bin/bash
# Iteration 1: the five weakest moments, revised, rendered at 540x960 with the Stage 5 mix, + side-by-side vs final v1
cd "$(dirname "$0")/../.."
L=stage7/iteration_01_sophistication/logs
run() { python3 film7/run7.py seg "$1" "$2" "$3" --iter iteration_01_sophistication > "$L/$1.log" 2>&1; echo "$1 done $?"; }
run M1_page 0.0 4.6 &
run M2_floor 5.9 8.4 &
run M3_corridor 9.9 12.6 &
run M4_throttle 12.85 15.4 &
wait
run M5_endcard 22.0 25.0
