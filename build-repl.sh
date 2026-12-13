#!/bin/bash
if [[ "$OSTYPE" == "darwin"* ]]; then
    dtrace -h -s dtrace/probes.d -o probes.h
    gcc -DMAC_OS_BUILD repl_irc.c irc.c -o repl
else 
    dtrace -h -s dtrace/probes.d -o nix_probes.h
    dtrace -G -s dtrace/probes.d -o nix_probes.o
    gcc repl_irc.c irc.c nix_probes.o -o repl
fi
