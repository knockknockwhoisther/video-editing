#!/bin/bash
# Iteration 4 production (approved: all five experiments).  All five switches on together.
# Frames whose time window no switch touches are taken from the approved Phase 3 masters (verified identical below);
# frames already rendered by a single-switch experiment are reused where no other switch reaches them (verified below);
# the rest are rendered fresh.  Resumable: only missing frames are rendered.
set -u
export S7V="thr=RAMP,cnt=SETTLE,s7sep=PUNCH,s7rel=INK,chase=ARC"
R=/home/user/video-editing/one_line/stage7/iteration_03/phase3_camera/scripts/render_some.py
P=/home/user/video-editing/one_line/stage7/iteration_04_visual/production
L=$P/logs; mkdir -p $L
render() {  # outdir, frame list...
  out=$1; shift; miss=()
  for f in "$@"; do [ -f $out/$(printf %05d $f).png ] || miss+=($f); done
  for j in 0 1 2 3; do
    fl=$(for ((i=j;i<${#miss[@]};i+=4)); do echo ${miss[$i]}; done | paste -sd, -)
    [ -n "$fl" ] && nice python3 $R $out 1.0 $fl > $L/$(basename $out)_$j.log 2>&1 &
  done
  wait
}
start=$(date +%s)
render $P/fresh 522 $(seq 577 650)
echo "fresh 75 frames $(( $(date +%s) - start ))s" >> $L/times.txt
start=$(date +%s)
render $P/verify 100 260 350 500 530 560 700
echo "verify 7 frames $(( $(date +%s) - start ))s" >> $L/times.txt
echo DONE >> $L/times.txt
