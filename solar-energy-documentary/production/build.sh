#!/bin/bash
set -e
g++ -O3 -std=c++17 -march=native motion/cahaya.cpp -o /var/tmp/sun/cahaya.new -lcairo -lswscale -lavutil
mv /var/tmp/sun/cahaya.new /var/tmp/sun/cahaya
