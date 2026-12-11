#!/bin/bash
set -e
CFLAGS=$(pkg-config --cflags dtrace_sdt)
dtrace -h -s dtrace/probes.d -o nix_probes.h
gcc $CFLAGS -g -O0 -c nix_irc.c irc.c
dtrace -G -s dtrace/probes.d nix_irc.o irc.o -o nix_probes.o
gcc nix_irc.o irc.o nix_probes.o -o yaircs