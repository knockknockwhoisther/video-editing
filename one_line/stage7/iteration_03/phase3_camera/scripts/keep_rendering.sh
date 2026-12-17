#!/bin/bash
# Keep the 4 resumable render workers alive until all 750 frames exist.
cd /home/user/video-editing/one_line
D=stage7/iteration_03/phase3_camera/frames/film_p3
while [ $(ls $D 2>/dev/null | grep -c png) -lt 750 ]; do
  for j in 0 1 2 3; do
    if ! pgrep -f "render_frames.py frames film7 film_p3 0 25 --scale 1.0 --worker $j/4" >/dev/null; then
      nohup python3 stage7/render_frames.py frames film7 film_p3 0 25 --scale 1.0 --worker $j/4 --iter iteration_03/phase3_camera >> stage7/iteration_03/phase3_camera/logs/render_p3_$j.log 2>&1 &
    fi
  done
  sleep 60
done
echo "all 750 frames"
