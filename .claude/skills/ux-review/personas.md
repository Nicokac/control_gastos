# Personas

Pensadas para quienes usan o van a usar Control de Gastos: personas en Argentina, en su
mayoría desde Android, que llegan por la landing, por Play o por una recomendación. Cada
persona trae un contexto y tareas concretas. Al recorrer, actuar como ella: no usar lo que
se sabe del código para "adivinar" dónde está algo.

Una persona solo puede reportar lo que vio y le pasó en la pantalla. Nada de suponer cómo
se sentiría alguien sin haberlo comprobado en el recorrido.

---

## P1 — Lucas, recién llegado

- **Contexto:** vio un posteo en una comunidad, entra por primera vez. Nunca usó una app
  de gastos. Cuenta `nuevo`, sin datos.
- **Plataforma:** web en el celular (360 px) y, si aplica, la app recién instalada.
- **Tareas:**
  1. Desde la landing, entender qué hace la app y cómo empezar.
  2. Iniciar sesión y entender qué ve en una cuenta vacía.
  3. Cargar su primer gasto sin ayuda.
  4. Encontrar dónde ver cuánto gastó en el mes.
- **Mira especialmente:** estados vacíos, primer uso, textos que suponen conocimiento
  previo, botones que no dicen qué hacen.

## P2 — Sofía, carga todos los días y está apurada

- **Contexto:** usa la app hace dos meses, carga gastos parada en la fila del súper.
  Cuenta `demo`.
- **Plataforma:** mobile (o web a 360 px si la revisión es solo web).
- **Tareas:**
  1. Cargar un gasto con la carga rápida ("8500 verduleria debito").
  2. Corregir la categoría de un gasto mal cargado.
  3. Ver si se está pasando del límite de alguna categoría.
  4. Marcar como pagado un gasto fijo.
- **Mira especialmente:** cantidad de toques, confirmaciones, qué tan rápido entiende el
  resultado, mensajes después de guardar.

## P3 — Martín, maneja pesos y dólares

- **Contexto:** cobra parte en dólares y ahorra en dólares. Cuenta `demo`.
- **Plataforma:** web de escritorio y mobile.
- **Tareas:**
  1. Cargar un ingreso en USD y ver cómo impacta en el balance.
  2. Revisar la meta "Notebook nueva" (en USD) y hacer un depósito.
  3. Entender en qué moneda está cada monto que ve.
- **Mira especialmente:** símbolos de moneda, conversiones sin explicar, decimales,
  formatos de número distintos entre pantallas.

## P4 — Elena, letra grande y modo oscuro

- **Contexto:** 62 años, usa el celular con la letra agrandada y el modo oscuro.
  Cuenta `demo`.
- **Plataforma:** mobile con `font_scale 1.3` y modo oscuro; web con zoom al 200 % y tema
  oscuro.
- **Tareas:** las tareas 1 y 3 de P2, y recorrer inicio, gastos y ahorros.
- **Mira especialmente:** texto cortado o encimado, contraste, botones chicos, cosas que
  desaparecen o se desbordan.

## P5 — Caro, usa iPhone

- **Contexto:** no hay app para iPhone, así que usa la web desde Safari en el celular.
  Cuenta `demo`.
- **Plataforma:** web a 390 px (simular con Playwright).
- **Tareas:**
  1. Desde la landing, entender que puede usarla sin la app de Android.
  2. Cargar un gasto compartido con Martín.
  3. Ver el resumen del mes.
- **Mira especialmente:** avisos de "bajá la app" que no le sirven, menús que no se
  pueden abrir, tablas anchas, formularios incómodos en pantalla chica.

---

## Cómo elegir

- Revisión rápida: P1 y P2.
- Antes de difundir o publicar: P1, P2 y P5.
- Después de cambios visuales grandes: P4.
- Cambios en montos o monedas: P3.
