#!/bin/bash
PID=$(pgrep -x yaircs)

echo "timestamp,pid,cpu,threads,mem,pageins"
top -pid "$PID" -l 0 -s 1 -stats pid,cpu,threads,mem,pageins |
    awk -v pid="$PID" '
        $1 == pid {
            "date +%s" | getline ts;
            close("date +%s");

            printf "%d,%s,%s,%s,%s,%s\n",
                ts, $1, $2, $3, $4, $5;
            fflush();
        }
    '