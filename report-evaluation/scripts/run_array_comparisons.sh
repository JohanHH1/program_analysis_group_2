#!/usr/bin/env bash
# Run the current domains on the 20 Arrays methods, with and without boundary tests.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
output="$root/report-evaluation/reruns/array-scores"
mkdir -p "$output"
for domain in sign interval list-only sign+list sign+interval interval+list sign+interval+list; do
    name="${domain//+/_}"
    for mode in static dynamic; do
        options=()
        if [[ "$mode" == static ]]; then options+=(--no-boundary-tests); fi
        echo "Running $domain ($mode)"
        JPAMB_DOMAIN="$domain" "$root/.jpamb-eval/bin/jpamb" analyse -N 3 --timeout 5 \
            --filter 'jpamb\.cases\.Arrays\.' -- "$root/.jpamb-eval/bin/static-analysis" \
            "${options[@]}" > "$output/${name}_${mode}.txt" 2>&1
    done
done
