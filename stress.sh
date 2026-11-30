#!/bin/bash
# usage: stress.sh <label> ; runs the two #816 onset tests 24 times, 8 at once, each in its own OUT dir
cd tests
fails=0
run() { OUT=/tmp/o$1 python -m unittest -k sample_accurate -k precedes_loop test_audio >/tmp/log$1 2>&1 || { echo "FAIL $1"; grep -h "AssertionError" /tmp/log$1 | head -2; }; }
export -f run
seq 1 24 | xargs -P 8 -I{} bash -c 'run {}' | tee /tmp/res
echo "$1: failures $(grep -c '^FAIL' /tmp/res)/24"
