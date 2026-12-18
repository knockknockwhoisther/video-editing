#!/bin/bash
# Iteration 5 experiments P1-P3, rendered at full resolution on top of the approved Iteration 4 switches.
# Resumable: only missing frames are rendered.  P4/P5 are post passes (letterpress_post.py).
set -u
BASE="thr=RAMP,cnt=SETTLE,s7sep=PUNCH,s7rel=INK,chase=ARC"
R=/home/user/video-editing/one_line/stage7/iteration_03/phase3_camera/scripts/render_some.py
E=/home/user/video-editing/one_line/stage7/iteration_05_premium/experiments/frames
L=/home/user/video-editing/one_line/stage7/iteration_05_premium/logs; mkdir -p $L
render() {  # name, switches, frames...
  name=$1; sw=$2; shift 2; out=$E/$name; mkdir -p $out; miss=()
  for f in "$@"; do [ -f $out/$(printf %05d $f).png ] || miss+=($f); done
  s=$(date +%s)
  for j in 0 1 2 3; do
    fl=$(for ((i=j;i<${#miss[@]};i+=4)); do echo ${miss[$i]}; done | paste -sd, -)
    [ -n "$fl" ] && S7V="$BASE,$sw" nice python3 $R $out 1.0 $fl > $L/${name}_$j.log 2>&1 &
  done
  wait
  echo "$name ${#miss[@]} frames $(( $(date +%s) - s ))s" >> $L/render_times.txt
}
render P3_s7_prints "s7print=ON" $(seq 618 662)
render P1_throttle_lit "stage=LIT" $(seq 415 525)
render P2_throttle_lit_lineLight "stage=LIT,lline=ON" $(seq 415 525)
echo DONE >> $L/render_times.txt
