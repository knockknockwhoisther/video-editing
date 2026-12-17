#!/bin/bash
# Re-render only the experiment frames that are missing (e.g. after a container restart).
R=/home/user/video-editing/one_line/stage7/iteration_03/phase3_camera/scripts/render_some.py
O=/home/user/video-editing/one_line/stage7/iteration_04_visual/experiments/frames
L=/home/user/video-editing/one_line/stage7/iteration_04_visual/logs
for e in "X3_s7_ink_release s7rel=INK 584 650" "X4_chase_arc chase=ARC 240 293"; do
  set -- $e; name=$1; v=$2; a=$3; z=$4
  miss=(); for f in $(seq $a $z); do [ -f $O/$name/$(printf %05d $f).png ] || miss+=($f); done
  start=$(date +%s)
  for j in 0 1 2 3; do
    fl=$(for ((i=j;i<${#miss[@]};i+=4)); do echo ${miss[$i]}; done | paste -sd, -)
    [ -n "$fl" ] && S7V=$v nice python3 $R $O/$name 1.0 $fl > $L/${name}_resume_$j.log 2>&1 &
  done
  wait
  echo "$name $v resumed ${#miss[@]} frames $(( $(date +%s) - start ))s wall" | tee -a $L/render_times.txt
done
cd /home/user/video-editing/one_line/stage7/iteration_04_visual/scripts && nice python3 make_comparisons.py > ../logs/comparisons.log 2>&1
echo ALLDONE >> ../logs/comparisons.log
