#!/bin/bash
cd "$(dirname "$0")"
while pgrep -f local_chain.sh >/dev/null; do sleep 60; done
SAMPLES=16 ./chain.sh main 1681 1885
echo LOCAL2_DONE
