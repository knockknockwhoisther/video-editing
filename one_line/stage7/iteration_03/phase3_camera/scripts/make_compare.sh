#!/bin/bash
# Phase 3 comparisons against Phase 2.  Run after the P3 film is encoded.
set -e
B=/home/user/superbike_project/one_line/stage7/iteration_03
D=$B/phase3_camera/renders
P2=$B/phase2_footage/renders/ONE_LINE_P2_FOOTAGE_1080x1920.mp4
P3=$D/ONE_LINE_P3_CAMERA_1080x1920.mp4
F=/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf
L="drawtext=fontfile=$F:fontsize=20:fontcolor=0xE1063C:box=1:boxcolor=0xEEECE6@0.92:boxborderw=8:x=14:y=14:text"
T="drawtext=fontfile=$F:fontsize=18:fontcolor=0x141414:box=1:boxcolor=0xEEECE6@0.9:boxborderw=6:x=w-tw-14:y=h-th-14:text='%{pts\:hms}'"
# 1. the full film, side by side
ffmpeg -v error -y -i $P2 -i $P3 -filter_complex \
 "[0:v]scale=540:960,$L='PHASE 2'[a];[1:v]scale=540:960,$L='PHASE 3  CAMERA'[b];[a][b]hstack,$T[v]" \
 -map "[v]" -map 1:a -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k $D/COMPARE_P2_vs_P3_full.mp4
# 2. the changed sequences, side by side, each at full speed and at half speed (motion review)
mkdir -p $D/sequences
while read N A Z; do
  ffmpeg -nostdin -v error -y -ss $A -t $(echo "$Z - $A" | bc) -i $P2 -ss $A -t $(echo "$Z - $A" | bc) -i $P3 -filter_complex \
   "[0:v]scale=540:960,$L='PHASE 2'[a];[1:v]scale=540:960,$L='PHASE 3'[b];[a][b]hstack,$T,split[v1][v2];[v2]setpts=2*PTS[v2s];[v1][v2s]concat=n=2:v=1:a=0[v]" \
   -map "[v]" -an -c:v libx264 -crf 17 -preset slow -pix_fmt yuv420p $D/sequences/SEQ_${N}_P2_vs_P3_full_then_half_speed.mp4
done <<LIST
01_drop_fold 4.4 7.4
02_chase_visor 7.0 10.2
03_corridor 9.6 12.9
04_relief_whip 12.2 14.4
05_s6_s7_hero 17.0 22.2
LIST
ls -la $D $D/sequences
