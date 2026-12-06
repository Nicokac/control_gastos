---
name: ux-review
description: Revisión de experiencia de usuario (UX/UI) de Control de Gastos en web y mobile. Recorre la app como personas definidas (recién llegado, apurado, con dólares, letra grande, iPhone), sobre una base local con datos de ejemplo, y produce un reporte en docs/ux_reviews/ con hallazgos verificados por gravedad, cada uno con captura y pasos para reproducirlo. Úsala cuando el usuario pida "revisar la UX", "buscar problemas de diseño", "auditoría de UI", "probar la app como un usuario", "qué mejorarías visualmente", o antes de una difusión o un lanzamiento. No propone funcionalidades nuevas ni arregla nada: solo reporta.
---

# Revisión de UX/UI — Control de Gastos

Recorrer la app como la usaría alguien real, encontrar lo que traba, confunde o se ve mal,
y dejarlo documentado con evidencia. El foco es la experiencia y la interfaz de lo que ya
existe. Las ideas de funciones nuevas quedan fuera del reporte.

Los usuarios simulados tienden a inventar problemas. Por eso esta skill exige que cada
hallazgo tenga captura, pasos para reproducirlo y un criterio de `checklist.md`. Lo que
no cumpla eso se descarta.

## Reglas

- **Nunca** usar la base de desarrollo (`db.sqlite3`) ni producción, ni credenciales
  reales (tampoco las de `docs/GOOGLE_PLAY_CONSOLE.md`). Solo `ux_settings.py` y las
  cuentas de `seed_demo.py`.
- **No arreglar nada** durante la revisión. Si algo parece un bug grave, se reporta y se
  sigue.
- **No proponer funcionalidades.** A lo sumo una línea en "Fuera de alcance".
- Comandos según `CLAUDE.md`: Git Bash o PowerShell, desde la raíz del proyecto.

## Paso 1 — Alcance

Confirmar con el usuario (o usar el valor por defecto si ya lo dijo):

- **Plataforma:** web, mobile o ambas.
- **Personas:** ver "Cómo elegir" en `personas.md`. Por defecto, P1 y P2.
- **Flujos:** por defecto, landing, inicio, carga de gasto (formulario y carga rápida),
  gastos, categorías, ahorros, gastos fijos, compartidos, notificaciones y configuración.

Una revisión completa de las 5 personas en web y mobile es larga: proponer dividirla en
partes si el usuario pide "todo".

## Paso 2 — Entorno aislado

Variables (Git Bash, desde la raíz):

```bash
SKILL=.claude/skills/ux-review
export PYTHONPATH="$(pwd)/$SKILL" DJANGO_SETTINGS_MODULE=ux_settings PYTHONIOENCODING=utf-8
```

Base nueva, migraciones y datos de ejemplo:

```bash
python -c "import os, tempfile; p = os.path.join(tempfile.gettempdir(), 'control_gastos_ux.sqlite3'); os.path.exists(p) and os.remove(p)"
python manage.py migrate -v0
python manage.py shell -c "exec(open('$SKILL/seed_demo.py', encoding='utf-8').read())"
```

Cuentas: `demo` (dos meses de uso) y `nuevo` (vacía), contraseña `DemoUx2026!`.

Servidor, en segundo plano y con las mismas variables:

```bash
python manage.py runserver 0.0.0.0:8001 --noreload
```

Con `--noreload` el servidor no ve cambios en plantillas: si se edita algo, reiniciarlo.

### Mobile (además)

1. Emulador: `"$LOCALAPPDATA/Android/Sdk/emulator/emulator.exe" -avd Pixel_8 -no-snapshot-load -no-boot-anim` en segundo plano; esperar `sys.boot_completed = 1`.
2. APK de debug apuntando al servidor local:
   ```bash
   cd mobile && flutter build apk --debug --dart-define=API_BASE_URL=http://10.0.2.2:8001/api/v1
   "$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe" install -r build/app/outputs/flutter-apk/app-debug.apk
   ```
3. `source $SKILL/adb_helpers.sh` y `export UX_OUT=<scratchpad>/ux-review`.
4. Huso horario del emulador en Argentina: `adb shell cmd alarm set-timezone America/Argentina/Buenos_Aires`.

Lecciones aprendidas con este emulador:
- No cambiar `wm size`: la pantalla deja de responder.
- Esperar después de tocar un campo antes de escribir (`ux_type` ya lo hace).
- El diálogo de novedades y el pedido de permiso de notificaciones aparecen al entrar:
  cerrarlos antes de empezar a evaluar (también son parte de la experiencia: anotarlos si
  molestan).

### Web

Playwright MCP contra `http://127.0.0.1:8001`. Antes de cada captura, ocultar la barra de
debug: `document.querySelectorAll('[id^="djDebug"]').forEach(e => e.remove())`.
Anchos: 360 (Android), 390 (iPhone), 768 y 1280. Guardar las capturas en
`.playwright-mcp/` (está en `.gitignore`).

## Paso 3 — Recorrido por persona

Para cada persona elegida, en orden:

1. Leer su contexto y tareas en `personas.md`.
2. Hacer cada tarea **como esa persona**: buscar en pantalla, no ir directo a la URL o
   al botón que se conoce por el código.
3. Mientras recorre, anotar en un borrador:
   - dónde dudó o tuvo que buscar,
   - cuántos toques o clics llevó,
   - qué texto no entendería,
   - qué se ve roto, cortado o desalineado,
   - qué número, moneda o fecha no cierra.
4. Captura de cada pantalla relevante y de cada problema.
5. Si la persona tiene condiciones especiales (P4: letra grande, modo oscuro), aplicarlas
   antes (`ux_font_scale 1.3`, `ux_dark yes`; en web, zoom y `prefers-color-scheme`) y
   volver a lo normal al terminar (`ux_reset_device`).

Además, en web, medir en cada pantalla:
`document.documentElement.scrollWidth - document.documentElement.clientWidth` (debe ser 0,
regla R3).

## Paso 4 — Verificación

Para cada anotación del borrador:

1. **Reproducir** con los pasos escritos. Si no se repite, descartar.
2. **Atar a un criterio** de `checklist.md` (H, A o R). Si no hay ninguno, es opinión:
   descartar o mover a "Observaciones menores" solo si es muy concreta.
3. **Buscar la causa** en el código cuando sea rápido (plantilla, widget, formateador),
   para que el reporte diga dónde está. No proponer el arreglo en detalle.
4. **Asignar gravedad y categoría** con las tablas de `checklist.md`.
5. **Revisar duplicados**: el mismo problema en varias pantallas es un solo hallazgo con
   varias ubicaciones.

## Paso 5 — Reporte

Archivo `docs/ux_reviews/AAAA-MM-DD-<alcance>.md` y capturas de los hallazgos en
`docs/ux_reviews/AAAA-MM-DD-<alcance>/` (solo las de hallazgos, recortadas si hace falta,
para que el repo no crezca de más).

```markdown
# Revisión de UX — <alcance> — AAAA-MM-DD

**Plataformas:** web (anchos) / mobile (dispositivo, versión de la app)
**Personas:** P1, P2...
**Versión revisada:** web X.Y.Z · Mobile A.B.C+N

## Resumen

3 a 5 líneas: qué tan bien se completan las tareas, los problemas más importantes.

## Hallazgos

| # | Gravedad | Categoría | Dónde | Problema | Criterio |
|---|---|---|---|---|---|
| 1 | Alta | usabilidad | Mobile · Ahorros | ... | H4, R1 |

### 1. Título corto

- **Persona y tarea:** P3, tarea 2.
- **Pasos:** 1. ... 2. ...
- **Qué pasa:** ...
- **Qué se esperaba:** ...
- **Evidencia:** ![](AAAA-MM-DD-<alcance>/01-....png)
- **Dónde está en el código:** `ruta/archivo:línea` (si se encontró).

## Lo que funciona bien

Lista corta: sirve para no romperlo al arreglar lo demás.

## Recomendación de orden

Qué arreglar primero y por qué (gravedad, cantidad de usuarios afectados, esfuerzo).

## Fuera de alcance

Ideas de funcionalidades que surgieron, una línea cada una, sin desarrollar.
```

## Paso 6 — Cierre

1. Apagar el servidor y, si se usó, dejar el emulador como estaba (`ux_reset_device`,
   huso horario original).
2. Mostrar al usuario el resumen y la tabla de hallazgos, con el link al reporte.
3. Preguntar qué hallazgos quiere arreglar. Los arreglos siguen el flujo normal del
   proyecto (plan, tests, versión, `sync-docs`).
4. No commitear: dar el mensaje de commit del reporte, con los archivos a agregar.
