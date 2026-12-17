#!/bin/bash
# Comparisons 2C vs Phase 2 (same timeline; only the source media differ).  Run after the P2 film is encoded.
set -e
D=/home/user/superbike_project/one_line/stage7/iteration_03/phase2_footage/renders
C2=/home/user/superbike_project/one_line/stage7/iteration_02c_precision/renders/ONE_LINE_2C_1080x1920.mp4
P2=$D/ONE_LINE_P2_FOOTAGE_1080x1920.mp4
F=/home/user/superbike_project/graphics/fonts/IBMPlexMono-Medium.ttf
L="drawtext=fontfile=$F:fontsize=20:fontcolor=0xE1063C:box=1:boxcolor=0xEEECE6@0.92:boxborderw=8:x=14:y=14:text"
T="drawtext=fontfile=$F:fontsize=18:fontcolor=0x141414:box=1:boxcolor=0xEEECE6@0.9:boxborderw=6:x=w-tw-14:y=h-th-14:text='%{pts\:hms}'"
# 1. whole frames, side by side
ffmpeg -v error -y -i $C2 -i $P2 -filter_complex \
 "[0:v]scale=540:960,$L='2C  640x268 SOURCE'[a];[1:v]scale=540:960,$L='PHASE 2  1920x804 SOURCE'[b];[a][b]hstack,$T[v]" \
 -map "[v]" -map 1:a -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k $D/COMPARE_2C_vs_P2_full.mp4
# 2. 1:1 detail: the central 540x960 of each film at native pixels, side by side
ffmpeg -v error -y -i $C2 -i $P2 -filter_complex \
 "[0:v]crop=540:960:270:480,$L='2C  1-1 CENTRE CROP'[a];[1:v]crop=540:960:270:480,$L='PHASE 2  1-1 CENTRE CROP'[b];[a][b]hstack,$T[v]" \
 -map "[v]" -map 1:a -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -c:a aac -b:a 256k $D/COMPARE_2C_vs_P2_detail_1to1.mp4
ls -la $D
