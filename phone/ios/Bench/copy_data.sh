#!/bin/sh
# Xcode build phase: the models and the Mac's references into the app's data/, from the main checkout's data/
# (TRANSCRIPTOR_DATA; a worktree passes it on xcodebuild's command line). Made by phone/ios/mac_bench.py
# --write-ref (data/phone/ref/), the piano model's ONNX export (piano_engine.CoreMLModel) and the Pixel session's
# exports of BTC and Beat This! (data/phone/).
set -e
D="${TRANSCRIPTOR_DATA}"
O="${TARGET_BUILD_DIR}/${UNLOCALIZED_RESOURCES_FOLDER_PATH}/data"
mkdir -p "$O"
rsync -a "$D/note_F1=0.9677_pedal_F1=0.9186.notes-32000.onnx" "$O/piano_notes.onnx"
rsync -a "$D/phone/btc_large.onnx" "$D/phone/beat_this_final0.onnx" "$O/"
rsync -a "$D/phone/ref/" "$O/"
# The native Core ML packages (phone/ios/to_coreml.py), compiled here as the app loads them. The piano's plain
# float16 package is left out: its audio front end overflows in float16 (the "-mixed" one keeps it in float32).
mkdir -p "$O/coreml"
for p in "$D"/phone/coreml/*.mlpackage; do
  [ -d "$p" ] || continue
  n=$(basename "$p" .mlpackage)
  [ "$n" = piano_notes ] && continue
  [ -d "$O/coreml/$n.mlmodelc" ] && [ "$O/coreml/$n.mlmodelc" -nt "$p" ] && continue
  xcrun coremlcompiler compile "$p" "$O/coreml/" > /dev/null
done
# Beat This! in pieces (to_coreml.py --pieces), for the app's --diag piece:<name>
mkdir -p "$O/coreml/pieces"
for p in "$D"/phone/coreml/pieces/*.mlpackage; do
  [ -d "$p" ] || continue
  n=$(basename "$p" .mlpackage)
  [ -d "$O/coreml/pieces/$n.mlmodelc" ] && [ "$O/coreml/pieces/$n.mlmodelc" -nt "$p" ] && continue
  xcrun coremlcompiler compile "$p" "$O/coreml/pieces/" > /dev/null
done
