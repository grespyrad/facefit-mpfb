#!/usr/bin/env bash
# Explicit bootstrap only. Runtime does not fetch models.
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
mkdir -p models testdata

fetch_checked() {
    local uri=$1 dest=$2 digest=$3
    curl -q --proto '=https' --proto-redir '=https' -fsSL -o "$tmp/asset" "$uri"
    python3 -I - "$tmp/asset" "$digest" <<'PY'
from pathlib import Path
import hashlib, sys
if hashlib.sha256(Path(sys.argv[1]).read_bytes()).hexdigest() != sys.argv[2]:
    raise SystemExit("Unexpected model SHA-256. Existing asset was preserved.")
PY
    mv "$tmp/asset" "$dest"
}

fetch_checked "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/1/face_landmarker.task" \
    testdata/face_landmarker.task 64184e229b263107bc2b804c6625db1341ff2bb731874b0bcc2fe6544e0bc9ff
fetch_checked "https://github.com/facefusion/facefusion-assets/releases/download/models-3.0.0/bisenet_resnet_34.onnx" \
    models/bisenet_resnet_34.onnx 4a0b8c958a3c938913bd06a8365dbb3c8761afba6ecbf0d14b3b1f77eb230c96

# Keep assets in this checkout unless the user selects an MPFB data directory.
MPFB_DATA=${MPFB_DATA:-"$PWD/models"}
rev=a8bc2d54ff0ac92e78ff71431b1023eda42bf482
git init -q "$tmp/mh"
git -C "$tmp/mh" remote add origin https://github.com/makehumancommunity/makehuman.git
git -C "$tmp/mh" fetch -q --depth=1 --filter=blob:none origin "$rev"
git -C "$tmp/mh" checkout -q FETCH_HEAD -- makehuman/data/eyes
mkdir -p "$MPFB_DATA/eyes"
cp -R "$tmp/mh/makehuman/data/eyes/." "$MPFB_DATA/eyes/"
echo "Eye assets installed in $MPFB_DATA/eyes"
