# Revisión de UX — app Android, Lucas y números del inicio — 2026-12-06

**Plataformas:** mobile, emulador Pixel 8 (1080 × 2400, Android en inglés), APK de debug contra el servidor local.
**Personas:** P1 Lucas (recién llegado, cuenta `nuevo`). P5 Caro usa iPhone y no tiene app: en su lugar, con la cuenta `demo`, se repitieron las tareas de números que en la web tenían problemas (ahorro con metas en USD, balance contra proyección, comparación con el mes anterior, gasto compartido).
**Versión revisada:** Mobile 1.37.1+50 · API de la web 1.41.3 · base local `ux_settings` con `seed_demo.py`.
**Complementa a:** [2026-12-06-web-lucas-caro.md](2026-12-06-web-lucas-caro.md) y su [iteración 2](2026-12-06-web-lucas-caro-iteracion-2.md).

## Resumen

Lucas carga su primer gasto, pero solo después de elegir un grupo sin subcategorías y chocar con un error en rojo: en una cuenta nueva, 9 de los 10 grupos están vacíos y el único que funciona es "Sin clasificar → Varios". El problema más grave está en los números: para la misma cuenta y el mismo mes, la app muestra un balance de $ 1.372.200 y la web de $ -1.217.050, porque la API no descuenta lo depositado en metas, como sí hace la web desde 1.41.3. Al entrar por primera vez se encima el pedido de permiso de notificaciones con las novedades de la versión. Las metas en dólares se ven bien (cada una con su moneda, sin totales mezclados) y el formulario de gasto compartido es igual al de gasto.

## Hallazgos

| # | Gravedad | Categoría | Dónde | Problema | Criterio |
|---|---|---|---|---|---|
| 1 | Alta | bug | Mobile · Inicio | Balance y proyección distintos a los de la web para la misma cuenta y mes: la API no descuenta lo ahorrado en metas | H4, R1 |
| 2 | Alta | usabilidad | Mobile · Nuevo gasto (cuenta nueva) | 9 de 10 grupos de categoría están vacíos; al elegir uno aparece un error en rojo que manda a otra pantalla | H9, H10 |
| 3 | Media | usabilidad | Mobile · Primer ingreso | Pedido de permiso de notificaciones y "Novedades v1.37.1" aparecen juntos en una cuenta recién instalada | H8, H10 |
| 4 | Media | bug visual | Mobile · Inicio | "Comprometido —" queda sin el nombre del mes | H1 |
| 5 | Baja | bug visual | Mobile · Inicio | Tarjeta del sobrante: el texto se corta después del monto y el botón "Destinar a una meta" se parte en dos líneas | H8 |
| 6 | Baja | consistencia | Mobile · Gastos, Ingresos, Compartidos | Las fechas de las listas se muestran como 2026-12-06; el resto de la app usa 06/12 o 06/12/2026 | H4 |
| 7 | Baja | textos | Mobile · Inicio | En la proyección, el monto de la derecha ($ 325.067) no dice qué es | H2 |
| 8 | Baja | textos | Mobile · Inicio | "1 pagados" | H2 |
| 9 | Baja | consistencia | Mobile · Nuevo gasto | La moneda dice "Peso Argentino"; la web usa "ARS" desde 1.41.3 | H4 |

### 1. Balance y proyección distintos a los de la web

- **Persona y tarea:** cuenta `demo`, revisar cuánto le queda en el mes.
- **Pasos:** 1. Entrar con `demo` en la app. 2. Entrar con `demo` en la web. 3. Comparar el inicio de Diciembre 2026.
- **Qué pasa:** la app muestra Balance $ 1.372.200 (ingresos − gastos) y Proyección $ 325.067. La web muestra $ -1.217.050 y $ -2.264.183, porque descuenta los $ 2.589.250 depositados en metas este mes (los dólares a la cotización oficial). La sugerencia "Te sobraron $ 597.350 en noviembre" sí descuenta lo ahorrado (usa `get_period_balance`), así que dentro de la misma pantalla de la app conviven dos criterios.
- **Qué se esperaba:** el mismo balance en las dos plataformas.
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/03-inicio-balance-y-sobrante.png)
- **Dónde está en el código:** `apps/api/v1/views/dashboard.py:46` (`balance = total_income - total_expenses`) y `:137-138` (proyección sin descontar ahorro). En la web, `apps/reports/views.py` usa `deposits_in_ars`.

### 2. Grupos de categoría vacíos en una cuenta nueva

- **Persona y tarea:** P1, tarea 3 (cargar su primer gasto sin ayuda).
- **Pasos:** 1. Cuenta `nuevo`. 2. Inicio → Gastos → Nuevo gasto. 3. Monto 1250000. 4. Grupo de categoría → Alimentación.
- **Qué pasa:** "Este grupo todavía no tiene subcategorías. Creá una desde Categorías para poder usarla acá." en rojo, sin botón para hacerlo. Lo mismo con Educación, Entretenimiento, Otros gastos, Ropa, Salud, Servicios, Transporte y Vivienda. Solo "Sin clasificar" tiene una subcategoría ("Varios"), y hay que elegirla en un segundo desplegable aunque sea la única.
- **Qué se esperaba:** poder elegir una categoría con sentido o crearla sin salir del gasto (en la web, desde 1.41.3, hay un link que vuelve al gasto).
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/02-grupo-sin-subcategorias.png)
- **Dónde está en el código:** `mobile/lib/features/expenses/screens/expense_form_screen.dart:323` y `mobile/lib/features/shared_expenses/screens/shared_expense_form_screen.dart:371`. La causa de fondo es la misma que el hallazgo 5 de la web: las cuentas nuevas solo traen "Varios".

### 3. Diálogos encimados en el primer ingreso

- **Persona y tarea:** P1, tarea 2.
- **Pasos:** 1. Instalar la app (o borrar sus datos). 2. Iniciar sesión con `nuevo`.
- **Qué pasa:** aparece el pedido de permiso de notificaciones del sistema y, detrás, "Novedades v1.37.1", que habla del recordatorio diario y de recomendar la app a alguien que todavía no cargó nada.
- **Qué se esperaba:** como en la web desde 1.41.3: en el primer ingreso, las novedades se marcan como vistas sin mostrarse.
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/01-primer-ingreso-dialogos.png)
- **Dónde está en el código:** `mobile/lib/core/utils/whats_new.dart:16`: si no hay versión vista guardada (instalación nueva), se muestra igual.

### 4. "Comprometido —" sin mes

- **Pasos:** cuenta `demo`, inicio, bajar hasta la tarjeta de compromisos del mes que viene.
- **Qué pasa:** el título dice "Comprometido —" y termina ahí.
- **Qué se esperaba:** "Comprometido — Enero".
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/04-comprometido-sin-mes.png)
- **Dónde está en el código:** `mobile/lib/features/dashboard/screens/dashboard_screen.dart:276` lee `next_month_name`, que la API de `apps/api/v1/views/dashboard.py` no devuelve.

### 5. Tarjeta del sobrante desarmada

- **Pasos:** cuenta `demo`, inicio.
- **Qué pasa:** "Te sobraron $ 597.350" queda en una línea y la siguiente arranca con un espacio (" en noviembre 2026…"). El botón "Destinar a una meta" se parte en dos líneas y el texto toca el borde superior.
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/03-inicio-balance-y-sobrante.png)
- **Dónde está en el código:** `mobile/lib/features/dashboard/widgets/rollover_suggestion_banner.dart:36-55` (un `Wrap` de tres textos) y `:86`.

### 6. Fechas en formato ISO en las listas

- **Pasos:** Gastos, Ingresos o Compartidos.
- **Qué pasa:** "Varios · 2026-12-06". En el inicio las mismas fechas se ven "06/12" y en el formulario "06/12/2026".
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/05-fecha-iso.png)
- **Dónde está en el código:** `expense_tile.dart:47`, `income_tile.dart:47`, `shared_expense_tile.dart:53` muestran el string de la API sin formatear.

### 7. Monto sin etiqueta en la proyección

- **Qué pasa:** "Proyección al cierre: $ 1.371.933 en gastos" y a la derecha "$ 325.067" solo. No dice que es lo que quedaría a fin de mes.
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/03-inicio-balance-y-sobrante.png)
- **Dónde está en el código:** `mobile/lib/features/dashboard/widgets/projection_banner.dart:45-58`.

### 8. "1 pagados"

- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/04-comprometido-sin-mes.png)
- **Dónde está en el código:** `mobile/lib/features/dashboard/widgets/pending_recurring_card.dart:61`.

### 9. "Peso Argentino" en vez de "ARS"

- **Qué pasa:** en Nuevo gasto y Nuevo gasto compartido la moneda dice "Peso Argentino". La web la muestra como "ARS" desde 1.41.3 (hallazgo 14 de la web).
- **Evidencia:** ![](2026-12-06-mobile-lucas-numeros/02-grupo-sin-subcategorias.png).

## Hallazgos de la web que no aplican a la app

- **Ahorro en dólares sumado como pesos:** la app no tiene un total de ahorro; cada meta muestra su moneda ("US$ 650 de US$ 1.800").
- **Comparación contra el mes anterior:** la app no la muestra.
- **Montos cortados en listas, dos menús, filtros que tapan la lista, márgenes:** no pasan en la app.
- **Formulario compartido distinto al de gasto:** en la app los dos son iguales.

## Lo que funciona bien

- El estado vacío de Gastos dice qué hacer ("Tocá + para registrar tu primer gasto") y tiene un botón.
- El gasto recién cargado aparece arriba con el total del mes.
- El ojo oculta todos los montos del inicio, incluidas la proyección y la sugerencia del sobrante.
- Montos de 7 cifras con separador de miles en listas y totales.

## Observaciones menores

- Con el teclado numérico abierto, "Guardar gasto" queda tapado: hay que cerrar el teclado primero.

## Recomendación de orden

1. **Hallazgo 1** (Alta): es la misma cuenta mostrando dos balances distintos según dónde entre. Se arregla en la API, sin compilar la app.
2. **Hallazgo 2** (Alta): bloquea el primer gasto de toda cuenta nueva. Conviene resolverlo junto con la causa de fondo (categorías de una cuenta nueva) para web y app a la vez.
3. **Hallazgo 4**: también es de la API, sale con el mismo deploy que el 1.
4. **Hallazgos 3, 5 a 9**: cambios en la app; se pueden juntar en una sola versión.

## Fuera de alcance

- Ninguno.
