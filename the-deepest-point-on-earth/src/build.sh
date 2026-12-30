#!/bin/bash
set -e
g++ -std=c++20 -O3 -march=native -ffast-math -Wno-narrowing -DWIDTH=${1:-960} src/main.cpp -o work/render$1 $(pkg-config --cflags --libs cairo freetype2 libswscale libavutil) -fno-math-errno
