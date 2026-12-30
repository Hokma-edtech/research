#!/bin/sh
# Run "sh check.sh" in the project directory. Dependencies are listed in README.md.
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
make -C programs forest.so
for folder in . learned learned/monitoring learned/monitoring/adaptation relative-gate discovery representation programs dag language pilot anytime operations wide transport multimodel drift audits architecture passive certificates
do
    printf '\n%s\n' "$folder"
    (cd "$folder" && python -B -W error -m unittest)
done
