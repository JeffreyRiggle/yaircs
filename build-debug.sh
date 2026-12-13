#!/bin/bash
dtrace -h -s dtrace/probes.d -o probes.h
gcc -DMAC_OS_BUILD -g -O0 mac_irc.c irc.c -o yaircs