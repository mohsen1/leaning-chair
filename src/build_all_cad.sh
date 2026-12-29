#!/usr/bin/env bash
# Rebuilds CAD (parts, test pieces TP1 to TP8, the other seat version in cad/options and cnc/options), CNC tables, DXF, drawings, jigs, BOM,
# documents and the US shop brief from src/chair_params.py and src/chair_cad.py. Every step checks its own files and stops the build on an error:
#   export_cad   STEP files read back, no clash between any two parts (both seat versions), sample joints go together
#   cnc_tables   every part, test piece and the seat option rebuilt from the table text and compared with the CAD solid
#   drawings_dxf DXF files read back      drawings  overlap check of all sheets      jigs  fit with the chair, dummy tenons can be pulled under the clamp
# Seat versions: chair_params.SEAT_FORM = 'wedge' (main files) or 'even'. The version that is not chosen there is written as the option.
# The sample joint limits in docs/testing/prototype_protocol.md, docs/manufacturing/receiving_check.md and shop_brief.* are read from fea/summary.json:
# run this again when that file changes, or only: bash src/build_all_cad.sh drawings_docs shop_brief
# Usage: bash src/build_all_cad.sh [step ...]      no argument = all steps, in this order: export_cad cnc_tables drawings_dxf drawings jigs bom drawings_docs shop_brief
# Python with cadquery, ezdxf, reportlab, openpyxl and shapely must be active (or set PY=/path/to/python)
set -euo pipefail
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS="${OMP_NUM_THREADS:-2}" MKL_NUM_THREADS="${MKL_NUM_THREADS:-2}" OPENBLAS_NUM_THREADS="${OPENBLAS_NUM_THREADS:-2}"
if [ -z "${PY:-}" ]; then if python -c 'import cadquery' 2>/dev/null; then PY=python; elif [ -x /opt/venv/bin/python ]; then PY=/opt/venv/bin/python; else echo "Python with cadquery not found"; exit 1; fi; fi
ALL="export_cad cnc_tables drawings_dxf drawings jigs bom drawings_docs shop_brief"; STEPS="${*:-$ALL}"
for s in $STEPS; do case " $ALL " in *" $s "*) ;; *) echo "Unknown step: $s. Steps: $ALL"; exit 1;; esac; done
L=$(mktemp -d); trap 'rm -rf "$L"' EXIT; t0=$(date +%s)
for s in $STEPS; do
  echo "== $s"; "$PY" "src/$s.py" > "$L/$s.log" 2>&1 || { tail -30 "$L/$s.log"; echo "FAILED: $s"; exit 1; }
  tail -4 "$L/$s.log"
  if [ "$s" = drawings ] || [ "$s" = jigs ]; then if grep -E 'layout check:' "$L/$s.log" | grep -vqE 'check:? 0 overlaps'; then cat "$L/$s.log" | tail -20; echo "FAILED: text or lines overlap on a sheet"; exit 1; fi; fi
done
echo "Done: $STEPS, in $(( $(date +%s) - t0 )) s"
