#!/usr/bin/env bash
set -euo pipefail

ORIGEN="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BASE="$HOME/.local/share/makcam"
BIN="$HOME/.local/bin/makcam"
ACCESO="$HOME/.local/share/applications/makcam.desktop"
ICONOS="$HOME/.local/share/icons/hicolor"

mkdir -p "$BASE/assets" "$BASE/locales" "$(dirname "$BIN")" "$(dirname "$ACCESO")" "$ICONOS/48x48/apps" "$ICONOS/256x256/apps"

for archivo in makcam.py paginas.py camara.py i18n.py style.css; do
    cp "$ORIGEN/$archivo" "$BASE/$archivo"
done

if [ -f "$ORIGEN/locales/en.json" ]; then
    cp "$ORIGEN/locales/en.json" "$BASE/locales/en.json"
fi

if [ -f "$ORIGEN/assets/makcam.svg" ]; then
    cp "$ORIGEN/assets/makcam.svg" "$BASE/assets/makcam.svg"
fi

printf '#!/usr/bin/env bash\nexec python3 "%s/makcam.py" "$@"\n' "$BASE" > "$BIN"
chmod +x "$BIN"

sed "s|Exec=.*|Exec=$BIN|" "$ORIGEN/makcam.desktop" > "$ACCESO"

for tam in 48 256; do
    origen="$ORIGEN/assets/icons/hicolor/${tam}x${tam}/apps/makcam.png"
    if [ -f "$origen" ]; then
        cp "$origen" "$ICONOS/${tam}x${tam}/apps/makcam.png"
    fi
done

gtk-update-icon-cache -f -t "$ICONOS" 2>/dev/null || true
update-desktop-database "$HOME/.local/share/applications" 2>/dev/null || true

echo "MakCam instalada. Buscala en el menu de apps."
