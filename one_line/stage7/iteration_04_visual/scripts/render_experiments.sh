#!/bin/bash
# Iteration 4 visual experiments: render each experiment's representative window at full resolution (1080x1920),
# with the same grain seed and media registry as the approved Phase 3 masters.  Baseline frames are NOT re-rendered:
# they are read from phase3_camera/frames/film_p3 (verified bit-identical when re-rendered with no S7V set).
#   name  S7V  first_frame  last_frame
set -u
R=/home/user/video-editing/one_line/stage7/iteration_03/phase3_camera/scripts/render_some.py
O=/home/user/video-editing/one_line/stage7/iteration_04_visual/experiments/frames
L=/home/user/video-editing/one_line/stage7/iteration_04_visual/logs
EXPS=(
 "X1_throttle_ramp thr=RAMP 415 525"
 "X5_counter_settle cnt=SETTLE 518 580"
 "X2_s7_punch s7sep=PUNCH 565 600"
 "X3_s7_ink_release s7rel=INK 584 650"
 "X4_chase_arc chase=ARC 240 293"
)
for e in "${EXPS[@]}"; do
  set -- $e; name=$1; v=$2; a=$3; z=$4
  [ $# -ge 4 ] || continue
  if [ -n "${ONLY:-}" ] && [[ ! " $ONLY " == *" $name "* ]]; then continue; fi
  start=$(date +%s)
  for j in 0 1 2 3; do
    fl=$(seq $((a+j)) 4 $z | paste -sd, -)
    S7V=$v nice python3 $R $O/$name 1.0 $fl > $L/${name}_$j.log 2>&1 &
  done
  wait
  echo "$name $v $a-$z $(( $(date +%s) - start ))s wall" | tee -a $L/render_times.txt
done
