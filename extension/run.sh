#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
(cd replication && g++ -O3 -std=c++17 -fPIC -shared solve.cpp -o solver.so)
for script in replay cross summarize diagnostic policy check compare validate info cuts limit field_score tables alternative check_final;do
    python "extension/$script.py" > "extension/$script.run.log"
done
(cd artwork && python figures.py)
python audit/check_tables.py
