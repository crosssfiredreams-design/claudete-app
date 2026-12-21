#!/bin/bash
# MODELO para Mac. Troque: NOME_ZIP, PASTA_PROJ, COMP, PASTA_SAIDA, NOME_VIDEO. Fica ao lado do zip e é aberto pelo Finder.
set -e
SRC="$(cd "$(dirname "$0")" && pwd)"
ZIP="$SRC/NOME_ZIP.zip"
PROJ="$HOME/PASTA_PROJ"
OUTDIR="$HOME/Downloads/PASTA_SAIDA"
LOG="$SRC/render-NOME_ZIP.log"
exec > >(tee "$LOG") 2>&1
echo "== NOME_VIDEO: $(date)"
mkdir -p "$PROJ"; rm -rf "$PROJ/src" "$PROJ/public" "$PROJ/audio"
ditto -x -k "$ZIP" "$PROJ"; cd "$PROJ"
if ! command -v node >/dev/null 2>&1; then
  if [ ! -x "$PROJ/.node/bin/node" ]; then
    ARCH=$(uname -m); [ "$ARCH" = "arm64" ] && NA=darwin-arm64 || NA=darwin-x64; V=v22.12.0
    curl -fsSL "https://nodejs.org/dist/$V/node-$V-$NA.tar.gz" -o /tmp/node.tgz
    mkdir -p "$PROJ/.node" && tar -xzf /tmp/node.tgz -C "$PROJ/.node" --strip-components=1
  fi
  export PATH="$PROJ/.node/bin:$PATH"
fi
npm install --no-audit --no-fund
export TMPDIR="$PROJ/.tmp"; mkdir -p "$TMPDIR"
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"; BX=(); [ -x "$CHROME" ] && BX=(--browser-executable="$CHROME")
mkdir -p out
npx remotion render src/index.ts COMP out/video_mudo.mp4 --codec h264 --crf 16 --scale 1.3333333333333333 --gl=angle "${BX[@]}"
mkdir -p "$OUTDIR"
npx remotion ffmpeg -y -i out/video_mudo.mp4 -i audio/mix.m4a -map 0:v:0 -map 1:a:0 -c:v copy -c:a copy -shortest "$OUTDIR/NOME_VIDEO.mp4"
rm -rf "$TMPDIR"
echo "== PRONTO: $OUTDIR/NOME_VIDEO.mp4 ($(date))"
open -R "$OUTDIR/NOME_VIDEO.mp4"
