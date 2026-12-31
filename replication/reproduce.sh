#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
sha256sum -c locked.sha256
g++ -O3 -std=c++17 -fPIC -shared solve.cpp -o solver.so
python integrity.py >integrity.log
python prune.py replay >prune.log
python rational.py >rational.log
python independent.py >ind.log
python engineering.py >engineering.log
if [ -d jobs9 ];then mv jobs9 "$(mktemp -d ./previous.XXXXXXXX)/jobs9";fi
python trial.py final >trial.log
python stats9.py >stats9.log
python review.py >review.log
python implications.py >implications.log

