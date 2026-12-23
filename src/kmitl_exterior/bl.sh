#!/bin/bash
# Runs Blender with the arguments given, at most 2 at the same time on this computer (16 GB of memory), others wait for a slot.
# The whole model needs up to 6 GB with ink lines: run those one after the other, three at once made the computer swap.
B=${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}
D=${TMPDIR:-/tmp}/kmitl_blender_slots
mkdir -p "$D"
while :; do
  for i in 1 2; do
    if mkdir "$D/$i" 2>/dev/null; then
      echo $$ > "$D/$i/pid"
      trap 'rm -f "$D/'$i'/pid"; rmdir "$D/'$i'"' EXIT
      "$B" "$@"
      exit $?
    fi
    p=$(cat "$D/$i/pid" 2>/dev/null)
    if [ -n "$p" ] && ! kill -0 "$p" 2>/dev/null; then rm -f "$D/$i/pid"; rmdir "$D/$i" 2>/dev/null; fi   # its owner is gone
  done
  sleep 0.5
done
