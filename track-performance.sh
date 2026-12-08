#!/bin/bash
PID=$(pgrep -x yaircs)

echo "timestamp,pid,cpu,threads,mem,pageins"
if [[ "$OSTYPE" == "darwin"* ]]; then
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
else
    LC_ALL=C S_COLORS=never \
        pidstat -H -h -u -r -v -p "$PID" 1 |
        mawk -W interactive -v pid="$PID" '
            $3 == pid {
                printf "%s,%s,%s,%s,%sK,%s\n",
                    $1, $3, $8, $15, $13, $11;
            }
        '
fi