#!/usr/bin/env bash
set -uo pipefail

root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$root"

venv="$root/solutions/static/.venv/bin"
if [[ ! -x "$venv/jpamb" || ! -x "$venv/static-analysis" ]]; then
  echo "Static environment missing. Run: uv sync --directory solutions/static" >&2
  exit 1
fi
export PATH="$venv:$PATH"
export PYTHONDONTWRITEBYTECODE=1

log_dir="$(mktemp -d "$root/domain-comparison-logs.XXXXXXXX")"
wrapper="$log_dir/static_without_dynamic.py"
cat > "$wrapper" <<'PY'
#!/usr/bin/env python3
import static

# Keep static analysis and candidate generation, but skip concrete executions.
static.run_boundary_tests = lambda *args, **kwargs: []
static.analyse()
PY
chmod +x "$wrapper"

results="$root/results.md"
domains=(sign interval list-only sign+list sign+interval interval+list sign+interval+list)
printf '\n# Domain comparison — %s\n\n' "$(date -u '+%Y-%m-%d %H:%M UTC')" >> "$results"
printf 'Three iterations per configuration. `list-only` uses list tracking without sign or interval; the list heap itself represents array values using intervals. Without dynamic skips concrete boundary execution. Full output: `%s`.\n\n' "$(basename "$log_dir")" >> "$results"

failed=0
for domain in "${domains[@]}"; do
  for mode in without-dynamic with-dynamic; do
    label="${domain//+/_}-$mode"
    if [[ "$mode" == with-dynamic ]]; then
      program="$venv/static-analysis"
    else
      program="$wrapper"
    fi
    echo "Running $domain ($mode)..."
    status=0
    JPAMB_DOMAIN="$domain" "$venv/jpamb" analyse -N 3 --timeout 5 \
      --report "$log_dir/$label.sexp" "$program" > "$log_dir/$label.log" 2>&1 || status=$?
    # Strip terminal colors; retain the actual JPAMB totals block.
    totals="$(sed $'s/\033\\[[0-9;]*m//g' "$log_dir/$label.log" | awk '
      /^Totals[[:space:]]*$/ {capture=1; count=0}
      capture && count++ < 3 {print}
      capture && count == 3 {exit}
    ')"
    printf '## %s — %s\n\n' "$domain" "$mode" >> "$results"
    if [[ "$status" -eq 0 && "$totals" == *"Time (rel)"* && "$totals" == *"Total "* ]]; then
      printf '```text\n%s\n```\n\n' "$totals" >> "$results"
    else
      printf 'Run failed or produced no totals (exit %s). See `%s/%s.log`.\n\n' "$status" "$(basename "$log_dir")" "$label" >> "$results"
      echo "Failed: $domain ($mode), exit $status" >&2
      failed=1
    fi
  done
done

echo "Appended results to $results"
echo "Full logs and reports: $log_dir"
exit "$failed"
