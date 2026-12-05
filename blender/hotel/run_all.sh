#!/bin/bash
# rebuild the opening, then render every part
cd "$(dirname "$0")"
PARTS=hook ./build_all.sh
./chain.sh
