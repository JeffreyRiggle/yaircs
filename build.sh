#!/bin/bash
dtrace -h -s dtrace/probes.d -o probes.h
gcc -DMAC_OS_BUILD mac_irc.c irc.c -o yaircs