#!/bin/bash
# preview.sh "options of preview.py" cameras [cameras ...]: every camera list (commas, no spaces) is one Blender, see preview.py
H=$(cd "$(dirname "$0")" && pwd)
o=$1; shift
for c in "$@"; do
  eval "bash \"$H/bl.sh\" -b --factory-startup --python-exit-code 1 -P \"$H/preview.py\" -- $o --cams $c" 2>&1 |
    grep -E "^RENDER|^MODEL|^NOTE|rror|  File|Warning|not found" | grep -v "RNA_float_set" &
done
wait
