# Revisión de UX — app Android y web, Lucas y Sofía (iteración 2) — 2026-12-06

**Plataformas:** app Android (emulador Pixel 8, APK de debug contra el servidor local) y web en celular a 360 px (Chromium con emulación táctil).
**Personas:** P1 Lucas (recién llegado, cuenta `nuevo`) y P2 Sofía (carga diaria, cuenta `demo`).
**Versión revisada:** web 1.41.4 y Mobile 1.37.1+50 con los arreglos sin publicar · base local `ux_settings` con `seed_demo.py`.
**Revisiones anteriores:** [2026-12-06-mobile-lucas-numeros.md](2026-12-06-mobile-lucas-numeros.md) · [2026-12-06-sofia-web-y-app.md](2026-12-06-sofia-web-y-app.md)

## Resumen

Se verificaron los 13 hallazgos de las dos revisiones anteriores y quedaron todos resueltos. Durante la corrida aparecieron dos problemas que se corrigieron en el momento: el teclado se reabría después de elegir el grupo o crear una categoría, y el título del panel de nueva categoría quedaba debajo de la barra de estado. También apareció un hallazgo nuevo, de gravedad alta y anterior a estos cambios: después de cerrar sesión y entrar con otra cuenta sin cerrar la app, el inicio mostraba los datos de la cuenta anterior. Se corrigió en la misma versión (Mobile 1.37.2+51).

## Estado de los hallazgos anteriores

| Revisión | # | Problema | Estado |
|---|---|---|---|
| Lucas | 1 | Balance y proyección distintos a los de la web | Resuelto: la API descuenta lo guardado en metas y la tarjeta lo aclara ("Ya descuenta $ X que guardaste en tus metas este mes.") |
| Lucas | 2 | Grupos vacíos en una cuenta nueva | Resuelto: el grupo vacío ofrece "Crear una categoría acá"; la categoría creada queda elegida |
| Lucas | 3 | Permiso de notificaciones y Novedades juntos al primer ingreso | Resuelto: una instalación nueva no muestra Novedades |
| Lucas | 4 | "Comprometido —" sin mes | Resuelto: "Comprometido — Enero" |
| Lucas | 5 | Tarjeta del sobrante desarmada | Resuelto: un solo párrafo y los dos botones en una línea |
| Lucas | 6 | Fechas ISO en las listas | Resuelto: 06/12/2026 |
| Lucas | 7 | Monto sin etiqueta en la proyección | Resuelto: "Te quedaría" / "Te faltaría" |
| Lucas | 8 | "1 pagados" | Resuelto: "1 pagado" |
| Lucas | 9 | "Peso Argentino" en vez de "ARS" | Resuelto en gastos, ingresos y compartidos |
| Sofía | 1 | "Marcar pagado" escondido en el menú | Resuelto: botón visible y tocar la fila abre el pago |
| Sofía | 2 | Gasto fijo variable sin poder cambiar el monto | Resuelto: el diálogo trae el último monto y se puede editar (Luz pagada con $ 52.300) |
| Sofía | 3 | Límites invisibles hasta superarlos | Resuelto en la app y en la web: "$ X de $ Y este mes", en naranja desde el 80 % y en rojo al superarlo |
| Sofía | 4 | Signo del balance negativo | Resuelto: "-$ 1.217.050" |

Evidencia: inicio de Sofía ![](2026-12-06-mobile-iteracion-2/03-inicio-sofia.png) · pago de Luz ![](2026-12-06-mobile-iteracion-2/04-pago-luz-monto-editable.png) · límites en la app ![](2026-12-06-mobile-iteracion-2/05-limites-app.png)

## Corregido durante esta corrida

- **El teclado se reabría** después de elegir un grupo, una categoría o la fecha, y después de crear una categoría desde el formulario. Al cerrar el panel, Flutter le devolvía el foco al campo del monto. Ahora el foco se suelta antes de abrir el panel. Evidencia: ![](2026-12-06-mobile-iteracion-2/02-categoria-creada-sin-teclado.png)
- **Título del panel "Nueva subcategoría en…"** debajo de la barra de estado cuando el panel ocupa toda la pantalla con el teclado abierto. Se corrigió respetando el área segura.

## Hallazgo nuevo

| # | Gravedad | Categoría | Dónde | Problema | Criterio |
|---|---|---|---|---|---|
| 1 | Alta | bug | App · Inicio y demás pantallas con datos | Al cerrar sesión y entrar con otra cuenta sin cerrar la app, se ven los datos de la cuenta anterior | H1, H4 |

### 1. Datos de la cuenta anterior después de cambiar de cuenta

- **Persona y tarea:** cambio de cuenta entre Lucas y Sofía en el mismo teléfono.
- **Pasos:** 1. Entrar como `nuevo` y abrir el inicio. 2. Configuración → Cerrar sesión. 3. Entrar como `demo` sin cerrar la app.
- **Qué pasa:** dice "Hola, Sofía" pero el balance, los gastos y los últimos movimientos son los de Lucas (-$ 12.500, un solo gasto de Supermercado). Solo las notificaciones se actualizan. Al cerrar la app y abrirla de nuevo aparecen los datos correctos.
- **Qué se esperaba:** que al entrar se vean solo los datos de la cuenta que inició sesión.
- **Evidencia:** ![](2026-12-06-mobile-iteracion-2/01-datos-de-la-cuenta-anterior.png)
- **Dónde está en el código:** los providers de datos (`dashboardProvider`, `expenseListProvider`, `categoriesProvider`, ahorros, gastos fijos, compartidos, etc.) son globales y `AuthNotifier.logout` (`mobile/lib/features/auth/providers/auth_provider.dart`) no los resetea; solo se invalida `unreadNotificationsProvider`.

Es anterior a los cambios de esta tanda. Afecta sobre todo a un teléfono compartido, donde además es un tema de privacidad.

**Estado:** resuelto. Cada sesión tiene su propio `ProviderScope` (`mobile/lib/core/session_scope.dart`) y el logout lo descarta entero. Verificado en el emulador: después de la sesión de Sofía, Lucas entra y ve solo sus datos (-$ 12.500, un gasto).

## Lo que funciona bien

- Los números del inicio cierran entre sí: ingresos − gastos − lo guardado en metas (con los dólares a la cotización oficial) = balance.
- La carga de un gasto en un grupo vacío se resuelve sin salir del formulario.
- La web a 360 px muestra el avance de los límites sin desbordar (scroll horizontal 0). Evidencia: ![](2026-12-06-mobile-iteracion-2/06-limites-web-360.png)

## Observaciones menores

- El seed pone con fecha de hoy todos los depósitos en metas, así que el inicio de Sofía muestra $ 2.589.250 guardados "este mes". Es un efecto de los datos de prueba, no de la app.

## Recomendación de orden

Nada pendiente de esta revisión. Para la próxima, conviene repetir el cambio de cuenta también después de usar Ahorros, Compartidos y Gastos fijos.

## Fuera de alcance

Nada nuevo.
