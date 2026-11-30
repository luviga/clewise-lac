#!/usr/bin/env bash
# Step 3: Tech_Adoption class shares of the five models with a Tech_Adoption sheet (ta_dump.py), one after the other.
# Usage: bash run_dumps.sh <out folder>
set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
OUT="$1"
mkdir -p "$OUT"
PY="$(py -I -c "import json,sys; print(json.load(open(sys.argv[1]))['anaconda'])" "$HERE/machine.json")"
for spec in "CR_ENERGY CostaRica/CR_ENERGY/t1_confection B1_Base_Scenarios_Adj_Parallel_CostaRica.py" \
            "RD_ENERGY DominicanRepublic/RD_ENERGY B1_Base_Scenarios_Adj_Parallel_DominicanRepublic.py" \
            "GUA_ENERGY Guatemala/GUA_ENERGY B1_Base_Scenarios_Adj_Parallel_Guatemala.py" \
            "HON_ENERGY Honduras/HON_ENERGY B1_Base_Scenarios_Adj_Parallel_Honduras.py" \
            "JAM_TRANSPORT Jamaica/JAM_TRANSPORT B1_Base_Scenarios_Adj_Parallel.py"; do
  set -- $spec
  py -I "$HERE/ta_dump.py" "$2" "$3" "$OUT/$1.jsonl"
done
