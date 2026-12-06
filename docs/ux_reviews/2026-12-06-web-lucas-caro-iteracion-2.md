# Revisión de UX — web, Lucas y Caro (iteración 2) — 2026-12-06

**Plataformas:** web en celular a 320, 360 (Android, Chromium con emulación táctil) y 390 px (iPhone, user agent de Safari). Barrido de anchos también a 768, 1024 y 1280.
**Personas:** P1 Lucas (recién llegado, cuenta `nuevo`) y P5 Caro (iPhone, cuenta `demo`).
**Versión revisada:** web 1.41.2 con los arreglos sin publicar · base local `ux_settings` con `seed_demo.py`.
**Revisión anterior:** [2026-12-06-web-lucas-caro.md](2026-12-06-web-lucas-caro.md)

## Resumen

Se repitieron las tareas de las dos personas después de arreglar los 15 hallazgos.

- **Lucas:** entra y no se le encima nada. Ve "¡Bienvenido, Lucas!", un solo menú y, si busca una categoría que no existe, un aviso con un link para crearla que lo devuelve al gasto. El gasto recién cargado se ve sin scrollear.
- **Caro:** los dólares ya no se suman como pesos. El balance y la proyección cuentan lo mismo, y la comparación es contra los mismos días del mes anterior.

El barrido de 14 pantallas en 6 anchos no muestra scroll horizontal, textos cortados ni tablas que se corran de costado. En esta pasada aparecieron dos problemas nuevos, menores, y quedaron arreglados (ver abajo).

## Estado de los hallazgos

| # | Problema original | Estado | Qué se hizo |
|---|---|---|---|
| 1 | Ahorro suma dólares como pesos | Resuelto | Pesos y dólares por separado ("+ US$ 100,00") en Inicio y Metas. El balance convierte los depósitos en USD a la cotización oficial. |
| 2 | Balance negativo y proyección positiva | Resuelto | La proyección también descuenta lo ahorrado en el mes, se muestra sin centavos y el balance aclara "Ya descuenta $ X que guardaste en tus metas este mes". |
| 3 | Columna Monto cortada en listas | Resuelto | En Gastos, Ingresos y Gastos/Ingresos fijos, la fecha, la categoría y el estado pasan debajo del nombre en el celular. El monto queda entero. |
| 4 | Todo se encima en el primer ingreso | Resuelto | Una cuenta nueva no ve el aviso de novedades (queda marcado como visto). Las novedades que son solo de Android no aparecen en iPhone ni en la compu. |
| 5 | Sin forma de crear categorías desde el gasto | Resuelto | Al buscar sin resultados se ve "No encontramos esa categoría" y un link "Creá una categoría", que vuelve al gasto. El `next` solo acepta direcciones del propio sitio. |
| 6 | Contenido pegado a los bordes | Resuelto | Margen lateral en el celular; los encabezados de página bajan el botón a otra línea si no entra. |
| 7 | Dos botones de menú | Resuelto | Un solo botón "Abrir menú" (el lateral). "Nuevo" queda en la compu y el ícono de usuario tiene `aria-label="Tu cuenta"`. |
| 8 | Poco contraste | Resuelto | Balance negativo en rojo y ahorro en celeste oscuro. Las etiquetas de categoría eligen texto blanco o negro según el color de fondo. Quedan los botones de borde de Bootstrap a ~4,3:1 (aceptado, es el estilo base). |
| 9 | "vs Noviembre" injusto | Resuelto | En el mes en curso compara contra los mismos días del mes anterior y lo dice ("vs mismos días de Noviembre"). Un mes cerrado se compara completo. |
| 10 | Filtros tapan la lista | Resuelto | En el celular los filtros quedan plegados detrás de "Buscar y filtrar" y se abren solos si hay alguno aplicado. |
| 11 | "Bienvenido de vuelta, nuevo" | Resuelto | Primer ingreso: "¡Bienvenido, {nombre}!"; después: "¡Bienvenido de vuelta, {nombre}!". Si no hay nombre, usa el usuario. |
| 12 | Botones de la landing partidos | Resuelto | No se parten. Por debajo de 576 px queda solo "Iniciar sesión" arriba ("Crear cuenta" sigue en el cuerpo). |
| 13 | Montos partidos en compartidos | Resuelto | En el celular, una columna "Monto" con el importe y quién pagó; la descripción abre la edición. El botón flotante ya no tapa el último monto. |
| 14 | Formulario compartido distinto | Resuelto en parte | La moneda se elige como "ARS/USD" y las categorías ya no dicen "(Gasto)". La categoría sigue siendo una lista y no tarjetas como en Nuevo gasto: unificar eso es un cambio más grande y queda para otra vuelta. |
| 15 | La landing no dice que funciona en el navegador | Resuelto | Arriba de todo: "Funciona desde el navegador en cualquier celular o computadora, también en iPhone". |

## Problemas nuevos encontrados en esta iteración (ya arreglados)

- **Categorías a 320 px:** la grilla de íconos del formulario de categoría se salía de la pantalla. Ahora la grilla se acomoda al ancho disponible.
- **Monto a 320 px:** en Nuevo gasto, Nuevo ingreso y Nuevo gasto compartido, un monto de 7 cifras ("1.250.000,00") quedaba cortado dentro del campo. Ahora la letra del monto se achica en pantallas angostas, y el formulario compartido usa el mismo estilo de monto grande que Nuevo gasto.

## Evidencia

- Inicio con pesos y dólares separados, balance y proyección coherentes: ![](2026-12-06-web-lucas-caro-iteracion-2/01-inicio-montos.png)
- Listas en el celular con el monto entero: ![](2026-12-06-web-lucas-caro-iteracion-2/02-listas-en-el-celular.png)
- Primer ingreso de Lucas, sin novedades encimadas: ![](2026-12-06-web-lucas-caro-iteracion-2/03-primer-ingreso.png)
- Búsqueda de categoría sin resultados con link para crearla: ![](2026-12-06-web-lucas-caro-iteracion-2/04-categoria-sin-resultados.png)
- Gasto recién cargado visible sin scrollear: ![](2026-12-06-web-lucas-caro-iteracion-2/05-gasto-recien-cargado.png)
- Monto de 7 cifras entero a 320 px: ![](2026-12-06-web-lucas-caro-iteracion-2/06-monto-320.png)

## Lo que funciona bien

- El ojo oculta todos los montos, incluidos los nuevos (dólares en ahorro y aclaración del balance).
- El modo oscuro se ve bien con los nuevos colores.
- Sin scroll horizontal de página en ninguna de las 14 pantallas, de 320 a 1280 px.

## Pendiente

- Hallazgo 14, segunda mitad: categorías como tarjetas en Nuevo gasto compartido (registrado como DT-123 en `docs/DECISIONS.md`).
- Hay que publicar una versión nueva para que los navegadores bajen el CSS y el JS nuevos: `main.css` y `main.js` usan `?v=APP_VERSION`.
