# Revisión de UX — Sofía (carga diaria y apurada), web y app — 2026-12-06

**Plataformas:** app Android (emulador Pixel 8, APK de debug contra el servidor local) y web a 360 px (Chromium con emulación táctil y user agent de Android).
**Personas:** P2 Sofía, cuenta `demo`.
**Versión revisada:** web 1.41.4 (con el arreglo de la API) · Mobile 1.37.1+50 · base local `ux_settings` con `seed_demo.py`.
**Complementa a:** [2026-12-06-mobile-lucas-numeros.md](2026-12-06-mobile-lucas-numeros.md).

## Resumen

Sofía completa sus cuatro tareas en las dos plataformas. La carga rápida es lo mejor de la app: tres toques más el texto, la categoría sugerida por su regla y un aviso de confirmación. Lo que la frena está en los gastos fijos de la app: "Marcar pagado" está escondido en un menú de tres puntos y, en uno variable como la luz, se registra el monto del mes anterior sin poder cambiarlo. En ninguna de las dos plataformas puede ver cuánto lleva de cada límite hasta que lo supera; en la app al menos le llega una notificación al 80 %, en la web no tiene forma de enterarse.

## Toques por tarea

| Tarea | App | Web (360 px) |
|---|---|---|
| 1. Carga rápida "8500 verduleria debito" | 3 + texto (rayo, Cargar, Guardar) | 2 + texto (Cargar, Guardar) desde el inicio |
| 2. Corregir la categoría de un gasto | 4 si queda en el mismo grupo (gasto, categoría, opción, Guardar); 6 si cambia de grupo | 3 (Editar, tarjeta, Guardar) |
| 3. Ver si se pasa de un límite | 2 (campana, leer) solo si ya llegó al 80 %; en Categorías no se ve | No se puede |
| 4. Marcar pagado un gasto fijo | 5 (bajar, Ver todos, ⋮, Marcar pagado, Confirmar) | 2 desde la lista (Registrar pago, Registrar Gasto), con monto editable |

## Hallazgos

| # | Gravedad | Categoría | Dónde | Problema | Criterio |
|---|---|---|---|---|---|
| 1 | Media | usabilidad | App · Gastos fijos | "Marcar pagado" solo está en el menú ⋮; tocar la fila no hace nada | H6, H7 |
| 2 | Media | usabilidad | App · Gastos fijos | Un gasto fijo variable (Luz) se registra con el monto anterior sin poder cambiarlo | H3, H4 |
| 3 | Media | usabilidad | Web y app · Categorías | No se ve cuánto se lleva de cada límite hasta superarlo; en la web no hay aviso del 80 % | H1 |
| 4 | Baja | consistencia | App · Inicio | El balance negativo se escribe "$ -1.225.550"; la web usa "-$ 1.225.550" | H4 |

### 1. "Marcar pagado" escondido en el menú

- **Persona y tarea:** P2, tarea 4.
- **Pasos:** 1. Inicio → bajar hasta Gastos fijos → Ver todos. 2. Tocar "Alquiler · Pendiente".
- **Qué pasa:** no pasa nada. Hay que encontrar el ⋮ a la derecha y elegir "Marcar pagado", y después confirmar. Desde la tarjeta del inicio no se puede pagar.
- **Qué se esperaba:** que la acción principal de un gasto pendiente esté a la vista (como el botón "Registrar pago" de la web).
- **Evidencia:** ![](2026-12-06-sofia-web-y-app/01-app-marcar-pagado-en-menu.png)
- **Dónde está en el código:** `mobile/lib/features/recurring/screens/recurring_list_screen.dart`.

### 2. Pago de un gasto fijo variable sin poder cambiar el monto

- **Persona y tarea:** P2, tarea 4.
- **Pasos:** Gastos fijos → ⋮ de "Luz" → Marcar pagado.
- **Qué pasa:** "¿Registrar pago por $ 47.800?" con Cancelar o Confirmar. Si la factura de este mes es otra, hay que confirmar el monto viejo y después editar el gasto. En la web, "Registrar pago" abre el formulario de gasto con el monto precargado y editable.
- **Qué se esperaba:** poder corregir el monto al registrar el pago.
- **Evidencia:** ![](2026-12-06-sofia-web-y-app/02-app-pago-sin-editar-monto.png)
- **Dónde está en el código:** `mobile/lib/features/recurring/screens/recurring_list_screen.dart:212-230` (diálogo de confirmación cuando hay un monto anterior).

### 3. Los límites no se ven hasta superarlos

- **Persona y tarea:** P2, tarea 3.
- **Pasos:** 1. Categorías → Alimentación. 2. Buscar cuánto lleva de Café / Restó (límite $ 60.000) o Supermercado ($ 250.000).
- **Qué pasa:** en la app y en la web la lista no muestra el límite ni lo gastado; solo aparece un aviso cuando ya se pasó. En la app, la notificación "Café / Restó llegó al 80 % del límite" sirve, pero hay que ir a la campana. La web no tiene centro de notificaciones, así que ahí no hay forma de saberlo.
- **Qué se esperaba:** ver lo gastado contra el límite donde se configura (o en el inicio).
- **Evidencia:** ![](2026-12-06-sofia-web-y-app/03-app-categorias-sin-limite.png) ![](2026-12-06-sofia-web-y-app/04-web-categorias-sin-limite.png)
- **Dónde está en el código:** `mobile/lib/features/categories/screens/categories_screen.dart:429` (subtítulo solo si `is_over_alert_threshold`) y `templates/categories/category_list.html:86`.

### 4. Signo del balance negativo distinto a la web

- **Pasos:** cuenta `demo`, inicio de la app con el balance en negativo (desde 1.41.4 descuenta lo ahorrado).
- **Qué pasa:** "$ -1.225.550"; en la web, "-$ 1.225.550".
- **Evidencia:** ![](2026-12-06-sofia-web-y-app/05-app-carga-rapida-y-signo.png)
- **Dónde está en el código:** `mobile/lib/core/utils/formatters.dart:3-16`.

## Reconfirmado de la revisión anterior

- Al editar un gasto en la app y elegir un grupo vacío (por ejemplo, Educación) aparece el mismo error del hallazgo 2 de [la revisión de Lucas](2026-12-06-mobile-lucas-numeros.md). Elegir categoría en dos desplegables es lo que más toques suma en la app (tarea 2: 4 a 6 contra 3 en la web).
- El balance de la app ahora coincide con el de la web, pero sale negativo sin la aclaración que tiene la web: queda para la próxima versión de la app (`savings_deposits_total` ya viene en la API).

## Lo que funciona bien

- Carga rápida en las dos plataformas: entiende monto, descripción y medio de pago en cualquier orden, sugiere la categoría por regla y confirma con un aviso ("Gasto registrado: verduleria - $ 8.500,00").
- En la web, la carga rápida está arriba de todo en el inicio, sin buscarla.
- En la web, corregir la categoría con las tarjetas lleva 3 toques.
- En la web, "Registrar pago" de un gasto fijo abre el formulario con el monto editable.

## Recomendación de orden

1. **Hallazgos 1 y 2** (app): son la tarea diaria de quien tiene gastos fijos. Entran en la versión de la app que ya está planificada.
2. **Hallazgo 4** (app): cambio chico en el formateador, misma versión.
3. **Hallazgo 3** (web y app): necesita decidir dónde mostrar el progreso del límite; conviene diseñarlo antes de implementarlo.

## Fuera de alcance

- Centro de notificaciones en la web.
