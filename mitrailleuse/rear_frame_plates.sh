#!/bin/sh
# Mitrailleuse rear frame v2 -> Bambu Studio projects. Manifest: plates/rear_frame.json (16 and 19).
#   sh mitrailleuse/rear_frame_plates.sh
set -e
cd "$(dirname "$0")/.."
exec python3 tools/make_plates.py rear_frame
