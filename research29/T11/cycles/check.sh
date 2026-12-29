set -eu
cd "$(dirname "$0")/.."
python3 -B cycles/verify.py cycles/cert/*_36.sol
python3 -B cycles/joins.py
python3 -B cycles/checkedge.py cycles/cert/e*.sol
