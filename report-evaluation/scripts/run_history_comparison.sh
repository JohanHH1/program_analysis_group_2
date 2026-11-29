#!/usr/bin/env bash
# Compare the first static analyzer and current domains on the same Arrays methods.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
baseline="$(mktemp -d)"
trap 'rm -rf "$baseline"' EXIT
git archive 8d5d79c solutions/static | tar -x -C "$baseline"
mkdir -p report-evaluation/results/array-scores
filter='jpamb\.cases\.Arrays\.'
python="$root/.jpamb-eval/bin/python"
jpamb="$root/.jpamb-eval/bin/jpamb"
PYTHONPATH="$baseline/solutions/static/src" "$jpamb" analyse -N 3 --timeout 5 --filter "$filter" -- "$python" -c 'from static import analyse; analyse()' > report-evaluation/results/array-scores/initial_arrays.txt 2>&1
for domain in sign interval list-only sign+list sign+interval interval+list sign+interval+list; do
    name="${domain//+/_}"
    JPAMB_DOMAIN="$domain" "$jpamb" analyse -N 3 --timeout 5 --filter "$filter" -- "$root/.jpamb-eval/bin/static-analysis" --no-boundary-tests > "report-evaluation/results/array-scores/current_arrays_${name}.txt" 2>&1
done
echo 'Results saved in report-evaluation/results/array-scores/*arrays*.txt'
