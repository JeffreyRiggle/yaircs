#!/bin/bash
dtrace -h -s dtrace/probes.d -o probes.h
gcc mac_irc.c irc.c -o yaircs