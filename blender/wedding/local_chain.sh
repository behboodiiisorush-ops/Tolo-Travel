#!/bin/bash
cd "$(dirname "$0")"
SAMPLES=16 ./chain.sh mahsa 529 625
SAMPLES=16 ./chain.sh arin 457 553
SAMPLES=16 ./chain.sh kian 601 697
echo LOCAL_ALL_DONE
