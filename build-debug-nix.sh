#!/bin/bash
dtrace -h -s dtrace/probes.d -o nix_probes.h
dtrace -G -s dtrace/probes.d -o nix_probes.o
gcc -g -O0 nix_irc.c irc.c nix_probes.o -o yaircs