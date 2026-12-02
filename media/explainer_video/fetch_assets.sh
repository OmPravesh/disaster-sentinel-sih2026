#!/bin/bash
# Downloads the CC0 assets the explainer video is built from into ./assets/ (git-ignored).
#   Quaternius Universal Base Characters + Universal Animation Library + Stylized Nature MegaKit  CC0
#   Kenney Nature Kit, Fantasy Town Kit, Car Kit                               CC0
#   Poly Haven night-sky HDRIs                                                  CC0
# Safe to re-run: files that already exist are skipped.
set -euo pipefail
cd "$(dirname "$0")"
A=assets
UA="Mozilla/5.0"
mkdir -p "$A/kenney" "$A/hdri"

# --- Quaternius packs: free [Standard] editions from quaternius.itch.io ------------------------
quat() {  # quat <itch slug> <dir>
  local out="$A/$2"
  [ -d "$out" ] && return 0
  echo "  quaternius $1"
  python3 itch_free_download.py "$1" "$A/_zip_$2" "[Standard]"
  mkdir -p "$out" && unzip -q "$A/_zip_$2"/*.zip -d "$out" && rm -rf "$A/_zip_$2"
}
quat universal-base-characters    quaternius_base_characters
quat universal-animation-library  quaternius_animation_library
quat stylized-nature-megakit      quaternius_nature

# --- Kenney kits (same flow as the site's "Continue without donating" link) -------------------
kenney() {  # kenney <slug>
  local out="$A/kenney/$1"
  [ -d "$out" ] && return 0
  echo "  kenney $1"
  local ck; ck=$(mktemp)
  curl -sf -c "$ck" -b "$ck" -A "$UA" "https://kenney.nl/assets/$1" -o /dev/null
  local id; id=$(printf 'assets/%s' "$1" | xxd -p | tr -d '\n')
  local url; url=$(curl -sf -c "$ck" -b "$ck" -A "$UA" -H "Referer: https://kenney.nl/assets/$1" \
        "https://kenney.nl/download-link/$id" | python3 -c 'import json,sys;print(json.load(sys.stdin)["url"])')
  curl -sfL -b "$ck" -A "$UA" "$url" -o "$out.zip"
  mkdir -p "$out" && unzip -q "$out.zip" -d "$out" && rm "$out.zip" "$ck"
}
kenney nature-kit
kenney fantasy-town-kit
kenney car-kit

# --- Poly Haven HDRIs ----------------------------------------------------------------------------
for n in qwantani_moonrise_puresky kloppenheim_02_puresky; do
  f="$A/hdri/${n}_2k.hdr"
  [ -s "$f" ] || { echo "  $f"; curl -sfL "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/${n}_2k.hdr" -o "$f"; }
done
# --- MakeHuman (MPFB add-on + CC0 system assets: skins, eyes, hair, clothes) -----------------------
mkdir -p "$A/makehuman" "$A/fonts"
if [ ! -d "$A/makehuman/mpfb" ]; then
  echo "  mpfb"
  curl -sfL "https://extensions.blender.org/download/sha256:c075b3e9b94b8e5556a5f03f4653602d02ea306de08126e8f55ed6dee28a2dad/add-on-mpfb-v2.0.18.zip" -o "$A/makehuman/mpfb.zip"
  unzip -q "$A/makehuman/mpfb.zip" -d "$A/makehuman/mpfb" && rm "$A/makehuman/mpfb.zip"
fi
if [ ! -d "$A/makehuman/system_assets" ]; then
  echo "  makehuman system assets (280 MB)"
  curl -sfL -A "$UA" "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip" -o "$A/makehuman/sys.zip"
  unzip -q "$A/makehuman/sys.zip" -d "$A/makehuman/system_assets" && rm "$A/makehuman/sys.zip"
fi
quat universal-animation-library-2 quaternius_animation_library_2

# --- fonts (OFL) for the retro HUD, as in the reference video -----------------------------------
for f in vt323/VT323-Regular.ttf pressstart2p/PressStart2P-Regular.ttf; do
  [ -s "$A/fonts/$(basename $f)" ] || curl -sfL "https://github.com/google/fonts/raw/main/ofl/$f" -o "$A/fonts/$(basename $f)"
done

# --- Microsoft Rocketbox avatars + motion-capture clips (MIT), sparse clone of what we use ---------
if [ ! -d "$A/rocketbox/Assets" ]; then
  echo "  rocketbox (~700 MB)"
  git clone -q --depth 1 --filter=blob:none --sparse https://github.com/microsoft/Microsoft-Rocketbox.git "$A/rocketbox"
  git -C "$A/rocketbox" sparse-checkout set --no-cone --stdin < rocketbox_paths.txt
fi

echo "assets ready in $(pwd)/$A"
