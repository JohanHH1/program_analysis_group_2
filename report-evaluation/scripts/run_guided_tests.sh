#!/usr/bin/env bash
# Save the analyzer's predictions and generated inputs for the seven report cases.
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$root"
output="$root/report-evaluation/reruns/guided-tests"
mkdir -p "$output"
for method in safeExample unsafeExample varOutOfBounds getElementAtInputIndex getElementAtDoubledIndex safeIndexFromArray unsafeIndexFromArray; do
    echo "Running $method"
    JPAMB_DOMAIN=sign+interval+list "$root/.jpamb-eval/bin/static-analysis" \
        "jpamb.cases.Arrays.${method}:(I)I" > "$output/$method.txt" 2>&1
done
JPAMB_DOMAIN=sign+interval+list "$root/.jpamb-eval/bin/static-analysis" \
    'jpamb.cases.Arrays.getElement:([II)I' --array-length 5 > "$output/getElement.txt" 2>&1
