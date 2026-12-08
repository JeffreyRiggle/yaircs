#!/bin/bash
trap 'kill $(jobs -p) 2>/dev/null' EXIT

sudo dtrace -p $(pgrep -n yaircs) -s dtrace/full-track.d > perf-dtrace.txt &
./track-performance.sh > perf.csv &
wait