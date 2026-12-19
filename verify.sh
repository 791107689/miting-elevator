#!/usr/bin/env bash
# The archived verification programs rely on Python assertions.
set -euo pipefail
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unset PYTHONOPTIMIZE
case "${1:-quick}" in
  quick|witness|full) ;;
  *) echo 'Usage: bash verify.sh [quick|witness|full]' >&2; exit 2 ;;
esac
for snapshot in discrete computability; do
  (cd "$snapshot" && sha256sum --quiet -c SHA256SUMS)
done
python -B continuous/check.py
(
  cd computability
  python -B pos/verify.py
  python -B pos/tree_check.py
  python -B neg/check.py
  python -B method/single_check.py
  python -B method/spectra.py 6
)
echo 'Archive checks passed.'
if [[ ${1:-quick} == quick ]]; then exit 0; fi
ulimit -s 65536
cd computability/game
python -B -u witness.py
echo 'All 12 fixed tickets replayed.'
if [[ $1 == full ]]; then
  test -s proof_new_50_50.npz
  log=$(mktemp)
  trap 'rm -f "$log"' EXIT
  python -B -u verify.py new 50 50 | tee "$log"
  grep -Fxq 'independent exact best responses: OK 3000000000000 3000000000000 6000000000000' "$log"
  echo 'Restricted game value verified: 1/2.'
fi
