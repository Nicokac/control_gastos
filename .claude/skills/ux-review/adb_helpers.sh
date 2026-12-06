# Ayudantes para manejar el emulador desde Git Bash. Uso: source .claude/skills/ux-review/adb_helpers.sh
# Las capturas quedan en $UX_OUT (por defecto, el scratchpad de la sesión o /tmp).

ADB="$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe"
UX_OUT="${UX_OUT:-${TMPDIR:-/tmp}/ux-review}"
mkdir -p "$UX_OUT"

# Git Bash convierte "/sdcard/..." en una ruta de Windows: MSYS_NO_PATHCONV=1 lo evita.
ux_shot() { MSYS_NO_PATHCONV=1 "$ADB" exec-out screencap -p > "$UX_OUT/$1.png"; echo "$UX_OUT/$1.png"; }

# Lista los textos y descripciones visibles con su centro (x y), para saber dónde tocar.
ux_ui() {
  MSYS_NO_PATHCONV=1 "$ADB" shell uiautomator dump /sdcard/ux.xml >/dev/null 2>&1
  MSYS_NO_PATHCONV=1 "$ADB" exec-out cat /sdcard/ux.xml | python -c "
import re, sys
x = sys.stdin.read()
for m in re.finditer(r'<node [^>]*?(?:text|content-desc)=\"([^\"]+)\"[^>]*?bounds=\"\[(\d+),(\d+)\]\[(\d+),(\d+)\]\"', x):
    t, a, b, c, d = m.groups()
    print(t.replace('&#10;', ' | ')[:70], (int(a) + int(c)) // 2, (int(b) + int(d)) // 2)
"
}

# Campos de texto (no tienen etiqueta en el dump): devuelve sus bounds.
ux_inputs() {
  MSYS_NO_PATHCONV=1 "$ADB" shell uiautomator dump /sdcard/ux.xml >/dev/null 2>&1
  MSYS_NO_PATHCONV=1 "$ADB" exec-out cat /sdcard/ux.xml | grep -o 'class="android.widget.EditText"[^>]*bounds="[^"]*"' | grep -o 'bounds="[^"]*"'
}

ux_tap() { "$ADB" shell input tap "$1" "$2"; sleep "${3:-1.5}"; }

# Tocar el campo y esperar antes de escribir: si no, se pierde la primera letra. Espacios como %s.
ux_type() { "$ADB" shell input tap "$1" "$2"; sleep 1.5; "$ADB" shell input text "$3"; sleep 0.5; }

ux_back() { "$ADB" shell input keyevent 4; sleep 1.5; }
ux_scroll_down() { "$ADB" shell input swipe 540 1900 540 700 600; sleep 1.5; }
ux_scroll_top() { "$ADB" shell input swipe 540 600 540 2100 300; "$ADB" shell input swipe 540 600 540 2100 300; sleep 1.5; }

# Letra agrandada (1.0 normal, 1.3 o 2.0 para probar) y modo oscuro.
ux_font_scale() { "$ADB" shell settings put system font_scale "$1"; sleep 2; }
ux_dark() { "$ADB" shell cmd uimode night "$1"; sleep 2; }   # yes / no

ux_launch() { "$ADB" shell am force-stop app.controlgastos; "$ADB" shell monkey -p app.controlgastos -c android.intent.category.LAUNCHER 1 >/dev/null 2>&1; sleep "${1:-8}"; }

# Al terminar: dejar el emulador como estaba.
ux_reset_device() { ux_font_scale 1.0; ux_dark no; }
