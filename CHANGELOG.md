# Changelog

Todas las versiones notables de este proyecto están documentadas aquí.
Formato basado en [Keep a Changelog](https://keepachangelog.com/es/1.0.0/).

---

## [1.42.3] — 2026-12-27

Correcciones que salieron de la auditoría de buenas prácticas del 2026-12-27.

### Fixed

- **Backups guardados sin plazo**: la página de eliminación de cuenta decía que los backups se renovaban en pocos días, pero `backup.yml` subía uno por día y nunca borraba ninguno. Ahora, después de subir el nuevo, borra los de más de 30 días, y la política de privacidad y la página de eliminación de cuenta dicen ese plazo.
- **Importación de PDF sin tope de tamaño**: `FILE_UPLOAD_MAX_MEMORY_SIZE` solo decide si el archivo queda en memoria o en disco, así que un PDF enorme llegaba entero al disco de la instancia. Ahora se rechaza si pesa más de 5 MB; un resumen de tarjeta pesa menos de 1 MB.

### Changed

- **Una sola versión de Python**: producción corría Python 3.13.4 (el default de Render, porque no estaba fijada), el CI probaba con 3.11 y el entorno local usa 3.12. Ahora `.python-version` fija 3.12, y Render y el CI toman de ahí la última 3.12.x que tengan. Va sin número de parche porque los runners de GitHub con Ubuntu 26.04 no tienen todas las versiones de parche (3.12.10 no existe ahí).

---

## [1.42.2 / Mobile 1.37.3+52] — 2026-12-27

### Fixed

- **El login vuelve a la página que lo pidió**: al entrar a una página sin sesión, la web mandaba al login con `?next=`, pero después de entrar iba siempre al dashboard porque la vista fijaba el destino. Ahora respeta `next` si es del mismo sitio (`next_page` en `CustomLoginView`) y, si no hay, sigue yendo al dashboard. Lo necesitan el link del email de Tu año y la notificación de la app, que abren el resumen en un navegador donde puede no haber sesión.

### Changed

- **Mobile: la notificación de Tu año abre el resumen**: tocarla, o tocar "Ver" con la app abierta, abre en el navegador la página del año que manda el push (`webUrlForPushData`). En el historial tiene ícono propio y abre el último resumen, porque el historial no guarda el año. Resuelve DT-125.

---

## [1.42.1] — 2026-12-26

### Fixed

- **Tu año: el total gastado se salía de la pantalla**: el filtro `sensitive_whole_currency` solo sacaba ",00", así que un total con centavos se mostraba con ellos y, como el monto no se corta en dos líneas, en celulares quedaba cortado ("$ 30.939.289,9…"). Ahora redondea a pesos enteros, y en las pantallas de Tu año el monto achica la letra hasta entrar si tiene muchas cifras.

---

## [1.42.0] — 2026-12-26

### Added

- **Tu año, el resumen anual en historias**: una página a pantalla completa (`/dashboard/tu-ano/<año>/`), al estilo de los resúmenes de fin de año de las apps de música. Son pantallas de colores que avanzan solas o con un toque: gastos cargados y días con carga, racha más larga, total gastado e ingresos, categoría del año con el ranking de las 5 primeras, mes más caro y más tranquilo, día de la semana con más gasto, gasto más grande, ahorro o balance, un perfil del año (Ahorrista, Constante, Explorador, Fiel a una categoría o En marcha) y una tarjeta final para capturar. El cálculo vive en `apps/reports/wrapped.py` y usa 3 consultas. JS y CSS en archivos aparte por la CSP. Sin JS, las pantallas se ven una debajo de la otra. Ver D-024.
- **Entradas**: una tarjeta en el dashboard del 20/12 al 31/1, si hay al menos 5 gastos en el año, y el botón "Tu <año>" en el Reporte Anual.
- **Compartir sin montos**: el botón comparte un texto con la cantidad de gastos, los días con carga, el perfil y el link a la web (Web Share API, o lo copia si el navegador no la tiene). Respeta el botón de ocultar montos del dashboard.
- **Envío del 1 al 7 de enero**: email con el link y notificación sin montos para quien tiene los resúmenes activados y al menos 5 gastos en el año, por el mismo cron y con el mismo tope diario de emails que el resumen semanal. Tipos nuevos `SummaryKind.ANNUAL` y `NotificationType.ANNUAL_SUMMARY` (migración `notifications` 0009). En la app, tocar la notificación solo abre la app (DT-125).

---

## [1.41.8] — 2026-12-26

### Changed

- **Nuevo gasto compartido elige la categoría con tarjetas**: antes era una lista desplegable, distinta de Nuevo gasto. Ahora usa las mismas tarjetas agrupadas, el buscador y el link para crear una categoría. El bloque sale a `templates/components/category_picker.html`, que comparten los formularios de gasto, ingreso y gasto compartido. Ver DT-123.

### Fixed

- **Gasto compartido en dólares guardado con cotización 1**: el campo de la cotización estaba escondido y ningún script lo mostraba al elegir USD, así que se enviaba el valor inicial (1) y el gasto quedaba valuado como si un dólar valiera un peso. Ahora el formulario usa el mismo script que Nuevo gasto: con USD muestra el campo, trae la cotización oficial y la valida antes de enviar. El alta ya no arranca con cotización 1: si falla la consulta del dólar oficial, hay que escribirla. Los gastos compartidos en dólares cargados antes desde la web pueden tener cotización 1 y conviene revisarlos.

---

## [1.41.7] — 2026-12-16

### Changed

- **La nieve navideña cae sin parar también dentro de la app**: en la 1.41.6, con la sesión iniciada caía una sola vez por sesión del navegador y después no volvía aunque se recargara o se cambiara de sección, así que parecía que había dejado de andar. Ahora se comporta igual que en la landing. Ver DT-124.

---

## [1.41.6] — 2026-12-16

### Added

- **Nieve navideña en la web**: del 15/12 al 6/1 caen copos, arbolitos y destellos sobre la página. Sin sesión (landing, login, registro) caen sin parar; dentro de la app, una sola vez por sesión del navegador, para no molestar mientras se cargan gastos. No bloquea clics, queda debajo de modales y menús, los lectores de pantalla la ignoran y no aparece si el sistema pide reducir animaciones. JS y CSS en archivos aparte por la CSP de producción. Ver DT-124.

---

## [1.41.5] — 2026-12-14

### Added

- **Favicon navideño**: del 15/12 al 6/1, con la fecha en hora de Argentina, la web usa una versión navideña del ícono en la pestaña del navegador (32 px) y al guardarla en la pantalla de inicio (192 px). Se activa sola cada año. Los archivos tienen otro nombre, así el navegador no muestra el favicon de siempre desde la caché. En la app no hay cambios; el ícono navideño de la ficha de Play se carga a mano (`docs/FICHA_PLAY_STORE.md`). Ver DT-124.

---

## [1.41.4 / Mobile 1.37.2+51] — 2026-12-06

Encontrado en las revisiones de UX de la app Android y de la carga diaria (`docs/ux_reviews/2026-12-06-mobile-lucas-numeros.md`, `docs/ux_reviews/2026-12-06-sofia-web-y-app.md`). Los arreglos de la API llegan a la app instalada sin compilarla; el resto de la app sale en Mobile 1.37.2+51. Verificado en `docs/ux_reviews/2026-12-06-mobile-iteracion-2.md`.

### Changed

- **Categorías muestra cuánto se lleva de cada límite**: antes solo aparecía un badge al superarlo y no había aviso previo en la web. Ahora cada subcategoría con límite dice "$ X de $ Y este mes", en naranja desde el 80 % y en rojo al superarlo (`is_near_threshold` en `apps/categories/views.py`).
- **App: lo mismo en Categorías**: cada subcategoría con límite muestra lo gastado contra el límite, con el mismo color desde el 80 % (`_LimitProgress` en `categories_screen.dart`).
- **App: pagar un gasto fijo**: "Marcar pagado" estaba solo en el menú ⋮ y registraba el monto anterior. Ahora hay un botón visible, tocar la fila abre el pago y el monto viene precargado pero se puede cambiar (para Luz, gas y otros variables).
- **App: grupos vacíos en una cuenta nueva**: en vez de un error que mandaba a otra pantalla, el formulario ofrece "Crear una categoría acá" y la deja elegida. Si el grupo tiene una sola categoría, se elige sola.
- **App: el balance aclara cuánto descuenta de lo guardado en metas** y la proyección dice "Te quedaría" o "Te faltaría" junto al monto.

### Fixed

- **La app y la web mostraban balances distintos para la misma cuenta**: desde 1.41.3 la web descuenta del balance y de la proyección lo depositado en metas (con los dólares a la cotización oficial), pero `/api/v1/dashboard/` seguía calculando ingresos menos gastos. Ahora usa el mismo `deposits_in_ars` y devuelve `savings_deposits_total`, para que la próxima versión de la app pueda aclarar el descuento como la web.
- **App: al cambiar de cuenta se veían los datos de la anterior**: cerrar sesión no descartaba los datos cargados en memoria, así que quien entraba después sin cerrar la app veía el balance y los movimientos de la otra cuenta. Ahora cada sesión tiene su propio `ProviderScope` (`core/session_scope.dart`) y el logout lo descarta entero, incluidos los providers que se agreguen más adelante.
- **App: el teclado se reabría** después de elegir grupo, categoría o fecha, porque al cerrar el selector Flutter le devolvía el foco al monto. Ahora se suelta el foco antes de abrirlo.
- **App: textos y formatos como en la web**: "-$ 1.500" en vez de "$ -1.500", fechas dd/mm/aaaa en las listas, moneda "ARS"/"USD", "1 pagado" en singular, tarjeta del sobrante en un párrafo y el título del panel de nueva categoría fuera de la barra de estado.
- **App: Novedades en una instalación nueva**: aparecía junto al pedido de permiso de notificaciones. Ahora solo la ve quien actualiza.
- **"Comprometido —" sin mes en la app**: la app lee `next_month_name`, que la API no devolvía. Ahora lo devuelve en el período actual.

---

## [1.41.3] — 2026-12-06

Arreglos de la revisión de UX con Lucas (recién llegado) y Caro (iPhone): `docs/ux_reviews/2026-12-06-web-lucas-caro.md` y su iteración 2.

### Fixed

- **Ahorro en dólares sumado como pesos**: la tarjeta de ahorro del inicio y el resumen de Metas separan ARS y USD. Los depósitos en metas en USD se convierten a la cotización oficial para el balance, la evolución mensual y el reporte anual (`deposits_in_ars` en `apps/savings/services.py`, una sola consulta agrupada por moneda). Sin cotización disponible, ese depósito queda afuera.
- **Balance negativo y proyección positiva**: la proyección web también descuenta lo depositado en metas en el mes y se muestra sin centavos; el balance aclara cuánto se descontó. La API mobile no cambia.
- **Comparación contra el mes anterior**: en el mes en curso se compara contra los mismos días del mes anterior ("vs mismos días de Noviembre"); los meses cerrados, completos.
- **Listas cortadas en el celular**: en Gastos, Ingresos, Gastos e Ingresos fijos y Compartidos, las columnas secundarias se ocultan por debajo de `lg` y su dato pasa debajo del nombre; el monto queda entero. Margen lateral en el celular, encabezados que se acomodan en dos líneas y filtros plegados detrás de "Buscar y filtrar" (abiertos si hay alguno aplicado).
- **Primer ingreso**: una cuenta nueva no ve el aviso de novedades; las novedades marcadas `android_only` no se muestran fuera de Android. El saludo dice "¡Bienvenido, {nombre}!" la primera vez y "de vuelta" después.
- **Un solo menú en el celular**: con sesión iniciada se quita el desplegable de Bootstrap; queda el botón del menú lateral.
- **Crear categoría desde el gasto**: aviso "No encontramos esa categoría" con link a crearla que vuelve al formulario (`next` validado con `url_has_allowed_host_and_scheme`).
- **Contraste**: balance negativo en rojo, ahorro en `text-info-emphasis` y texto de etiquetas de categoría blanco o negro según el fondo.
- **Formulario de gasto compartido**: moneda como ARS/USD, categorías sin "(Gasto)" y el mismo campo de monto grande que Nuevo gasto.
- **Landing**: botones del encabezado sin partirse y aviso de que funciona desde el navegador, también en iPhone.
- **Pantallas de 320 px**: grilla de íconos de categoría y montos de 7 cifras sin cortarse.
- **Caché**: `main.css` también se pide con `?v=APP_VERSION`.

### Docs

- **DT-123**: categorías como tarjetas en Nuevo gasto compartido, la parte que quedó pendiente del hallazgo 14.

---

## [1.41.2] — 2026-12-06

### Fixed

- **Scroll horizontal en la landing desde el celular**: las filas de capturas ("Mirá cómo funciona") usaban `g-5`, cuyos márgenes negativos de 1,5rem superaban los 0,75rem de relleno del contenedor; la página sobresalía 12 px. Ahora usan `g-4 g-lg-5`: menos espacio entre columnas en pantallas chicas y el mismo de antes en escritorio.

### Docs

- **DT-122**: grupos de gastos compartidos con amigos (estilo Splitwise), pendiente de diseño junto con DT-059.

---

## [1.41.1 / Mobile 1.37.1+50] — 2026-12-06

Detalles encontrados al sacar las capturas de la ficha de Play. La Mobile 1.37.1+50 reemplaza a la 1.37.0+49 en prueba interna.

### Fixed

- **La proyección al cierre mostraba centavos**: `get_expense_projection` divide el gasto variable por los días transcurridos y devolvía el resultado con todos sus decimales ("$ 1.371.933,33"). Ahora el gasto y el balance proyectados se redondean a pesos enteros en el backend, así que se corrige en la web y en la API a la vez.
- **Metas de ahorro en dólares con "$" en mobile**: la lista, el detalle, los movimientos, el diálogo de depósito o retiro y el formulario usaban siempre el símbolo de pesos. Ahora usan "US$" cuando la meta es en dólares (`formatMoney` y `currencySymbol` en `formatters.dart`), igual que la web.

---

## [1.41.0 / Mobile 1.37.0+49] — 2026-12-06

Para que la app llegue a más personas: quien ya usa la web desde Android no tenía cómo enterarse de la app, y no había forma de recomendarla. La Mobile 1.37.0+49 reemplaza a la 1.36.1+48 en prueba interna e incluye el recordatorio diario y el pedido de calificación.

### Added

- **Aviso para bajar la app en la web móvil (DT-121)**: franja "Llevá tus gastos en el celular" arriba del contenido, solo con sesión iniciada y solo en Android (detección por `navigator.userAgent` en `main.js`, sin tocar la respuesta del servidor). Se cierra y no vuelve (`localStorage.playBannerDismissed`). Link con `utm_source=web&utm_campaign=banner`.
- **"Recomendar la app" en Acerca de**: abre el menú nativo para compartir (`share_plus`) con un texto corto y el link de Play con `utm_source=app&utm_campaign=recomendar`.
- **Ficha de Play versionada**: `docs/FICHA_PLAY_STORE.md` con nombre, descripción breve y completa, guía de capturas, experimentos de ficha y la tabla de parámetros `utm` de cada origen.

---

## [1.40.1 / Mobile 1.36.1+48] — 2026-12-06

Para que la app llegue a más personas: las calificaciones pesan en el ranking de Google Play y la landing no tenía ningún link a la app. La Mobile 1.36.1+48 reemplaza a la 1.36.0+47 en prueba interna e incluye el recordatorio diario.

### Added

- **Pedido de calificación en la app (DT-121)**: después de guardar un gasto (formulario o carga rápida), la app muestra el cuadro oficial de calificación de Google Play (`in_app_review`) si ya se cargaron 10 gastos desde el dispositivo, pasaron 7 días desde el primer uso, no se pidió en los últimos 90 días y no se pidió 3 veces. Google aplica además su propia cuota. Un error del pedido nunca afecta el guardado.
- **"Calificar la app" en Acerca de**: abre la ficha de Google Play.
- **Google Play en la landing**: badge oficial "Descargar en Google Play" debajo de los botones del inicio y en el llamado final, con `utm_source=landing&utm_campaign=web` para ver en Play Console cuántas instalaciones vienen de la web. La tarjeta "Responsive", que decía "sin instalar nada", pasa a "En la web y en Android".

---

## [1.40.0 / Mobile 1.36.0+47] — 2026-11-26

### Added

- **Recordatorio diario de carga (D-019 E3)**: push a las 22:00 de Argentina para quien lo activa y no cargó ningún gasto en el día. Cuenta la fecha en que se cargó el gasto (`created_at` en hora local), no la fecha del gasto. Viene desactivado (`User.daily_reminder_enabled`), se activa desde la app en Notificaciones y se edita por `PUT /api/v1/auth/me/`. Sale por el canal de Android propio "Recordatorio diario", abre Gastos al tocarlo y queda en el historial. Lo dispara el workflow nuevo `daily-reminder.yml` (01:00 UTC) contra `POST /api/v1/notifications/cron/daily-reminder/`; un aviso por día como máximo (`SummaryLog`) y nada si GitHub demora la ejecución pasada la medianoche.

### Fixed

- **robots.txt bloqueaba el sitemap**: `Disallow: /` dejaba afuera a `/sitemap.xml` y Google Search Console no podía leerlo. Se agregó `Allow: /sitemap.xml` (desplegado sin cambio de versión antes de esta entrada).

---

## [1.39.0 / Mobile 1.35.0+46] — 2026-11-22

### Added

- **Límite mensual en subcategorías del sistema (DT-120)**: cada usuario puede ponerle su propio límite a una subcategoría de gasto del sistema (Transporte, Supermercado…) sin modificar la categoría compartida. Se guarda en `CategoryOverride.monthly_alert_threshold` y se resuelve con `Category.alert_threshold_for(user)`. Web: botón de campana en Categorías que abre una página con un solo campo. App: el mismo botón abre un diálogo. API: `POST /api/v1/categories/{id}/limit/` (`null` lo quita) y, en las categorías del sistema, `monthly_alert_threshold` devuelve el límite del usuario. Lo usan la etiqueta de límite superado, la alerta push de límite y la exportación a Excel.

### Fixed

- **Mostrar una categoría del sistema oculta** ya no borra la fila de preferencias: la actualiza, para no perder el límite propio.
- **Listado de categorías en la API**: las preferencias del usuario se leen una sola vez por pedido en lugar de una consulta por categoría.

---

## [Mobile 1.34.0+45] — 2026-11-22

Paridad con la web 1.38.0 en el resumen del último período cerrado (DT-056). Necesita el backend de esta versión en producción: usa un campo nuevo del dashboard. Sin cambio de versión web.

### Added

- **Resumen del mes en la app (DT-056)**: tarjeta "Tu {mes} en resumen" en el inicio, debajo de la proyección, con las mismas observaciones que la web. Con los montos ocultos (botón del ojo) muestra `••••••` en lugar de cada monto.
- **API**: campo `insights` en `GET /api/v1/dashboard/` con el mes resumido y cada observación (`kind`, `tone`, `text`, `masked_text`), o `null` si no hay historial suficiente. Las frases se arman en el backend (`apps/reports/insights.py`).

---

## [1.38.0] — 2026-11-22

### Added

- **Resumen del último período cerrado (DT-056)**: tarjeta "Tu {mes} en resumen" en el inicio con hasta 3 observaciones calculadas por reglas sobre el historial del usuario (`apps/reports/insights.py`). En el mes en curso resume el último período financiero cerrado; al navegar a un mes pasado, resume ese mes. Reglas: subcategoría al menos 25% por encima o por debajo de su promedio, si la diferencia pesa al menos el 5% del gasto del período; gasto total al menos 10% distinto del promedio; mejor mes de ahorro del año (ingresos menos gastos, con al menos 3 períodos ese año). El promedio usa los últimos 6 períodos con gastos y hacen falta al menos 3. Los montos se ocultan con el botón del ojo y los nombres de categoría se escapan. Suma 2 consultas fijas al inicio.

### Docs

- **DT-120**: registrado como pendiente el límite mensual en subcategorías del sistema.

---

## [Mobile 1.33.0+44] — 2026-11-21

Paridad con la web en la edición de categorías. Usa el endpoint de edición que la API ya tenía; sin cambios en el backend ni bump de la web.

### Added

- **Editar categorías en la app**: lápiz en los grupos y subcategorías propios que abre el mismo formulario de creación precargado (nombre, color, ícono y límite mensual) y guarda con `PATCH /api/v1/categories/{id}/`. En las subcategorías de gasto se puede definir, cambiar o borrar (dejando el campo vacío) el límite mensual, que antes solo se podía cargar al crearlas. Las categorías del sistema siguen sin poder editarse, como en la web: solo se ocultan.

---

## [Mobile 1.32.0+43] — 2026-11-21

Paridad con la web 1.37.0 en la detección de gastos fijos (DT-053). Necesita el backend de esta versión en producción: usa endpoints nuevos. Sin cambio de versión web.

### Added

- **Sugerencia de gasto fijo en la app (DT-053)**: banner arriba de la lista de Gastos con "Crear gasto fijo", que abre el formulario de gasto fijo precargado, y "No, gracias", que la descarta para siempre. Si la consulta falla no muestra nada.
- **API**: `GET /api/v1/recurring/suggestions/`, `POST /api/v1/recurring/dismiss-suggestion/` y el campo opcional `suggestion` al crear un gasto fijo, que vincula los pagos detectados igual que la web.

### Fixed

- **Vinculación al crear desde una sugerencia**: la sugerencia se busca antes de crear el gasto fijo; después, su nombre la excluye de la detección y no se vinculaba nada. En la web funcionaba solo porque la vista la cacheaba al armar el formulario.

---

## [1.37.0] — 2026-11-21

### Added

- **Detección de gastos fijos encubiertos (DT-053)**: si un gasto con la misma descripción (normalizada como en las reglas) aparece una vez por mes durante 3 meses seguidos o más, con montos dentro de ±20% de la mediana y en la misma moneda, la lista de Gastos muestra un banner que sugiere convertirlo en gasto fijo. "Crear gasto fijo" abre el formulario precargado (nombre, categoría, día y monto del último pago) y al guardar vincula los pagos detectados, así el mes actual ya figura pagado y no llega el recordatorio de algo pago. "No, gracias" lo descarta para siempre (`DismissedRecurringSuggestion`). Quedan afuera los aportes a metas de ahorro, los gastos ya vinculados y las descripciones que coinciden con un gasto fijo existente.

---

## [Mobile 1.31.0+42] — 2026-11-20

Notificaciones push, Fase E4/E5 (D-019). Como en las fases anteriores, el backend no pasa a `main` hasta tener lista esta versión: la app vieja recibiría avisos que al tocarlos no abren nada. Sin bump de la web: lo único visible ahí es el interruptor del perfil, que pasa de "Resumen semanal" a "Resúmenes".

### Added

- **Notificaciones push — E5: "¿Ya cobraste?" (D-019)**: el cron diario avisa, al día siguiente del día esperado de cobro, los ingresos fijos que no tienen un ingreso registrado ese mes. Agrupa los de un mismo usuario en un aviso y no avisa los ingresos creados después de la fecha esperada. `IncomeReminderLog` evita repetirlo. Lo controla el interruptor de recordatorios, que pasa a llamarse "Gastos e ingresos fijos".
- **Notificaciones push — E4: inicio del período financiero (D-019)**: el día que empieza el período del usuario, si el anterior cerró con sobrante y todavía no decidió qué hacer con él, un aviso sin montos lo invita a pasarlo a un ahorro. Reutiliza `get_or_create_rollover_suggestion` (la misma sugerencia del banner del dashboard) y `SummaryLog` con el tipo nuevo `period_start`. Lo controla el interruptor del resumen semanal, que pasa a llamarse "Resúmenes", y usa su canal de Android.
- **Mobile — avisos nuevos**: "¿Ya cobraste?" abre Ingresos e "inicio del período" abre el dashboard (con `go`, para no apilar un dashboard sobre otro); íconos propios en el historial; interruptores y canales de Android renombrados.

---

## [Mobile 1.30.0+41] — 2026-11-19

### Added

- **Reglas de categorías en la app** (las mismas de la web 1.33.0): la varita en la barra de Categorías abre la pantalla "Reglas", con cada regla como "“super” → Comida › Supermercado". Se crean y editan desde una hoja con el texto y el selector de categoría agrupado de la carga rápida (extraído a `pickExpenseCategory` para usarlo en los dos lados), y se borran con confirmación. Los errores del backend, como una regla repetida, aparecen debajo del campo.
- **`/api/v1/category-rules/`** (backend, sin cambio de versión web): CRUD de las reglas del usuario con las mismas validaciones que el formulario web (texto normalizado y sin repetir, categoría que sea una subcategoría de gasto disponible). Cada regla trae `category_name` y `group_name`.

---

## [1.36.0] — 2026-11-19

### Added

- **Descargar mis datos (DT-062)**: `users:data_export` (Mi Cuenta → Descargar mis datos) arma en memoria un Excel con una hoja por entidad: perfil y preferencias (sin contraseña ni permisos), categorías propias y de sistema ocultas, reglas de categorías, gastos, ingresos, gastos e ingresos fijos, metas de ahorro y sus movimientos, integrantes del hogar y gastos compartidos. Cada registro lleva el nombre de su categoría, meta o integrante en vez de un id. Quedan afuera los datos técnicos o generados por el sistema (tokens de dispositivos, logs de avisos, notificaciones, sugerencias de traspaso). Son 11 consultas, sin importar cuántos registros haya. La página de eliminar cuenta sugiere descargar los datos antes, y la descarga queda registrada en el log de seguridad.

### Fixed

- **Política de Privacidad**: decía que los datos eran "exportables a CSV"; ahora apunta a la descarga completa en Excel.

---

## [1.35.6] — 2026-11-19

### Fixed

- **Los emails ya no frenan la app (DT-013)**: la verificación del registro, su reenvío, la bienvenida y el reset de contraseña (web y API mobile) se mandaban a Brevo dentro del request. Render Free corre un solo proceso, así que mientras se esperaba a Brevo (hasta 10 s de timeout) quedaba trabada la app para todos. Ahora salen por `send_in_background` (`apps/core/utils.py`), un pool de 2 hilos dentro del mismo proceso; los errores siguen yendo a Sentry. El feedback queda sincrónico porque le dice al usuario si el reporte se envió.
- **El aviso de novedades se repetía después de un PATCH sin novedades**: el badge "Nuevo" y la página de Novedades marcaban como vista `APP_VERSION`, pero el modal comparaba contra la última entrada de `WHATS_NEW`. Cuando las dos no coincidían (1.35.1 a 1.35.3), cerrar el modal volvía a encender el badge y abrir Novedades volvía a mostrar el modal. Ahora los tres usan la última versión con novedades.
- **Tests que fallaban de noche (DT-064)**: unos 160 tests fechaban los datos con `timezone.now().date()` (UTC) o `date.today()` (hora del sistema). Entre las 21 y las 24 hs de Argentina la fecha UTC ya es el día siguiente, y cerca de fin de mes los gastos de prueba caían fuera del "mes actual". Ahora usan `timezone.localdate()`, y `test_dates_in_tests.py` falla si vuelve a aparecer el patrón.

---

## [Mobile 1.29.1+40] — 2026-11-17

### Fixed

- **Login trabado después de reinstalar**: Android restauraba desde el backup de Google los tokens cifrados de `flutter_secure_storage`, pero no la clave del Keystore para descifrarlos, y el inicio de sesión quedaba cargando sin fin hasta borrar los datos de la app. Se desactiva el backup automático (`allowBackup` y `fullBackupContent` en `false`): al reinstalar o cambiar de celular hay que volver a iniciar sesión, pero los datos viven en el servidor.

---

## [Mobile 1.29.0+39] — 2026-11-16

### Added

- **Carga rápida de gastos en la app** (la misma de la web 1.32.0): el botón con el rayo, en la barra del inicio y de Gastos, abre una hoja donde se escribe el gasto en una línea ("8500 nafta efectivo", "ayer farmacia 12000", "netflix 20 usd").
  - Usa `POST /api/v1/expenses/quick-parse/` para la vista previa: monto (con la conversión si es en dólares), fecha, medio de pago, descripción y la categoría sugerida con su origen (regla, gastos anteriores o nombre). La categoría se cambia desde un selector agrupado, sin las subcategorías ocultas.
  - "Formulario completo" abre el formulario de gasto con los datos precargados (`ExpenseFormScreen.initial`, sin modo edición).
- **`POST /api/v1/expenses/quick-create/`** (backend, sin cambio de versión web): guarda el gasto y, si la categoría elegida no es la sugerida, aprende la regla igual que la web; la devuelve en `learned_rule` para que la app lo avise.

### Fixed

- **Montos multiplicados por 100 al editar**: los formularios de gasto, ingreso, gasto compartido y meta de ahorro precargaban el monto como lo devuelve la API (`"8500.00"`), y al guardar se leía en formato argentino, donde el punto es de miles: sin tocar el campo, se guardaba 850000. Ahora se convierte al cargar con `apiAmountToInput` (en `core/utils/formatters.dart`). Los gastos fijos ya convertían bien.

---

## [Mobile 1.28.0+38] — 2026-11-16

### Added

- **Resumen semanal en la app** (D-023): el backend ya lo enviaba desde la 1.35.0, pero la app no lo manejaba.
  - Interruptor "Resumen semanal" en Notificaciones, sobre la preferencia `summaries_enabled` del perfil.
  - Tocar el push o el aviso de la campanita abre Gastos; en el historial tiene su propio ícono.
  - Canal de Android propio, "Resumen semanal", para poder silenciarlo sin apagar los recordatorios de gastos fijos. El backend manda el push con `channel_id="weekly_summary"`; en versiones anteriores de la app, que no tienen el canal, FCM usa el de recordatorios, como hasta ahora.

---

## [1.35.5] — 2026-11-19

### Fixed

- **Montos con formato argentino en ahorro**: el formulario de meta (`target_amount`) y el de movimiento y depósito rápido (`amount`) usaban el `DecimalField` estándar, que rechaza "150.000,50" o "1234,50" con "Introduzca un número" antes de llegar a `clean_*` (el `_normalize_ars` que había nunca se ejecutaba). Pasan a `ARSDecimalField` (`Meta.field_classes`), el mismo de gastos e ingresos; los montos sin coma se siguen aceptando igual. Al editar, la meta se muestra como "150.000,50".
- **Formato de montos bloqueado por la CSP**: `saving_form.html` y `saving_movement_form.html` llamaban a `initAmountFormatting()` con un `<script>` inline, que la CSP de producción bloquea. Ahora los formularios llevan `data-amount-format` y `transaction_form.js` lo inicializa.
- **Estáticos sin hash ni compresión en producción**: `STATICFILES_STORAGE` se eliminó en Django 5.1 y se ignoraba sin aviso, así que WhiteNoise servía `main.css` y los JS sin hash en el nombre (caché de 60 s y revalidación constante) y sin compresión. Se pasa a `STORAGES` con `CompressedManifestStaticFilesStorage`. Como el manifest da 500 si un `{% static %}` apunta a un archivo inexistente, se agrega un test que verifica todas las referencias de los templates.

---

## [1.35.4] — 2026-11-19

### Fixed

- **Selector de color de las metas de ahorro** (DT-091): cada opción era un `<div class="color-btn">` sin CSS (medía 0×0) que además dependía de JS para pintarse, así que no se veía ningún color. Ahora cada opción es un `.color-swatch` con el color inline renderizado por Django; la elegida se marca con CSS, sin JS, y el radio sigue siendo accesible con teclado.
- **Ranking de categorías del dashboard** (DT-118): ya no tiene alto fijo con scroll interno que escondía grupos. Muestra los primeros 8 y, si hay más, un "Ver N más" (collapse de Bootstrap) que despliega el resto.
- **Eje Y del gráfico de evolución** (DT-118): si el mínimo es negativo pero menor al 10 % del máximo, el eje baja hasta −10 % del máximo en vez de un paso entero de la escala (antes un mes con −$ 25.690 llevaba el eje a −$ 2 M). Un negativo grande sigue con la escala automática.

---

## [1.35.3] — 2026-11-18

### Security

- **El límite de `/healthz/` ya no se saltea con el User-Agent**: cualquier request con "Render" en el `User-Agent` quedaba exento, y ese header lo puede mandar cualquiera. Ahora el límite se aplica a todo lo que llega desde internet (trae `CF-Connecting-IP`, que pone Cloudflare), y solo queda exento el health check de Render, que pega directo a la instancia. Ver D-004.

---

## [1.35.2] — 2026-11-18

### Security

- **El bloqueo de login por (IP, usuario) ahora usa la IP real del cliente**: en producción todo entra por Cloudflare + Render y axes tomaba `REMOTE_ADDR`, que era `127.0.0.1` para todos, así que el bloqueo de la 1.35.1 seguía comportándose como solo-por-usuario y el DoS dirigido seguía abierto. Ahora axes, el log de seguridad y el límite de `/healthz/` usan `CF-Connecting-IP`, que pone Cloudflare y que un cliente no puede falsificar; `X-Forwarded-For` ya no se lee porque arranca con lo que mande el cliente. Se quitó la configuración `AXES_IPWARE_*`, que no tenía efecto porque `ipware` no está instalado. Ver DT-119.

---

## [1.35.1] — 2026-11-16

### Security

- **Bloqueo de login por (IP, usuario)** en vez de solo por usuario: evita que un tercero que conozca un email pueda dejar esa cuenta bloqueada desde cualquier IP (DoS dirigido). El brute-force desde una sola IP sigue cortado a los 5 intentos, y el cambio también cubre el login de la API. Ver DT-119.
- **Schema y documentación de la API restringidos a staff** (`/api/v1/schema/` y `/api/v1/docs/`): antes respondían sin autenticación y exponían toda la superficie de la API. Ver DT-119.

---

## [1.35.0] — 2026-11-16

### Added

- **Resumen semanal por push y email** (roadmap de producto, tanda 1, entrega 4, fase 4a; ver D-023): los lunes, el resumen de la semana anterior con el total gastado, la categoría que más pesó, la comparación con la semana previa y lo que se lleva del período financiero frente a los ingresos. Si no hubo gastos, no se envía.
  - Push a quien tenga la app y email solo con el email verificado. Preferencia `summaries_enabled` (activada por defecto) en Mi cuenta y en la API, y link de baja firmado en cada email, que funciona sin iniciar sesión.
  - Endpoint `/api/v1/notifications/cron/summaries/` que entrega tandas de 25 usuarios; `reminders.yml` lo llama en bucle. Tope de 200 emails por día para reservar cupo de Brevo a los emails de cuenta, y reintento hasta el miércoles.
  - Modelo `SummaryLog` para no repetir envíos y contar los emails del día.

---

## [1.34.0] — 2026-11-15

### Added

- **Bandeja de revisión de importaciones** (roadmap de producto, tanda 1, entrega 3): la vista previa del importador resume cuántos movimientos están listos, cuántos hay que revisar y cuántos no se importan (repetidos e impuestos agrupados, que vienen sin marcar).
  - `_build_import_preview` agrega a cada fila sus motivos de revisión: sin categoría sugerida, fijo o cuota que crearía un gasto recurrente nuevo (los que coinciden con uno activo solo se vinculan y no cuentan) y monto en USD.
  - Filtro "Para revisar / Todas", que arranca en "Para revisar" si hay algo pendiente. Los conteos y los badges se actualizan en vivo; las filas resueltas siguen visibles hasta volver a filtrar, para que la tabla no salte.
  - El contexto de la vista previa se arma en `_import_preview_context`, compartido por el importador y la vista de debug.

### Fixed

- **Columna Tipo del importador**: los encabezados de las dos últimas columnas estaban cruzados, así que el selector Puntual / Fijo / Cuota quedaba en una columna de 36 px y no se leía.

---

## [1.33.0] — 2026-11-14

### Added

- **Reglas de categorización** (roadmap de producto, tanda 1, entrega 2; ver D-022): modelo `CategoryRule` (texto normalizado + categoría, único por usuario) y lógica en `apps/categories/rules.py`. Las reglas coinciden por palabras completas, sin mayúsculas ni acentos, y gana la más específica.
  - La carga rápida y el importador de resúmenes consultan las reglas antes que el historial y el nombre de la categoría. La vista previa indica qué regla hizo la sugerencia.
  - Se aprenden solas: en la carga rápida, al guardar una categoría distinta de la sugerida; en el importador, al corregir una categoría que venía sugerida, usando la descripción original del resumen.
  - Pantalla Categorías › Reglas para listar, crear, editar y borrar. Las reglas de categorías ocultas se ignoran y las de categorías borradas se borran con ellas.

---

## [1.32.0] — 2026-11-13

### Added

- **Carga rápida de gastos** (roadmap de producto, tanda 1): una barra en el dashboard (período actual) y en Gastos interpreta una línea como `15000 super débito` y muestra una vista previa antes de guardar.
  - Entiende montos en formato argentino (`15.000`, `15.000,50`, `15k`), USD con la cotización oficial del día (`20 usd`, `u$s20`), fechas (`hoy`, `ayer`, `anteayer`, `12/11`) y forma de pago (`débito`, `crédito`/`tarjeta`, `efectivo`, `transf`). Si hay varios números, el monto es el marcado con `$` o el mayor, y el resto queda en la descripción.
  - Sugiere la categoría con los gastos del último año del usuario que tengan esas palabras; si no hay, por el nombre de la categoría. Si no puede, obliga a elegirla.
  - Guarda pasando por `ExpenseForm`, con las mismas validaciones del formulario. "Formulario completo" abre el formulario con los datos cargados.
  - La lógica está en `apps/expenses/quick_entry.py`, que usan la web (`expenses:quick_parse` y `expenses:quick_create`) y la API (`POST /api/v1/expenses/quick-parse/`), esta última para la app mobile.

### Changed

- **Cotización del dólar compartida**: la consulta a dolarapi.com (con caché de 15 minutos) pasa de la vista `exchange_rate_today` a `fetch_official_usd_quote()` y `get_official_usd_rate()` en `apps/core/utils.py`, para que la use también la carga rápida.

---

## [1.31.0] — 2026-11-13

### Added

- **Ritmo contra el mes anterior (DT-117)**: "Acumulado del mes" en Gastos suma, en gris punteado, el acumulado del mes anterior recortado a los días del mes actual. Solo cuando no hay filtros además de mes y año.
- **Gráfico en el reporte anual (DT-117)**: barras de ingresos y gastos por mes con el balance como línea, arriba de la tabla. Los meses sin movimientos quedan como hueco y cada mes lleva a su dashboard.

### Changed

- **Proyección sin pagos puntuales grandes (DT-115)**: un gasto variable que supere el 20 % del gasto variable del período (por ejemplo, el resumen de la tarjeta) se suma una sola vez en lugar de entrar en el ritmo diario. El tooltip lo explica. La app mobile recibe el cálculo por la API.
- **Evolución mensual rehecha (DT-112)**: barras de ingresos y gastos con el balance como línea recta, leyenda abajo, meses abreviados sin rotar y 260 px de alto, legible también en celular. "Ahorro" solo aparece si tiene valores. El dashboard muestra los últimos 6 meses (aunque crucen de año) y el selector de año se reemplazó por "Ver año completo", que lleva al reporte anual. El código está en `static/js/evolution_chart.js`, compartido con el reporte anual.
- **Gastos por día separa fijos y variables (DT-113)**: barras apiladas, variables en rojo y fijos en gris. El acumulado pasa a líneas rectas.
- **Mismo criterio de "Otros" en los dos donuts (DT-114)**: `split_donut_segments()` agrupa lo que está por debajo del 3 % con un máximo de 7 segmentos, en el dashboard y en Gastos. "Otros" usa un gris propio (`#adb5bd`) que no coincide con ninguna categoría.
- **Resumen de Gastos (DT-116)**: la lista "Por grupo" muestra todos los grupos sin scroll interno, y "Por método de pago" pasa a ser una lista con porcentaje y monto, sin el donut.

---

## [1.30.1] — 2026-11-13

### Fixed

- **Evolución mensual: meses sin datos como cero (DT-112, fase 2)**: un mes sin ingresos, gastos ni depósitos de ahorro llegaba como `0` y las líneas caían a cero. Ahora va como `null` en las 4 series y Chart.js deja el hueco; un mes con datos en alguna serie sigue mostrando `0` en las otras. El tooltip ignora los valores `null`.
- **Acumulado del mes hasta el futuro (DT-113, fase 2)**: en el mes actual, los días posteriores a hoy ya no repiten el acumulado de hoy, van como `null` y la línea se corta. El eje Y arranca en cero (`beginAtZero`) en lugar de en el mínimo del mes, que exageraba las subidas.

---

## [1.30.0] — 2026-11-13

### Changed

- **Proyección al cierre sin extrapolar los gastos fijos (DT-111)**: antes era `gastado / días transcurridos × días del período`, que multiplicaba como diario el alquiler o las cuotas pagadas a principio de mes (caso real: $ 6,98 M proyectados con $ 3,02 M gastados al día 13). Ahora es lo gastado, más el gasto variable por día por los días que faltan, más los gastos fijos activos sin pago en el período (último pago o `estimated_amount`). El cálculo vive en `get_expense_projection()` (`apps/core/utils.py`) y lo usan la web y la API, ambas sobre el período financiero: la API antes sumaba los gastos por mes calendario. La app mobile muestra el número corregido sin actualizarse.

### Added

- **Explicación de la proyección**: ícono `?` con tooltip junto a "Proyección al cierre" en el dashboard web. También se abre al tocarlo y con el teclado.

---

## [1.29.7] — 2026-11-13

### Fixed

- **Handlers inline bloqueados por la CSP (DT-110)**: la CSP no permite `unsafe-inline` en scripts, así que los atributos `onchange`/`onclick` de los templates no se ejecutaban. El selector de año del dashboard ("Evolución mensual") y del reporte anual no hacía nada, y eliminar un miembro del hogar se enviaba sin pedir confirmación. Ahora `main.js` maneja `select[data-autosubmit]` y `form[data-confirm]`. El nombre del miembro va en un atributo HTML escapado por Django en lugar de dentro de un string de JS, así que un nombre con apóstrofo ya no rompe el confirm. Un test falla si algún template vuelve a usar atributos `on...=`.

---

## [Mobile 1.27.2+37] — 2026-11-10

### Changed

- **Links al dominio propio (D-020)**: el sitio web, los términos, la privacidad y el email de contacto de la app pasan a `controldegastos.ar` y `contacto@controldegastos.ar`. La API sigue en la URL de Render.
- **Sin el cartel BETA en el login**: es la versión que se publica en producción en Google Play.

---

## [1.29.6] — 2026-11-10

### Fixed

- **Selector de fecha en formato estadounidense (DT-109)**: los campos de fecha usaban el `<input type="date">` nativo, que el navegador dibuja con su propio idioma: con Chrome o Windows en inglés se veía `11/10/2026` (mes/día/año) y era fácil cargar un gasto en el mes equivocado. Ahora flatpickr 4.6.13 (jsDelivr, con SRI) muestra día/mes/año y el calendario en español en gastos, ingresos, gastos fijos, metas de ahorro y gastos compartidos, y sigue enviando `AAAA-MM-DD`, así que el backend no cambia. Se aplica a todos los campos de fecha desde `static/js/date_picker.js`, cargado en `base.html`.
- **Gastos fijos: la fecha de la primera cuota aparecía vacía al editar**: el widget renderizaba la fecha con el formato local (`01/04/2026`), que el campo de fecha no entiende, y al guardar pedía de nuevo "Indicá el mes de inicio". Ahora se renderiza como `2026-04-01`, igual que en gastos compartidos.

---

## [1.29.5] — 2026-11-10

### Changed

- **Dominio propio `controldegastos.ar` (D-020)**: la web se sirve en `https://controldegastos.ar` (DNS en Cloudflare; la URL de Render sigue andando en paralelo). Los mails salen desde `noreply@controldegastos.ar`, con el dominio autenticado en Brevo (DKIM y DMARC), en lugar de `kachuknm@gmail.com`, que Brevo reescribía a `@brevosend.com` y aumentaba el riesgo de spam. Las respuestas van a `contacto@controldegastos.ar`. El link del reset desde mobile, robots.txt, el sitemap, la URL canónica de la landing y los datos de contacto del perfil pasan al dominio propio. Nuevos settings `SITE_URL`, `BREVO_SENDER_EMAIL` y `CONTACT_EMAIL`.

### Fixed

- **Producción: no salía ningún email desde mayo de 2026 (DT-108)**: Brevo había desactivado la API key (probablemente por 90 días sin uso), así que fallaban el reset de password, la verificación de email, la bienvenida y el feedback. Se cargó una key nueva con acceso restringido. Para que no vuelva a pasar en silencio, el log de Brevo ahora incluye el motivo del error y el cron diario verifica la key (`check_brevo_account`), lo que además la mantiene en uso.

---

## [Mobile 1.27.1+36] — 2026-11-10

Arreglos del feedback de la prueba cerrada (D-021), para pantallas angostas y fuente agrandada. Sin cambios en el backend.

### Fixed

- **Mobile — Dashboard: "Compartidos" se partía en dos líneas en pantallas angostas (DT-103)**: reportado por un tester de la prueba cerrada. A 360 dp de ancho el texto no entraba en su botón. Los tres accesos directos (Compartidos, Ahorros, Categorías) pasan a tener el ícono arriba y el texto abajo, con la misma altura, y el texto se achica en vez de partirse si la fuente del sistema está muy agrandada.
- **Mobile — Gastos fijos: el desplegable del día de vencimiento tapaba todo el formulario (DT-104)**: el "selector de fecha que se traba" que reportó un tester no se reproduce (DTD-004), pero el menú de 28 días ocupaba casi toda la pantalla. Ahora muestra unos 8 días y deja ver el formulario.
- **Mobile — Dashboard: el banner "Proyección al cierre" se desbordaba con la fuente agrandada (DT-107)**: a 360 dp con la fuente del sistema al 130%, los textos fijos del banner ocupaban todo el ancho y el monto de gastos proyectados desaparecía. Ahora es un solo texto que pasa a dos líneas cuando no entra, y la cifra nunca se separa del "$".

---

## [1.29.4] — 2026-11-09

### Changed

- **Política de Privacidad actualizada: notificaciones push**: con la Mobile 1.26.0 la app guarda el identificador de instalación de Firebase del dispositivo y envía avisos a través de Firebase Cloud Messaging (Google). Se agregan el dato recopilado, su uso (con cómo desactivarlo) y el proveedor, para que la política coincida con el formulario de seguridad de los datos de Google Play antes de pedir el acceso a producción.

### Fixed

- **Web — El email para restablecer la contraseña nunca se enviaba (DT-082)**: `BrevoPasswordResetView` sobrescribía `send_mail` en la vista, pero Django envía el email desde el formulario (`PasswordResetForm.send_mail`), así que Brevo nunca se usaba. El envío caía al backend de email de Django, que en producción no tiene SMTP configurado: fallaba en silencio y la persona veía igual "te enviamos un correo". Ahora `BrevoPasswordResetForm` envía por Brevo (con fallback al backend de Django) y la vista lo usa como `form_class`. Los tests anteriores llamaban al método de la vista directamente y no detectaban el problema; ahora prueban el POST real al formulario. El recupero desde mobile no estaba afectado.

---

## [Mobile 1.27.0+35] — 2026-11-09

Notificaciones push, Fase E (D-019). Igual que la 1.26.0, el backend de esta versión tiene que estar en producción antes de publicar el build. Sin cambios visibles en la web.

### Added

- **Notificaciones push — Fase E1: gasto fijo vencido sin pagar (D-019)**: el cron diario también avisa, al día siguiente del vencimiento, los gastos fijos que no se pagaron (los de débito automático no, porque se pagan solos). Lo controla el mismo interruptor de recordatorios de gastos fijos. `RecurringReminderLog` suma el tipo de aviso para no mezclar los "por vencer" con los "vencidos".
- **Notificaciones push — Fase E2: alertas de gastos (D-019)**: aviso al cargar o editar un gasto que hace cruzar el umbral de gastos del período (80% de los ingresos por defecto, el mismo de la advertencia del dashboard) o el límite mensual de una subcategoría. Cada alerta llega una sola vez por período, sin montos en el texto, por un canal de Android propio ("Alertas de gastos") y con su propio interruptor (`spending_alerts_enabled`).
- **Mobile — Fase E: avisos nuevos en la app (D-019)**: interruptor "Alertas de gastos" en la pantalla Notificaciones, junto al de recordatorios; canal de Android "Alertas de gastos" para silenciarlas por separado; cada tipo de aviso abre su pantalla al tocarlo (vencidos → Gastos fijos, umbral del período → Gastos, límite de subcategoría → Categorías) y tiene su propio ícono en el historial.
---

## [Mobile 1.26.0+34] — 2026-11-09

Primer sistema de notificaciones push (D-019). El backend de esta versión tiene que estar desplegado en producción (merge de `develop` a `main`) antes de publicar el build: la app usa los endpoints nuevos de `/api/v1/notifications/`. Sin cambios visibles en la web (sigue en 1.29.3).

### Added

- **Notificaciones push — Fase A: registro de token de dispositivo (D-019)**: nueva app `apps/notifications` con el modelo `DeviceToken` y el endpoint `POST/DELETE /api/v1/notifications/device-token/` para que la app mobile registre/desregistre su token FCM. Primer paso de la construcción por fases de recordatorios push de gastos fijos próximos a vencer — todavía no se envía ningún push. Sin impacto visible.
- **Notificaciones push — Fase B1: envío desde el backend (D-019)**: integración con Firebase Cloud Messaging vía `firebase-admin`. El servicio `send_push_to_user` envía a todos los dispositivos activos del usuario y desactiva solo los tokens que Firebase reporta como inválidos (app desinstalada), no los que fallan por un error transitorio. Nuevo comando `send_test_push <username>` para verificar el circuito. Requiere la variable `FIREBASE_CREDENTIALS_PATH`; sin ella el envío queda desactivado. Sin impacto visible hasta que la app mobile registre su token (Fase B2).
- **Mobile — Notificaciones push, Fase B2: registro del dispositivo (D-019)**: la app integra Firebase Cloud Messaging. Al iniciar sesión pide permiso para enviar notificaciones y registra el dispositivo en el backend; al cerrar sesión lo desregistra, para no seguir recibiendo avisos de una cuenta que ya no está abierta. Usa el Firebase Installation ID (FID), el reemplazo de los tokens FCM que ambas librerías deprecaron; el backend pasa a enviar por FID. Verificado de punta a punta en emulador. Todavía no se envía ningún recordatorio real (Fase C).
- **Notificaciones push — Fase C1: recordatorios de gastos fijos (D-019)**: nuevo comando `send_recurring_reminders` que avisa con un único push por usuario los gastos fijos que vencen en 3 días y todavía no se pagaron; los de débito automático se mencionan con tono informativo. Los gastos con día 29-31 vencen el último día en los meses más cortos. El modelo `RecurringReminderLog` evita reenviar el mismo aviso si el comando corre más de una vez. Falta programar la ejecución diaria (Fase D).
- **Mobile — Notificaciones push, Fase C2: cómo se ve el recordatorio (D-019)**: ícono propio de billetera con el color de marca, canal "Recordatorios de gastos fijos" que el usuario puede silenciar desde los ajustes de Android, aviso dentro de la app con botón "Ver" cuando está abierta, y al tocar la notificación se abre la pantalla de Gastos fijos (también con la app cerrada).
- **Notificaciones push — Fase D: envío diario en producción (D-019)**: nuevo workflow de GitHub Actions que todos los días a las 09:00 (hora de Argentina) dispara los recordatorios de gastos fijos llamando a un endpoint protegido con `CRON_SECRET`. Render free no tiene cron ni shell; el envío corre en Render, que ya tiene las credenciales de Firebase. Reintentar no duplica avisos.
- **Notificaciones push — Fase C3a: historial y preferencia (D-019)**: cada recordatorio entregado queda guardado en un historial por usuario (modelo `Notification`) con estado de leído. Nuevos endpoints `GET /api/v1/notifications/`, `GET /api/v1/notifications/unread-count/` y `POST /api/v1/notifications/mark-read/`. Nueva preferencia `recurring_reminders_enabled` en el perfil (`/auth/me/`, activada por defecto) para dejar de recibir los recordatorios. Base para la campanita de mobile (C3b).
- **Mobile — Notificaciones push, Fase C3b: campanita de notificaciones (D-019)**: nuevo ícono de campanita en el dashboard, junto al ojo y la configuración, con un punto cuando hay avisos sin leer. Abre la pantalla Notificaciones con el historial de recordatorios recibidos (tocar uno abre Gastos fijos) y un interruptor para activar o desactivar los recordatorios de gastos fijos.

---

## [Mobile 1.25.3+33] — 2026-11-04

Publicada en prueba interna de Google Play.

### Fixed

- **Mobile — Categorías: ícono de ojo y botón "+" superpuestos con el nombre (DT-096)**: reportado por testers de la prueba cerrada. El nombre de grupo/subcategoría no se truncaba y empujaba contra los íconos de acción cuando era largo. Ahora se trunca con `ellipsis` y cede espacio correctamente.
- **Mobile — Configuración: campos de "Preferencias" poco legibles en modo claro (DT-097)**: reportado por testers de la prueba cerrada. Los selectores de moneda y día de inicio del mes financiero no declaraban color de texto explícito y podían verse casi invisibles en modo claro.
- **Mobile — Crash general al crear/editar gastos, ingresos, ahorro, recurrentes, categorías y compartidos (DT-098)**: encontrado en verificación manual, reclasifica el bug de "categoría en blanco al crear gasto compartido" reportado por testers. Invalidar los providers de la lista antes de cerrar la pantalla/modal producía un crash (`'_dependents.isEmpty': is not true`) al reconstruirse la pantalla con el formulario todavía montado. Ahora la pantalla se cierra primero y recién después se recargan los datos.
- **Mobile — Crear categoría/subcategoría sin nombre fallaba en silencio (DT-099)**: encontrado en verificación manual. Tocar "Crear" sin completar el nombre no hacía nada, sin ningún aviso. Ahora muestra "Ingresá un nombre" en el campo.
- **Mobile — Gastos compartidos: overflow con categoría de nombre largo (DT-100)**: encontrado en verificación manual. El subtítulo de cada fila no cedía espacio al badge de quién pagó. Ahora se trunca con `ellipsis`.
- **Mobile — Gastos compartidos: selector de categoría sin aviso cuando el grupo no tiene subcategorías (DT-101)**: mismo fix ya aplicado antes en Gastos (DT-080/DT-085), nunca replicado en este formulario. Ahora muestra "Este grupo todavía no tiene subcategorías" en vez de un selector vacío sin explicación. El formulario sigue exigiendo una subcategoría real para guardar, igual que en Gastos.
- **Mobile — Dashboard: transacciones de "Últimos movimientos" ahora navegables (DT-102)**: reportado por testers de la prueba cerrada. Tocar una transacción reciente del dashboard no hacía nada. Ahora navega a editarla, igual que en la lista completa de Gastos/Ingresos.

---

## [1.29.3] — 2026-10-11

### Changed

- **Política de Privacidad actualizada: mención a Sentry**: al completar el formulario de Seguridad de Datos de Google Play, se detectó que los registros de fallos (Sentry) se envían a un tercero pero no estaban mencionados en la Política de Privacidad del sitio. Se agregó a la sección "Dónde se almacenan tus datos", aclarando que esos registros no incluyen información personal ni financiera (`send_default_pii=False`).

### Security

- **Rate limiting en registro y password-reset de la API (DT-093)**: sin límite previo, un script podía crear cuentas o disparar emails de reset sin tope (abuso de cuota de Brevo). `RegisterView`, `PasswordResetRequestView` y `PasswordResetConfirmView` ahora limitan a 5 requests/hora por IP (`ScopedRateThrottle`). Sin impacto visible — backend/API únicamente, no requiere bump de versión de la app.
- **Validación real del PDF en el importador de resúmenes (DT-094)**: antes solo se chequeaba que el nombre del archivo terminara en `.pdf`. Ahora se valida la firma real del archivo (magic bytes `%PDF-`) antes de escribirlo a disco, y se declara explícitamente un límite de tamaño de upload de 5MB (antes dependía del default implícito de Django). Sin impacto visible.
- **Honeypot contra bots en registro y feedback (DT-095)**: ninguno de los 2 formularios públicos (alta de cuenta, reporte/sugerencia sin login) tenía protección contra bots. Se agregó un campo trampa invisible (`HoneypotMixin`) que un bot que completa todos los campos cae, pero un usuario real nunca ve ni completa. Sin captcha ni dependencias externas — impacto mínimo pero real para el usuario (ningún campo visible nuevo).

---

## [1.29.2 / Mobile 1.25.2+31] — 2026-10-11

### Changed

- **"Descartar" el sobrante ahora registra un ingreso real (DT-067)**: antes, al no destinarlo a una meta, el sobrante solo se mostraba como un dato informativo ("Disponible este mes") sin impacto real en el balance. Ahora se registra como un `Income` real fechado hoy, con la categoría de sistema "Sobrante de mes anterior" — se suma al balance del período como cualquier otro ingreso. El botón pasó de "Descartar" a "Usar este mes", y el banner aclara de entrada la consecuencia de cada opción.

### Fixed

- **Mes en inglés en la descripción del movimiento (DT-067)**: `confirm_rollover_deposit`/`confirm_rollover_dismiss` usaban `strftime("%B")`, que depende del locale del sistema operativo en vez de la configuración de idioma de Django — en Windows sin locale español mostraba "Sobrante de September 2026". Reemplazado por el helper existente `get_month_name()`.

---

## [1.29.1 / Mobile 1.25.1+30] — 2026-10-11

### Fixed

- **Balance negativo al destinar el sobrante a una meta (DT-067)**: el depósito se fechaba en el período actual sin ninguna entrada que lo compensara, dejando el balance de ese período en negativo aunque el dinero ya estaba contado como sobrante del período anterior. Ahora se registra también un ingreso compensatorio (categoría de sistema "Sobrante de mes anterior") fechado el último día del período anterior.
- **Flujo de "destinar a una meta" interrumpido sin metas creadas (DT-067)**: si el usuario no tenía ninguna meta activa, se lo mandaba a crearla pero el flujo terminaba ahí. Ahora, al crear la primera meta desde ese flujo, se retoma automáticamente y se confirma el depósito.

---

## [1.29.0 / Mobile 1.25.0+29] — 2026-10-10

### Added

- **Sugerencia de traslado de sobrante de fin de mes (DT-067)**: si el período financiero anterior cerró con balance positivo, el dashboard muestra una sugerencia para destinar ese sobrante a una meta de ahorro. El usuario puede confirmarlo (elige la meta si tiene más de una activa) o descartarlo — en ese caso, el sobrante queda disponible para gastar, y el dashboard lo indica como informativo durante el período siguiente. Disponible en web y mobile.

---

## [Mobile 1.24.2+28] — 2026-10-08

### Fixed

- **Bordes de campos de texto inconsistentes con el resto de la app (DT-090)**: los inputs de todos los formularios (Nuevo Gasto, Nuevo Ingreso, etc.) usaban el radio chico por defecto, que contrastaba con las tarjetas redondeadas del resto de la app. Unificado a 16px en toda la app.

---

## [1.28.1 / Mobile 1.24.1+27] — 2026-10-08

### Fixed

- **Links legales ausentes y páginas rotas sin login (DT-090)**: `terms.html`, `privacy.html`, `account_deletion.html` y `feedback.html` se renderizaban vacías para visitantes sin sesión (bug de bloques de template, preexistente). Se agregó un footer global con links a Términos/Privacidad/Reportar, visible en toda la app.
- **Mobile: sin "ver contraseña" ni botón de volver en Crear cuenta (DT-090)**: el toggle de mostrar/ocultar contraseña no existía en esa pantalla; el botón de volver no aparecía porque la navegación usaba `go()` en vez de `push()`.
- **Mobile: links a Términos/Privacidad podían no abrir (DT-090)**: faltaba declarar `<queries>` para abrir links `https` en Android 11+; ahora además se muestra un aviso si falla.
- **Mobile: bordes inconsistentes entre pantallas (DT-090)**: unificados los `Card` que usaban un radio distinto al del tema general de la app.

### Added

- **Eliminación de cuenta sin loguearse (DT-090)**: el formulario de Reportar/Sugerir ya no requiere sesión, para poder pedir el borrado de una cuenta a la que no se tiene acceso (como ya prometían los términos y la política de privacidad).

---

## [1.28.0 / Mobile 1.24.0+26] — 2026-10-07

### Added

- **Débito automático en Gastos Fijos (DT-089)**: se puede marcar un gasto fijo como débito automático; cuando está marcado, ya no se muestra como vencido al pasar la fecha de vencimiento, porque se paga solo. Disponible en web y mobile.

---

## [1.27.0 / Mobile 1.23.0+25] — 2026-10-07

### Added

- **Umbral de alerta mensual por categoría (DT-088)**: se puede configurar un monto de referencia en una subcategoría de gasto; al superarlo en el mes en curso, aparece un badge junto a la categoría en la pantalla de Categorías (web y mobile) con lo gastado. Sin dashboard ni pantalla nueva, todo desde la administración de categorías existente.

---

## [1.26.0 / Mobile 1.22.0+24] — 2026-10-06

### Added

- **Monto estimado en Gastos Fijos (DT-087)**: se puede indicar un monto tentativo al crear un gasto fijo, mostrado como referencia en la lista hasta que se registra el primer pago real. Una vez pagado, el monto real siempre tiene prioridad. Disponible en web y mobile.

---

## [1.25.0 / Mobile 1.21.0+23] — 2026-10-06

### Added

- **Ocultar categorías de sistema (DT-086, fase 1)**: ahora se puede ocultar una categoría del sistema que no se usa (o que ya no se necesita ver) de los selectores al cargar un gasto o ingreso, sin afectar a otros usuarios ni a transacciones ya cargadas con esa categoría. Disponible en web y mobile, desde la pantalla de Categorías (botón de ojo). Se puede revertir en cualquier momento.

---

## [1.24.1] — 2026-10-06

### Fixed

- **No se podía cargar un gasto sin crear antes una subcategoría propia (DT-085)**: los grupos "Sin clasificar" y "Sueldo" quedaron sin ninguna subcategoría de sistema tras una simplificación anterior, dejando el selector de categoría vacío para cualquier usuario nuevo. Se agregaron subcategorías de sistema por defecto ("Varios" y "Otros"). Afecta tanto a la web como a la app móvil (ambas comparten los mismos datos de categorías).

---

## [1.24.0 / Mobile 1.20.0+22] — 2026-10-06

### Added

- **Reportar un problema desde mobile (DT-084)**: nueva pantalla en Configuración para reportar bugs, sugerencias o preguntas, igual que ya existía en la web. Si hubo un error técnico reciente al usar la app, se ofrece incluirlo automáticamente en el reporte, para no tener que describirlo a mano.

---

## [1.23.0 / Mobile 1.19.0+21] — 2026-10-05

### Added

- **Recupero de contraseña en mobile (DT-083)**: la app no tenía forma de recuperar la contraseña si el usuario la olvidaba. Nuevo link "¿Olvidaste tu contraseña?" en el login, que pide el email y después un código (enviado por correo) para elegir una nueva contraseña, sin salir de la app. Mismo mecanismo de seguridad que ya usaba la recuperación por la web.

---

## [1.22.1] — 2026-10-05

### Fixed

- **No se podía cargar un ingreso con un grupo de categoría sin subcategorías (DT-080)**: un usuario reportó "Error al guardar el ingreso" al usar un grupo como "Otros ingresos" directamente como categoría (flujo permitido desde mobile). Causa: `description` exigida como obligatoria en el modelo pese a que mobile la trata como opcional, y la API validaba la categoría contra una lista que excluye grupos, distinta a la que efectivamente se le muestra al usuario para elegir.

---

## [Mobile 1.18.0+20] — 2026-10-05

### Added

- **Pantalla de login rediseñada (DT-081)**: reemplazado el ícono genérico por el logo real de la app, agregado un badge "BETA" junto al título y una firma "Hecho con ❤️ by NK" al pie.

---

## [Mobile 1.17.0+19] — 2026-10-04

### Added

- **Gastos por categoría — vista en monto (DT-079)**: nuevo botón junto al título del gráfico de torta para alternar entre ver el porcentaje de cada categoría o el monto acumulado real en pesos. Se recuerda en el dispositivo y respeta el botón de ocultar montos.

### Fixed

- **Acceso a Términos y condiciones y Política de privacidad desde la app**: ya estaban disponibles en la web, ahora también desde Acerca de.
- **Consistencia visual en Configuración**: los campos de Cuenta y Preferencias tenían esquinas más cuadradas que el resto de la app; ahora usan el mismo estilo redondeado, con una fuente un poco más chica y compacta.

---

## [Mobile 1.16.7+18] — 2026-10-04

### Fixed

- **Mobile — Versión mostrada en "Acerca de" desincronizada (DT-078)**: la pantalla mostraba una versión hardcodeada que había quedado desactualizada respecto al build real. Ahora se lee directamente del build instalado (`package_info_plus`), por lo que nunca puede volver a desincronizarse.

---

## [Mobile 1.16.6+16] — 2026-10-04

### Fixed

- **Mobile — Validación de categoría duplicada y en el campo equivocado (DT-076)**: los 4 formularios de transacciones (gastos, ingresos, gastos fijos, gastos compartidos) mostraban "Seleccioná una categoría" en un snackbar aunque ya había un error inline, y ese error inline aparecía bajo el campo "Grupo" en vez de "Categoría" cuando el grupo ya estaba bien elegido. Se movió la validación al campo correcto y se eliminó el snackbar redundante.

---

## [Mobile 1.16.5+15] — 2026-10-04

### Fixed

- **Mobile — Selectores de color/ícono sin nombre accesible (DT-075)**: los círculos de color de categorías y metas de ahorro, y el selector de ícono de categorías, no tenían ningún texto alternativo para lectores de pantalla — solo eran identificables viéndolos. Se agregó `Semantics` con el nombre en español de cada color (ej. "Rojo", "Verde") y de cada ícono (ej. "Carrito de compras").

---

## [Mobile 1.16.4+14] — 2026-10-04

### Fixed

- **Mobile — Targets táctiles menores a 44x44px (DT-074)**: los selectores de color de categorías y metas de ahorro (círculos de 32-36px) y el selector de ícono de categorías eran difíciles de tocar con precisión. Se amplió el área táctil a 44x44px sin cambiar el tamaño visual.

---

## [Mobile 1.16.3+13] — 2026-10-03

### Changed

- **Mobile — Skeletons en listas (DT-073)**: las pantallas de gastos, ingresos, gastos fijos, ahorros, gastos compartidos y miembros del hogar mostraban un spinner centrado al cargar, en vez de un esqueleto con la forma del contenido final (como ya tenía el dashboard). Se generalizó `ListSkeleton`, reduciendo el salto de layout al llegar los datos.

---

## [Mobile 1.16.2+12] — 2026-10-03

### Fixed

- **Mobile — Errores de red mostrados sin mapear (DT-072)**: 13 pantallas mostraban el mensaje técnico crudo de la excepción (`SocketException`, `DioException`, etc.) cuando fallaba una carga, en vez de un mensaje amigable — y varias no ofrecían forma de reintentar sin salir de la pantalla. Se agregó `ErrorStateView`, reusado en todas, con mensaje genérico, botón de reintento, y el detalle técnico visible solo en modo debug.

---

## [Mobile 1.16.1+11] — 2026-10-03

### Fixed

- **Mobile — Colores semánticos hardcodeados en vez de tema (DT-071)**: cada pantalla repetía literales hex (`Colors.red[700]`, `Colors.green[700]`, etc.) para distinguir gastos/ingresos/ahorros/compartidos/vencimientos, en vez de leerlos del tema de la app — mismo origen que causó el bug de color del botón Cafecito (DT-069). Se centralizaron en un `ThemeExtension` (`AppSemanticColors`) con valores que ahora coinciden exactamente con la paleta oficial de categorías (antes eran aproximaciones de Material a esos mismos colores).

---

## [1.22.0 / Mobile 1.16.0+10] — 2026-10-02

### Added

- **Aviso de novedades al entrar (DT-068)**: mensaje emergente con las novedades de la última versión, disparado automáticamente para usuarios que todavía no lo vieron — sin tener que ir a buscar la sección de Novedades manualmente. Web: modal al cargar cualquier página logueada, usando el mismo mecanismo de `localStorage` que ya mostraba el badge "Nuevo" en el sidebar (una sola fuente de verdad). Mobile: diálogo al entrar al dashboard, comparando contra la versión guardada en el dispositivo.

### Fixed

- **Mobile — Color del botón "Invitame un Cafecito" (DT-069)**: usaba un naranja (`#FF5C00`) en vez del violeta de marca (`#7C64BF`) que sí tenía la versión web. Corregido y fijado explícitamente para que no dependa del tema del dispositivo.

---

## [1.21.0 / Mobile 1.16.0+9] — 2026-10-01

### Added

- **Dashboard — Ocultar montos (DT-065)**: nuevo botón de ojo en el header del dashboard que oculta el balance, gastos, ingresos, ahorro, proyección, comprometido del mes que viene, distribución por categoría y últimos movimientos. Útil para usar la app en público sin exponer los montos a cualquiera que mire la pantalla. La preferencia se recuerda en el dispositivo (no se sincroniza entre dispositivos). Disponible en web y mobile.

---

## [Mobile 1.16.0+8] — 2026-10-01

### Fixed

- **Ingresos — No se podía guardar un ingreso con un grupo de categoría sin subcategorías**: un tester reportó que al elegir el grupo "Sueldo" (sin subcategorías propias) aparecía "Seleccioná una categoría" y no había forma de completar el guardado, ni siquiera creando una subcategoría nueva. Dos causas combinadas:
  - El formulario de ingresos siempre exigía elegir una subcategoría, pero el modelo de Ingresos sí permite usar un grupo directamente como categoría (a diferencia de Gastos). Ahora, si el grupo elegido no tiene subcategorías, se usa el grupo mismo como categoría.
  - El provider de categorías de ingresos no se invalidaba al crear una categoría nueva desde la pantalla de Categorías (sí se invalidaba el de Gastos desde junio, pero no el de Ingresos), así que una subcategoría recién creada no aparecía sin reiniciar la app.
  - Corregida también la edición de un ingreso cuya categoría ya es un grupo directo (el selector de grupo quedaba vacío al abrir la edición).
- **Gastos — Aviso cuando un grupo no tiene subcategorías**: como medida preventiva, si el usuario elige un grupo de gastos sin subcategorías se muestra un aviso explicando que hay que crear una desde Categorías, en vez de un selector vacío sin explicación. El backend ya evita este caso para grupos nuevos (ver v1.20.2), esto cubre grupos viejos que hayan quedado sin subcategoría.

---

## [1.20.2] — 2026-09-30

### Fixed

- **Categorías — Grupo de gastos sin subcategoría quedaba invisible al cargar un gasto**: `get_expense_categories` solo devuelve subcategorías (D-011), así que un grupo nuevo sin ninguna subcategoría no aparecía en el selector de categorías. Ahora, al crear un grupo de gastos, se crea automáticamente una subcategoría "General" lista para usar. No afecta a Ingresos, que no tenía esta restricción.
- **Registro — Nombre de usuario con espacios**: la validación de backend ya rechazaba espacios correctamente, pero no había ningún aviso visible antes de intentarlo. Se agregó un texto de ayuda en el formulario web.
- **Mi Cuenta — Eliminar cuenta y datos**: la página pública `/account-deletion/` ahora también explica cómo eliminar datos puntuales (gastos, ingresos, categorías, metas, gastos fijos) sin eliminar la cuenta completa, como exige Google Play junto con la eliminación total.

### Mobile

- **Versión mostrada en "Acerca de"**: mostraba 1.13.0 en vez de la versión real de la app. Corregido.
- **Registro — Nombre de usuario con espacios**: el formulario no validaba el formato en el cliente y, si el registro fallaba, siempre mostraba "Error al crear la cuenta." sin indicar el motivo real. Ahora valida el formato antes de enviar y muestra el mensaje específico que devuelve el servidor.

---

## [1.20.1] — 2026-09-27

### Added

- **Gastos — Aviso de vínculo a gasto fijo existente en el preview (DT-055, beta)**: al marcar una fila como Fijo o Cuota en la importación de resúmenes, si ya existe un gasto fijo con ese nombre el preview lo muestra antes de confirmar ("Se vincula a tu gasto fijo existente"), en lugar de que el usuario recién se entere después de importar.

---

## [1.20.0] — 2026-09-27

### Added

- **Gastos — Tipo de gasto en la importación de resúmenes (DT-055, beta)**: cada fila del preview de importación ahora tiene un selector de tipo (Puntual / Fijo / Cuota). El sistema sugiere "Cuota" si detecta el patrón "Cuota X/Y" en la descripción y "Fijo" si el comercio coincide con una lista de servicios conocidos (Netflix, Spotify, streaming, telefonía, etc.) — la sugerencia siempre queda a confirmación del usuario, nunca se aplica sola.
  - Al confirmar una fila Fijo o Cuota, si ya existe un gasto fijo con ese mismo nombre se registra el pago sobre el existente en vez de crear uno duplicado.
  - Si no existe, se crea el gasto fijo automáticamente — con la cantidad de cuotas y el número de cuota actual para los pagos en cuotas.
  - Sigue marcada como **Beta**: probada solo con resúmenes Visa Macro del Banco Macro.

---

## [1.19.0] — 2026-09-25

### Added

- **Gastos — Importación de resúmenes bancarios (DT-055, beta)**: nueva pantalla `/expenses/import/` para subir un resumen de tarjeta en PDF (Visa Macro) y cargar los gastos en bloque en lugar de uno por uno. El sistema parsea el PDF, arma un preview editable por fila (fecha, descripción, monto, moneda, categoría) y solo confirma los gastos que el usuario revisa y aprueba. Funcionalidad marcada como **Beta** en la UI: el parser fue probado únicamente contra resúmenes Visa Macro.
  - Sugerencia automática de categoría por historial del usuario (misma descripción ya categorizada antes) y por nombre para filas de impuestos.
  - Impuestos de sellos/IIBB/IVA/DB.RG se agrupan en una sola fila "Impuestos tarjeta", excluida por defecto.
  - Modal para crear una subcategoría — o un grupo nuevo si hace falta — sin salir de la pantalla de importación.
  - Filas en dólares piden la cotización del día (precompletada automáticamente) antes de permitir confirmar la importación.
  - Detección de gastos duplicados contra los ya cargados (misma fecha, descripción y monto), excluidos por defecto en el preview.
  - Si el usuario cierra la pestaña a mitad de categorizar, el progreso se guarda localmente y se restaura al volver a subir el mismo resumen.
  - Mensajes de error detallados por fila si alguna no se pudo importar al confirmar.

---

## [1.18.0] — 2026-07-02

### Added

- **Dashboard — Semáforo de urgencia en gastos fijos pendientes (DT-063)**: los chips de gastos fijos pendientes ahora se ordenan por proximidad al vencimiento y muestran una etiqueta contextual ("Hoy", "Mañana", "En X días", "Vencido") con colores rojo/ámbar/gris. Se agregó `days_until_due` en la API (`/api/v1/dashboard/`) y se actualizó el `PendingRecurringCard` en mobile. Sin cambios de modelo ni migraciones.

### Fixed

- **Gastos — Doble depósito en meta de ahorro al editar**: al editar un gasto vinculado a una meta, el depósito se volvía a aplicar sin revertir el anterior. Corregido: el form ahora diferencia creación de edición, ajusta solo la diferencia si cambia el monto, revierte el depósito si se quita la meta, y mueve el saldo si se cambia de meta. El dropdown de "Destino de ahorro" ahora también pre-selecciona la meta actual al editar.
- Dos tests con fechas hardcodeadas que fallaban el primer día de cada mes o al cambiar de mes.

---

## [1.17.0 / Mobile 1.16.0] — 2026-06-25

### Added

- **Dashboard — Comprometido del mes que viene (DT-057)**: nueva tarjeta que suma los gastos fijos activos (incluye cuotas en curso) y los compara contra el ingreso fijo esperado, mostrando cuánto quedaría libre. El monto de cada recurrente se infiere de su último pago/cobro registrado; los que nunca se pagaron se listan aparte como "sin monto estimado" para no subestimar el total. Solo se calcula para el período actual. Disponible en web y mobile vía nuevos campos en `/api/v1/dashboard/`.

---

## [Mobile 1.15.1] — 2026-06-15

### Fixed

- **Mobile — Selector de ícono al crear categoría**: faltaba la UI para elegir ícono; se creaba siempre con un valor fijo no perteneciente al catálogo. Ahora se muestra un grid con los 42 íconos de `CATEGORY_ICON_CHOICES` y se envía el seleccionado.
- **Mobile — Categoría nueva no aparecía al crear un gasto**: el provider de categorías del formulario de gasto (`categoriesProvider`) no se invalidaba al crear una categoría, solo al borrarla. Quedaba cacheada la lista vieja hasta reiniciar la app.
- **Mobile — Íconos de categorías creadas desde la web no se veían en la app**: el mapeo de íconos comparaba sin el prefijo `bi-` (ej. `'house'`) pero el backend guarda `bi-house`; ningún ícono coincidía nunca. Corregido y centralizado en `core/utils/category_icons.dart`.

---

## [1.16.0] — 2026-06-14

### Added

- **Mobile — Proyección de cierre de período**: el dashboard móvil ahora muestra el banner de proyección entre el card de balance y los botones rápidos. La lógica es idéntica a la web: gasto diario promedio × días totales del período financiero. Se muestra solo en el período actual con al menos 3 días de gastos y respeta el `financial_month_start_day` del usuario.
- **API — Campos de proyección en `/api/v1/dashboard/`**: el endpoint devuelve `projection_available` (bool), `projected_expense` y `projected_balance` (strings o null). Lógica server-side con `get_financial_period()` reutilizada de la vista web.

---

## [1.15.0] — 2026-06-14

### Added

- **Web — Modo oscuro**: toggle en el menú de usuario que persiste entre sesiones vía `localStorage`. Bootstrap 5.3 `data-bs-theme="dark"` maneja el 90% de los colores; el resto (sidebar, card-header, colores hardcodeados) tiene overrides en `main.css`. Script anti-FOUC en `<head>` para que el tema correcto se aplique antes de que el browser pinte el primer frame.
- **Dashboard — Proyección de cierre de período**: si estás en el período actual y llevás al menos 3 días con gastos, el dashboard muestra una estimación de cuánto gastarás al cierre basada en el ritmo diario promedio. Se muestra junto al balance, en rojo o verde según el resultado proyectado.

### Fixed

- **Web — Dark mode, consistencia visual**: corrección sistemática de colores hardcodeados en 17 templates y 2 archivos JS que no se adaptaban al tema oscuro. Incluye `bg-light` → `bg-body-secondary`, `text-dark` → `text-body`, links de sort de tablas, legend fade en gastos, mini progress bars, y colores de Chart.js (donut border, centerText, grid lines).
- **Web — Dark mode, tablas**: `table-light` en `thead`/`tbody`/`tfoot` y `table-secondary` en filas de categoría de Gastos Compartidos quedaban con fondo blanco y texto negro en dark mode. Resuelto con overrides CSS quirúrgicos. `.app-main table` recibe `color: var(--bs-body-color)` para eliminar el negro heredado de Bootstrap en columnas sin clase explícita.
- **Web — Dark mode, progress bar**: eliminado `background-color: #e9ecef` inline en la barra de umbral del dashboard; Bootstrap aplica el color correcto vía `--bs-progress-bg` según el tema.
- **Web — Botón Cafecito**: color actualizado de naranja (`#ff5c00`) a violeta (`#7c64bf`) para coincidir con la identidad visual de la plataforma. Aplica en sidebar y perfil.

---

## [1.14.0] — 2026-06-13

### Added

- **Gastos e Ingresos — Cotización USD automática**: al seleccionar dólar como moneda, el campo de cotización se rellena automáticamente con el precio de venta del dólar oficial (vía dolarapi.com). El valor se cachea 15 minutos para no martillar la API. El usuario puede editarlo libremente si necesita usar otro tipo de cambio.
- **Gastos e Ingresos — Referencia de valor guardado**: al editar un registro en USD, se muestra el valor de cotización original junto al timestamp de la última cotización oficial, para no perder la referencia histórica.

---

## [1.13.5] — 2026-06-13

### Fixed

- **Web — Accesibilidad**: agrega skip-link ("Saltar al contenido principal") visible al foco, para usuarios que navegan con teclado o lectores de pantalla.
- **Web — Accesibilidad**: reemplaza `<h6>` del offcanvas móvil por `<p class="h6">` para no interrumpir la jerarquía de headings antes del `<h1>` del contenido.
- **Web — Seguridad**: agrega header `Permissions-Policy` en producción desactivando APIs del navegador no usadas (cámara, micrófono, geolocalización, pagos, USB, Bluetooth, FLoC).

---

## [1.13.4] — 2026-06-12

### Fixed

- **Web — Performance**: favicon reducido de 632 KB a 1.5 KB (versión 32×32 px). Se agrega además `apple-touch-icon` de 192×192 px para pantallas de inicio en móvil.
- **Web — SEO**: agregados `meta description`, Open Graph y Twitter Cards en la landing. Creados `/robots.txt` y `/sitemap.xml` para que Google sepa qué indexar.
- **Web — UX**: páginas de error `404` y `500` personalizadas en español con diseño de la app y link para volver.
- **Web — Contenido**: corregidos errores ortográficos en la landing — "Vé" → "Ve", "olvidés" → "olvides", "CSV" → "Excel".

---

## [1.13.3] — 2026-06-08

### Fixed

- **CI — Django Checks**: silenciado el warning `axes.W006` en producción. El bloqueo por username sin IP es intencional en Render (el proxy envía `127.0.0.1` para todos los usuarios). El check `--fail-level WARNING` lo trataba como error y rompía el pipeline.

---

## [1.13.2] — 2026-06-08

### Changed

- **Web — Sidebar**: se eliminó el ítem "Novedades" del sidebar y se movió a la sección de "Mi Perfil" como card independiente.

### Fixed

- **Web — Favicon**: la pestaña del browser ahora muestra el ícono de la app en lugar del ícono genérico del browser.

---

## [1.13.1] — 2026-06-08

### Fixed

- **CI**: resueltos 18 warnings de `drf_spectacular` que rompían el check `--deploy` — type hints en serializers, guard `swagger_fake_view` en ViewSets, `@extend_schema` en APIViews, `ENUM_NAME_OVERRIDES` para `Currency`.
- **App móvil — Login**: pantalla negra al ingresar credenciales incorrectas — el router ahora usa `refreshListenable` en lugar de recrear el `GoRouter` en cada cambio de estado de auth.
- **App móvil — Login**: detección de errores 401/429 mejorada — se chequea `DioException.response.statusCode` directamente en lugar de parsear strings.
- **Auth — Axes**: bloqueo cambiado de `[ip_address, username]` a solo `[username]` para evitar que el proxy de Render (que pasa todas las IPs como `127.0.0.1`) bloquee a todos los usuarios al mismo tiempo.

### Added

- **Auth**: aviso de intentos restantes antes del bloqueo — a partir del segundo intento fallido se muestra cuántos intentos quedan antes de que la cuenta se bloquee, tanto en la web como en la app móvil.

---

## [1.13.0] — 2026-06-07

### Added

- **App móvil — Soporte offline**: el dashboard y los gastos sirven datos cacheados cuando no hay conexión. Un banner visible indica al usuario que está viendo datos guardados.
- **App móvil — Testing**: suite de 51 tests — unit tests de providers (auth, dashboard, expenses, recurring) y widget tests (BalanceCard, EmptyState, PendingRecurringCard, DashboardSkeleton, LoginScreen).

### Fixed

- **App móvil — Gastos Fijos**: la card del dashboard ahora se muestra siempre, con ícono verde cuando todos los gastos están pagados y naranja cuando hay pendientes o vencidos.
- **App móvil — Gastos Compartidos**: se verifica que existan miembros del hogar antes de permitir crear un gasto compartido.

### Chore

- **App móvil — Release**: application ID `app.controlgastos`, nombre "Control de Gastos", versión `1.12.0+1`, keystore configurado, App Bundle generado listo para Play Store.

---

## [1.12.0] — 2026-06-06

### Added

- **Sección "Acerca de"**: nueva sección con la versión de la app, el sitio web y los datos de contacto del desarrollador (Nicolás Kachuk). Disponible en la web (tarjeta en "Mi perfil") y en la app móvil (pantalla propia accesible desde Configuración).

---

## [1.11.0] — 2026-06-06

### Added

- **App móvil — Ahorros**: nueva sección completa — lista de metas con barra de progreso, detalle con historial de movimientos, formulario de creación/edición con selector de ícono y color, y registro de depósitos/retiros desde diálogos rápidos. Acceso directo desde el dashboard junto a Compartidos y Categorías.
- **API — Paginación**: se aplicó la clase de paginación configurable (`page_size` real) a `ExpenseViewSet`, `IncomeViewSet`, `RecurringExpenseViewSet`, `RecurringIncomeViewSet`, `HouseholdMemberViewSet`, `SharedExpenseViewSet` y `SavingViewSet`, extendiendo el fix aplicado a `CategoryViewSet` para evitar truncar resultados a 50 ítems en cualquier endpoint.

---

## [1.10.0] — 2026-06-06

### Added

- **App móvil — Gastos Fijos**: pantalla completa con lista (activos/inactivos), estados por color, marcar como pagado, crear/editar/eliminar.
- **App móvil — Categorías**: CRUD completo desde la app — crear grupos y subcategorías con selector de color e ícono, eliminar con confirmación.
- **App móvil — Tema**: modo claro/oscuro/automático con persistencia en `SharedPreferences`, configurable desde Ajustes.
- **App móvil — Animaciones**: transiciones fade + slide entre pantallas (GoRouter `pageBuilder` + `CustomTransitionPage`).
- **App móvil — Skeleton loaders**: el dashboard reemplaza el spinner de carga por una vista previa animada de su layout.
- **App móvil — Empty states**: pantallas de gastos, ingresos y compartidos muestran estados vacíos con ilustración y acción para crear el primer registro.
- **App móvil — Indicador de actualización**: el dashboard muestra "Actualizado hace X minutos" y confirma con un mensaje al refrescar manualmente (pull-to-refresh).
- **App móvil — Formularios de gasto/ingreso**: rediseño visual — monto destacado, íconos por campo, secciones agrupadas y color real de cada categoría en los selectores.
- **App móvil — Login**: aclaración de que el campo de usuario acepta tanto el email como el nombre de usuario.

### Fixed

- **App móvil — Conexión a producción**: el APK release no podía conectarse a la API por falta del permiso `INTERNET` en `AndroidManifest.xml` (Flutter lo agrega automáticamente solo en builds debug).
- **API — Categorías**: el endpoint ignoraba el parámetro `page_size`, devolviendo siempre las primeras 50 categorías y ocultando grupos y subcategorías en la app móvil cuando el usuario tenía más de 50.

---

## [1.9.0] — 2026-06-05

### Added

- **API REST v1**: nueva capa de API construida con Django REST Framework y autenticación JWT (SimpleJWT).
- **Auth API**: endpoints `POST /api/v1/auth/token/`, `POST /api/v1/auth/token/refresh/`, `POST /api/v1/auth/register/`, `GET/PUT /api/v1/auth/me/`.
- **Endpoints base**: `CategoryViewSet`, `ExpenseViewSet`, `IncomeViewSet`, `SavingViewSet` — CRUD completo con filtros por mes/año.
- **Endpoints avanzados**: `RecurringExpenseViewSet` (con actions `mark_paid` y `pending`), `RecurringIncomeViewSet` (con actions `mark_received` y `pending`), `SharedExpenseViewSet`, `HouseholdMemberViewSet`.
- **Dashboard API**: `GET /api/v1/dashboard/?month=M&year=Y` — retorna balance, totales, gastos por categoría, ahorros, recurrentes pendientes y últimas transacciones.
- **Documentación API**: Swagger UI disponible en `/api/v1/docs/` via drf-spectacular.
- **CORS**: `django-cors-headers` configurado para desarrollo mobile (emulador Android `10.0.2.2`).
- **App móvil Flutter**: MVP funcional para Android con Dashboard, Gastos, Ingresos, Gastos Compartidos y Settings.

---

## [1.8.0] — 2026-06-03

### Added

- **Gastos Fijos**: campo "¿En qué cuota estás?" para declarar cuotas ya pagadas antes de empezar a registrar en la app — el badge de progreso parte desde el número correcto.
- **Gastos Fijos**: selector de categoría con búsqueda en tiempo real (Tom Select).
- **Categorías**: selector de color libre — paleta de 10 colores rápidos + picker nativo del browser para cualquier color hex.
- **Categorías**: preview en tiempo real de ícono, color y nombre en el formulario de creación y edición.
- **Categorías**: íconos de grupos y subcategorías en el listado muestran el color asignado a cada categoría.
- **Categorías**: tooltips con el nombre de cada ícono al hacer hover en la grilla de selección.

### Fixed

- **Categorías**: eliminar un grupo con subcategorías hijas mostraba un `ProtectedError` técnico al usuario — ahora muestra un mensaje claro con la lista de subcategorías y bloquea la acción antes de confirmar.
- **Categorías**: eliminar una subcategoría con gastos u otros registros asociados mostraba un mensaje incorrecto ("tiene subcategorías") — ahora el mensaje es preciso ("tiene gastos, ingresos u otros registros asociados").

---

## [1.7.1] — 2026-06-03

### Added

- **Tour**: ampliado con dos pasos nuevos — Ingresos y Gastos Fijos.
- **Tour**: textos de todos los pasos actualizados con más detalle.

### Fixed

- **Tour**: cache busting en `tour.js` para evitar que el navegador sirva una versión desactualizada tras el reset.

---

## [1.7.0] — 2026-06-03

### Added

- **Dashboard**: botón "Excel" que exporta el resumen del período activo — balance, gastos por categoría e ingresos por categoría en formato `.xlsx`.
- **Reporte Anual**: nueva sección accesible desde el sidebar con tabla comparativa de los 12 meses del año (Ingresos / Gastos / Ahorro / Balance / % Gastado).
- **Reporte Anual**: cada mes con datos es clickeable y navega al dashboard de ese mes.
- **Reporte Anual**: exportación a `.xlsx` con colores diferenciados por balance positivo/negativo y meses sin datos.
- **Reporte Anual**: selector de año dinámico basado en el primer año con datos del usuario.

### Fixed

- **Gastos / Ingresos**: ícono del botón de exportación unificado a `bi-file-earmark-excel` para consistencia con el resto de la app.

---

## [1.6.0] — 2026-06-01

### Added

- **Gastos Compartidos**: nueva sección para registrar quién pagó qué en el hogar. CRUD completo con descripción, categoría, monto (ARS/USD) y pagador.
- **Gastos Compartidos**: tabla estilo planilla con columnas dinámicas por persona — ícono `—` cuando no pagó, monto en rojo cuando sí.
- **Gastos Compartidos**: agrupación por categoría con subtotales por grupo y fila de total general del período.
- **Gastos Compartidos**: panel de resumen superior con total gastado por cada persona en el período.
- **Gastos Compartidos**: filtro por mes y año operativo.
- **Gastos Compartidos**: exportación a `.xlsx` con formato planilla (header, grupos, subtotales, total general en azul oscuro).
- **Gastos Compartidos**: CRUD de miembros del hogar (sin cuenta propia en la app).
- **Sidebar**: nueva entrada "Gastos Compartidos" bajo PLANIFICACIÓN.

---

## [1.5.2] — 2026-06-01

### Added

- **Gastos / Ingresos**: el panel "Ver resumen" recuerda si estaba abierto o cerrado — la preferencia se persiste en localStorage y sobrevive navegación y recarga.
- **Landing**: sección "Mirá cómo funciona" con screenshots reales de la app (Dashboard, Gastos, Metas de Ahorro, Gastos Fijos) en layout imagen + texto alternado.
- **Landing**: lightbox al hacer click en cada screenshot — se abre a pantalla completa sobre fondo oscuro, se cierra con click, fondo o Escape.
- **Login**: enlace "¿Querés ver cómo funciona?" debajo de "Crear cuenta" para usuarios no registrados.

### Removed

- **Gastos / Ingresos**: eliminados los filtros de monto mínimo y monto máximo por baja utilización.

---

## [1.5.1] — 2026-05-31

### Added

- **Gastos**: gráfico de barras "Gastos por día" en el panel "Ver resumen" cuando hay un mes seleccionado. Click en una barra filtra la tabla a los gastos de ese día exacto.
- **Gastos**: donuts de "Por tipo de gasto" y "Por método de pago" con leyenda de colores, reemplazando las listas de progress bars anteriores.

---

## [1.5.0] — 2026-05-31

### Added

- **Mi cuenta**: campo "Inicio del mes financiero (día)" — configurá el día en que empieza tu período (1-28, default 1).
- **Dashboard**: gastos e ingresos del período se calculan sobre el rango financiero configurado (ej: del 10/05 al 09/06 si el inicio es día 10).
- **Dashboard**: el texto "Día X de Y" debajo de la barra de progreso es clickeable y lleva a Mi Perfil. Muestra "(período financiero)" cuando el inicio es distinto al día 1.

---

## [1.4.9] — 2026-05-30

### Added

- **Dashboard**: alerta visual (amarilla/roja) cuando los gastos superan el umbral configurado por el usuario. La barra de progreso cambia de color según el umbral.
- **Mi cuenta**: campo "Umbral de alerta (%)" en preferencias (default 80). Configurable entre 1 y 100.
- **Gastos / Ingresos**: el campo cotización USD se pre-completa con el último valor usado por el usuario al seleccionar USD en el formulario.

---

## [1.4.8] — 2026-05-30

### Added

- **Ingresos Fijos**: nuevo módulo `apps/recurring_income` para modelar ingresos periódicos (sueldo, alquiler, freelance mensual). CRUD completo con estados por mes (cobrado/pendiente/vencido).
- **Ingresos Fijos**: botón "Registrar cobro" pre-completa el formulario de ingreso con categoría y descripción. El cobro queda vinculado al ingreso fijo via FK.
- **Ingresos Fijos**: toggle para ocultar/mostrar inactivos, igual que Gastos Fijos.
- **Sidebar**: nueva entrada "Ingresos Fijos" bajo PLANIFICACIÓN.

---

## [1.4.7] — 2026-05-30

### Added

- **Gastos Fijos**: soporte para gastos en cuotas — campos opcionales "Cantidad de cuotas" y "Mes de inicio". Al registrar el último pago, el gasto se desactiva automáticamente.
- **Gastos Fijos**: badge de progreso en la lista ("cuota 3/12") visible en gastos con cuotas definidas.
- **Gastos Fijos**: inactivos ocultos por defecto con toggle "Mostrar inactivos (N)" en el header de la tabla.

---

## [1.4.6] — 2026-05-22

### Added

- **Gastos**: gráfico de línea "Acumulado del mes" en el panel "Ver resumen", visible cuando hay un mes específico filtrado. Muestra el gasto acumulado día a día con tooltip por día.
- **General**: cache busting en todos los archivos JS estáticos via `?v={{ APP_VERSION }}` — evita que el browser sirva versiones desactualizadas tras un deploy.

---

## [1.4.5] — 2026-05-22

### Added

- **Gastos**: donut chart de distribución por grupo en el panel "Ver resumen". Agrupa por categoría de primer nivel (no subcategoría). Segmentos < 3% se fusionan en "Otros".
- **Gastos**: leyenda por grupo con dot de color sincronizado, porcentaje, monto y barra de ranking horizontal. Click en un ítem filtra la tabla al grupo.
- **Gastos**: card de leyenda scrolleable con fade inferior indicador de contenido oculto.
- **Gastos**: tipo de gasto y método de pago en el resumen ahora muestran porcentaje y barra de progreso, ordenados por monto descendente.

---

## [1.4.4] — 2026-05-21

### Added

- **Ingresos**: desglose por categoría en panel "Ver resumen" del período.
- **Ingresos**: filtros de monto mínimo y máximo en la lista.

---

## [1.4.3] — 2026-05-21

### Added

- **Gastos**: desglose por categoría individual en el panel "Ver resumen", ordenado por monto descendente con nombre del grupo padre.
- **Gastos**: filtros de monto mínimo y máximo en la fila de filtros de la lista.
- **Gastos**: método de pago y tipo de gasto siempre visibles en el formulario (sin collapse).
- **Gastos**: vista de detalle muestra siempre método de pago y tipo, con link "Completar" cuando están vacíos.

---

## [1.4.2] — 2026-05-21

### Added

- **Dashboard**: botones de editar y eliminar en cada fila de últimas transacciones, sin salir del dashboard.
- **Dashboard**: links "Ver gastos" y "Ver ingresos" en el header de últimas transacciones, filtrados al período actual.
- **Dashboard**: puntos del gráfico de evolución clickeables — navegan al dashboard de ese mes.

---

## [1.4.1] — 2026-05-21

### Added

- **Gastos / Ingresos**: headers de tabla clickeables para ordenar por Fecha, Categoría, Descripción o Monto. Clic repetido invierte la dirección. El header activo muestra un chevron indicador.
- **Formulario Gasto / Ingreso**: campo de búsqueda sobre el picker de categorías — filtra en tiempo real ocultando los botones que no coinciden y colapsa grupos vacíos. Incluye botón `×` para limpiar.

---

## [1.4.0] — 2026-05-21

### Added

- **Categorías**: búsqueda en tiempo real independiente por sección — campo dentro de cada card (Gastos / Ingresos) que filtra grupos y subcategorías por nombre sin request al servidor.
- **Categorías**: botón `×` para limpiar el campo de búsqueda.
- **Categorías**: los grupos de sistema se redujeron a uno por tipo — "Sin clasificar" (Gastos) y "Sueldo" (Ingresos). Ambos permiten agregar subcategorías de usuario.

### Fixed

- **Categorías**: el link "Agregar subcategoría" ahora aparece también en grupos de sistema.

---

## [1.3.0] — 2026-05-21

### Added

- **Dashboard**: navegación por período con flechas `‹` `›` — todos los KPIs, distribución y gastos fijos responden al mes seleccionado. La flecha derecha y el botón "Hoy" solo aparecen cuando no se está en el mes actual.
- **Dashboard**: card de Ahorro integrada en la fila de KPIs junto a Gastos e Ingresos, con total acumulado, barra de progreso y cantidad de metas activas.
- **Dashboard**: cards de Gastos e Ingresos clickeables (link a lista filtrada por mes).
- **Dashboard**: badges de gastos fijos pendientes debajo de la barra de progreso.
- **Dashboard**: barra de balance muestra día del mes y monto disponible restante.
- **Gastos**: búsqueda por nombre de categoría y grupo además de descripción (Q filter).
- **Gastos**: botón duplicar precarga todos los campos del gasto original en el formulario.
- **Gastos**: filtros de método de pago y tipo siempre visibles (eliminado el collapse "Más filtros").
- **Gastos**: estado vacío diferencia entre sin datos y sin resultados para filtros activos.
- **Ingresos**: paridad con Gastos — duplicar, modal de eliminación con confirmación, búsqueda por categoría/grupo, estado vacío diferenciado, fecha en `d/m/Y`, grupo visible sobre el badge.
- **General**: botón "← Volver" contextual en todas las listas (Gastos, Ingresos, Ahorro, Gastos Fijos, Categorías) — visible solo cuando hay referrer del mismo dominio.

### Fixed

- **General**: mensajes de error en formularios de depósito y movimiento de ahorro unificados al patrón estándar de la app.

---

## [1.2.1] — 2026-05-21

### Fixed

- **Dashboard**: ícono del widget Gastos cambiado de `bi-exclamation-triangle` a `bi-arrow-up-circle`.
- **Dashboard**: la barra de progreso y el texto "Gastaste el X% de tus ingresos" ya no aparecen cuando no hay ingresos registrados en el mes — se muestra un mensaje explicativo en su lugar.
- **Dashboard**: las últimas 5 transacciones ahora muestran el ícono y nombre de categoría de cada movimiento.
- **General**: el botón flotante `+` ahora apunta a la acción correcta según la sección activa — Ingresos, Ahorro, Gastos Fijos o Categorías — en lugar de siempre crear un Gasto.
- **General**: al intentar guardar un Gasto o Ingreso sin seleccionar categoría, aparece el mensaje "Seleccioná una categoría." debajo del grid y desaparece al seleccionar.
- **General**: el botón de submit ya no queda bloqueado en "Procesando..." cuando la validación del formulario falla en el cliente.
- **General**: el botón Cancelar usa el mismo estilo (`btn-outline-secondary` con ícono `×`) en todos los formularios.
- **General**: las fechas en Gastos Fijos y Mi Perfil se mostraban en inglés ("May 2026") — corregido a español y formato numérico (`d/m/Y`).
- **General**: el toast de confirmación mostraba el guion como escape unicode — corregido cambiando el encoding del data attribute.

---

## [1.2.0] — 2026-05-18

### Added

- **Categorías**: el selector de grupo padre filtra automáticamente al elegir el tipo — al seleccionar Gasto solo aparecen grupos de gasto, al seleccionar Ingreso solo grupos de ingreso. Implementado via `CategoryTypeSelect` (widget con `data-type` en cada `<option>`) y `category_form.js` (archivo externo para cumplir con CSP).

### Fixed

- **Categorías**: "Agregar subcategoría" ya no aparece en grupos de Sistema.
- **Categorías**: la validación de nombres duplicados detecta correctamente conflictos con categorías de Sistema y entre categorías del propio usuario.

---

## [1.1.1] — 2026-05-17

### Fixed

- **Categorías**: el botón flotante de nuevo gasto ya no aparece en la pantalla de categorías.
- **Categorías**: cada grupo muestra el contador de subcategorías `(N)` en el encabezado.
- **Categorías**: "Agregar subcategoría" ya no aparece en grupos de Sistema — esos grupos no son editables por el usuario.
- **Categorías**: la validación de nombres duplicados ahora detecta correctamente conflictos con categorías de Sistema y entre categorías del propio usuario. Había un bug silencioso donde `category_type` se resolvía antes de que el campo `type` fuera validado, dejando la query con tipo vacío.

---

## [1.1.0] — 2026-05-17

### Added

- **Novedades**: historial pre-lanzamiento agrupado en desplegable colapsable para no sobrecargar la pantalla.

### Fixed

- **Montos**: todos los campos de monto ahora usan formato argentino (coma decimal, punto de miles) — `1.234,50` — en Gastos, Ingresos y Ahorro. El placeholder mostraba `0.00` con punto, ahora muestra `0,00`.
- **Auth**: GET directo a `/users/logout/` redirigía con 403 en Django 5.x — ahora redirige al login.
- **Templates**: `{% endblock content %}` incorrecto en `privacy.html` causaba 500 en producción para usuarios no autenticados.

---

## [1.0.0] — 2026-05-13

### Added

- **Lanzamiento v1.0** — primera versión estable con todas las funciones principales: dashboard, gastos, ingresos, ahorro, categorías, gastos fijos, tour interactivo y verificación de email.

---

## [0.32.0] — 2026-05-13

### Added

- **Tour interactivo** — al acceder al dashboard por primera vez, Shepherd.js guía al usuario por las secciones clave: Dashboard, Gastos, botón de Nuevo Gasto, Ahorro y Categorías. El tour se puede relanzar desde Mi Perfil → "Ver tour de nuevo". Cubre RL-008.

### Fixed

- **`/terms/` y `/privacy/` vacíos para usuarios logueados** — los templates usaban `{% block auth_content %}` que solo se renderiza para usuarios no autenticados. Cambiado a `{% block content %}` con navbar condicional: muestra "Ir al dashboard" si está logueado y "Iniciar sesión / Crear cuenta" si no.
- **Tour en mobile** — en viewport < 768px el sidebar está oculto. Los pasos del tour que apuntaban a elementos del sidebar ahora usan `attachTo: null`, haciendo que Shepherd centre el popup en pantalla en lugar de posicionarlo en coordenadas 0,0.

---

## [0.31.0] — 2026-05-12

### Added

- **Smoke tests post-deploy** — GitHub Action (`.github/workflows/smoke.yml`) que se dispara en cada push a `main` y verifica que `/healthz/`, `/`, `/users/login/`, `/users/register/`, `/terms/` y `/privacy/` responden 200 en producción. Requiere el secret `PRODUCTION_URL` con la URL de Render. Cierra P1.

---

## [0.30.0] — 2026-05-12

### Added

- **Email de bienvenida** — al verificar el email, el usuario recibe un mensaje de bienvenida con tips de uso: cómo registrar gastos, crear categorías, armar presupuestos y usar metas de ahorro. Cubre RL-007.

---

## [0.29.0] — 2026-05-12

### Added

- **`render.yaml` versionado** — configuración declarativa de Render en el repositorio: servicio web, DB PostgreSQL, variables de entorno y healthcheck. Elimina dependencia de configuración manual en la UI de Render. Cierra P0.

### Fixed

- **Docs email unificados** — el README mencionaba Resend como proveedor de email. Actualizado para reflejar Brevo API como único proveedor transaccional (reset, verificación, feedback). Cierra P0.

---

## [0.28.0] — 2026-05-12

### Added

- **Confirmación de email** — al registrarse, el usuario recibe un email con un link para verificar su cuenta. El link usa un token firmado válido por 7 días que se invalida automáticamente tras ser usado. Cubre RL-005.
- **Banner de verificación pendiente** — usuarios con email sin verificar ven un aviso persistente en el encabezado con un botón para reenviar el email de verificación.

---

## [0.27.0] — 2026-05-13

### Added

- **Backup automático de DB** — GitHub Action con cron diario (03:00 UTC) que hace `pg_dump` de PostgreSQL y sube el archivo a Cloudflare R2. Retención indefinida en el free tier (10GB). Cubre RL-006.

---

## [0.26.0] — 2026-05-11

### Added

- **Términos y condiciones** — página pública en `/terms/` con condiciones de uso, responsabilidades y derecho a eliminar cuenta. Cubre RL-003.
- **Política de privacidad** — página pública en `/privacy/` con detalle de datos recopilados, uso, almacenamiento y cookies. Cubre RL-004.
- **Checkbox de aceptación** — el formulario de registro ahora requiere aceptar los términos y condiciones antes de crear la cuenta.
- **Links legales en footer** — la landing, términos y privacidad incluyen links a ambas páginas en el footer.

---

## [0.25.0] — 2026-05-11

### Added

- **Recuperar contraseña** — flujo completo para resetear la contraseña desde el login. El usuario ingresa su email, recibe un link por email (válido 24 horas) y elige una nueva contraseña. Cubre RL-001.
- **Email via Brevo** — los emails transaccionales ahora se envían via Brevo API HTTP, reemplazando Resend que requería dominio propio verificado. Render Free bloquea SMTP; la API HTTP no tiene esa restricción. Cubre DT-001.

---

## [0.24.0] — 2026-05-11

### Added

- **Dashboard — widget de Gastos Fijos** — nuevo card que muestra cuántos gastos fijos fueron pagados sobre el total activo del mes, con barra de progreso y badge de vencidos. El color del card refleja el estado: verde (todos pagados), rojo (hay vencidos), azul (en curso). Solo visible si el usuario tiene gastos fijos activos. Cubre DT-009.

### Fixed

- **Gastos Fijos — tooltips en íconos de estado** — los íconos de pagado, pendiente, vencido e inactivo ahora muestran tooltips de Bootstrap al hacer hover, reemplazando el `title` nativo del browser. Cubre DT-010.

---

## [0.23.0] — 2026-05-10

### Added

- **Gastos Fijos** — nueva sección para registrar servicios, impuestos, cuotas y cualquier gasto mensual recurrente. Cada gasto fijo muestra su estado (pagado ✅, pendiente ⏰, vencido ❗) y el último pago registrado.
- **Registrar pago desde Gastos Fijos** — el botón "Registrar pago" pre-completa el formulario de gasto con la categoría y descripción del gasto fijo, y al guardar redirige de vuelta a la lista de gastos fijos con el estado actualizado.
- **Resumen del mes** — barra de progreso que muestra cuántos gastos fijos fueron pagados sobre el total activo del mes corriente.

### Fixed

- **Toast post-pago** — el mensaje de confirmación ahora se muestra correctamente al volver a la lista de gastos fijos tras registrar un pago.
- **Mensaje duplicado al eliminar** — se eliminó el banner inline que duplicaba el toast de confirmación en toda la app.

---

## [0.22.0] — 2026-05-10

### Added

- **Gastos e Ingresos — exportación CSV** — nuevo botón para descargar el historial del período actual como archivo CSV, respetando los filtros aplicados. Cubre DT-008.

---

## [0.21.0] — 2026-05-10

### Added

- **Categorías — reordenamiento manual de grupos** — los grupos de categorías ahora se pueden arrastrar para cambiar su orden de visualización. El orden persiste en base de datos. Cubre DT-006.

---

## [0.20.0] — 2026-05-10

### Added

- **Categorías — grupos colapsables** — cada grupo puede expandirse y contraerse haciendo clic en el encabezado. El estado de cada grupo persiste en localStorage entre visitas.

### Changed

- **Gastos — orden de columnas en la tabla** — las columnas se reordenaron a Fecha → Categoría → Descripción → Monto para priorizar el clasificador principal sobre el detalle.

---

## [0.19.0] — 2026-05-10

### Added

- **Gastos e Ingresos — búsqueda por texto en el listado** — nuevo campo "Buscar" en el formulario de filtros de ambos listados. Filtra por descripción (sin distinción de mayúsculas) y se puede combinar con los demás filtros existentes (mes, año, categoría, etc.).

---

## [0.18.0] — 2026-05-10

### Fixed

- **Sidebar mobile — comportamiento en rotación y navegación** — el offcanvas mobile ahora se cierra automáticamente al tocar un link de navegación. Al rotar el dispositivo de portrait a landscape, el offcanvas y su backdrop se limpian correctamente sin bloquear la interfaz.

---

## [0.17.0] — 2026-05-10

### Added

- **Tests — cobertura de mensajes toast en CRUD** — se agregaron tests de integración que verifican los mensajes de confirmación al crear, editar y eliminar registros en Gastos, Categorías y Ahorro. Se corrigió el test de eliminación de Ingresos que no aserteaba el contenido del mensaje. Cubre DT-004 de la deuda técnica registrada.

### Docs

- **DECISIONS.md** — se registraron los ítems de deuda técnica no registrada: DT-004 (resuelto), DT-005 (sidebar mobile), DT-006 (orden de categorías), DT-007 (búsqueda por texto), DT-008 (exportación CSV).

---

## [0.16.0] — 2026-05-10

### Added

- **Dashboard — selector de año en evolución mensual** — nuevo selector en el encabezado del gráfico. Al elegir un año anterior se muestran los 12 meses completos; para el año actual, enero hasta el mes en curso. Los años disponibles se calculan desde el primer año con datos del usuario.

### Changed

- **Healthz — throttle migrado a Django cache** — el rate limiting de `/healthz/` deja de usar un `dict` en memoria y pasa a `django.core.cache`. Comportamiento idéntico con `LocMemCache`; para escalar a múltiples workers solo se cambia el backend a Redis sin tocar la lógica.

---

## [0.15.0] — 2026-05-10

### Added

- **Badge de Novedades dinámico** — la versión ya no está hardcodeada en el JS. Se inyecta desde el servidor via context processor `app_version` → `window.APP_VERSION`. El badge "Nuevo" se actualiza automáticamente con cada deploy sin tocar código JS.

### Changed

- **Novedades — texto accesible con contexto de sección** — cada item ahora indica en qué parte de la app ocurrió el cambio (ej: "Gastos: el monto ya no aparece vacío...") y usa lenguaje sin términos técnicos.

---

## [0.14.0] — 2026-05-10

### Fixed

- **Feedback — sin confirmación visual tras envío** — los mensajes Django (`messages.success`) no se renderizaban en ningún lado. Se inyectan ahora como `window.DJANGO_MESSAGES` en `base.html` y `initSessionToasts()` los consume disparando `showToast()`. Aplica a toda la app, no solo feedback.
- **Feedback — error de validación persiste al escribir** — el mensaje "Este campo es obligatorio" permanecía visible mientras el usuario escribía. Se limpia al detectar contenido vía evento `input`.
- **Feedback — round-trip innecesario con campo vacío** — el form se enviaba al servidor mostrando "Procesando..." sin validar primero. Ahora el JS intercepta el submit, previene el envío si el textarea está vacío y mantiene el foco en el campo.

---

## [0.13.0] — 2026-05-10

### Added

- **Mi Cuenta — eliminar cuenta** — nueva sección "Zona de peligro" en el perfil con confirmación antes de borrar. Elimina el usuario y todos sus datos en cascada, cierra la sesión y redirige al login.

### Fixed

- **Mi Cuenta — último acceso en hora local** — se aplicaba `date` en UTC. Corregido con `|localtime` para convertir a `America/Argentina/Buenos_Aires` antes de formatear.

---

## [0.12.0] — 2026-05-09

### Changed

- **Categorías — selector de color visual** — reemplazado `input[type=color]` nativo del browser por grilla de 10 círculos predefinidos (igual que Ahorro). Paleta definida en `CATEGORY_COLOR_CHOICES` en `constants.py`. El color se pre-carga correctamente al editar.
- **Categorías — copy del botón** — "Nuevo Grupo" renombrado a "Nueva Categoría" para que coincida con el formulario al que lleva.
- **Mi Cuenta — nombre y apellido no se pre-cargan** — el template renderizaba `<input>` manualmente con `{{ form.first_name.value }}`, que devuelve cadena vacía si el campo no fue completado nunca. Corregido usando `{{ form.first_name }}` para delegar el render al widget del form, que vincula correctamente el valor de la instancia.

---

## [0.11.0] — 2026-05-09

### Fixed

- **Ingresos — total del período mostraba $0** — el contexto usaba `total_amount` pero el template leía `total`. Renombrado.
- **Ingresos — categorías vacías en formularios y listado** — `get_income_categories` filtraba solo subcategorías (`parent__isnull=False`), pero las categorías de ingreso del sistema son de un solo nivel. Ahora retorna todas las INCOME sin restricción de parent.
- **Categorías de ingreso no visibles en `/categories/`** — `_build_full_tree` excluía grupos del sistema sin subcategorías. Corregido incluyendo todos los grupos.
- **Ahorro — monto objetivo vacío al editar** — `SavingForm` no vinculaba `target_amount` desde la instancia al ser un campo fuera de `Meta`. Corregido seteando `initial` en `__init__`.
- **Ahorro — color sin pre-seleccionar al editar** — `icon` y `color` son `ChoiceField` declarados fuera de `Meta`; Django no los vincula automáticamente. Corregido en `__init__`.
- **Ahorro — copy "Antes de crearla" en modo edición** — corregido con `{% if is_edit %}`.

---

## [0.10.0] — 2026-05-09

### Fixed

- **Monto vacío al editar gasto/ingreso** — `CurrencyFormMixin` reemplazaba el campo `amount` con `ARSDecimalField` sin preservar el valor de la instancia, dejando el campo vacío en edición. Corregido pasando `instance.amount` como `initial` al nuevo campo.
- **Resumen sin "Sin clasificar"** — el panel "Ver resumen" ignoraba los gastos sin tipo/método asignado. Ahora incluye una fila "Sin clasificar" con el monto restante cuando corresponde.

---

## [0.9.0] — 2026-05-09

### Added

- **Sidebar mobile** — en pantallas pequeñas el sidebar se abre como offcanvas (Bootstrap) desde un botón hamburguesa en el navbar. Comparte la misma navegación que el sidebar desktop via partial `sidebar_nav.html`.
- **Rate limiting en `/healthz/`** — throttle en memoria: máx 10 requests por IP en ventana de 60 segundos, retorna HTTP 429. Sin dependencias extra (D-004).

---

## [0.8.0] — 2026-05-09

### Added

- **Sidebar colapsable** — botón "Contraer/Expandir" que reduce el sidebar a íconos (64px). Estado persistido en `localStorage`. Animación CSS suave (`transition: width/margin-left 0.2s`).

### Fixed

- **Layout sin overflow horizontal** — reemplazado `container-fluid > row` por `div.app-layout` con `display: flex`. El `main` usa `flex: 1 + min-width: 0` en lugar de heredar `100vw` del grid de Bootstrap, eliminando el scroll horizontal espurio.
- **Responsive del main al colapsar sidebar** — el área de contenido ahora se expande correctamente cuando el sidebar se colapsa (64px) y se contrae cuando se expande (280px), en desktop. En mobile el sidebar pasa a `position: relative` y el main ocupa el ancho completo.

---

## [0.7.0] — 2026-05-09

### Corregido

- **Feedback via Resend API HTTP** — el envío de email del formulario de feedback fallaba en Render Free tier porque bloquea conexiones SMTP salientes (puertos 25, 465, 587). Migrado de `send_mail()` a `resend.Emails.send()` via API HTTP (puerto 443). Dependencia `resend` agregada a `requirements/prod.txt`.
- **Cambio de día a las 21hs** — reemplazado `timezone.now().date()` por `timezone.localdate()` en vistas, formularios, utils y modelos. La app ahora usa la fecha local de Argentina (UTC-3) en lugar de UTC.

---

## [0.6.0] — 2026-05-08

### Added
- **Jerarquía de categorías** — modelo grupo → subcategoría con FK self (`parent`). Los gastos se asignan a subcategorías; los grupos son agrupadores visuales (Fases 1–5).
- **Selector agrupado en formularios** — radio buttons de categorías agrupados bajo cabecera de grupo en formularios de gastos e ingresos (Fase 2).
- **Dashboard drill-down** — ranking de categorías expandible por grupo para ver desglose por subcategoría. Donut agrupado por grupo padre (Fase 3).
- **Filtro por grupo en lista de gastos** — selector de grupo + selector dinámico de subcategoría (JS con `data-parent`). La subcategoría tiene prioridad sobre el grupo al filtrar (Fase 4).
- **Mover subcategorías entre grupos** — campo `parent` visible al editar subcategorías; `?parent=<pk>` pre-selecciona el grupo en creación (Fase 5).

### Fixed
- **Constraint de unicidad de categorías** — reemplazada constraint `(name, user, type)` por dos constraints condicionales: una para grupos (`parent IS NULL`) y otra para subcategorías (`parent IS NOT NULL`), permitiendo nombres iguales en grupos y subcategorías distintas.
- **Cambio de día a las 21hs** — reemplazado `timezone.now().date()` por `timezone.localdate()` en todas las vistas, formularios y utils. La app ahora usa la fecha local de Argentina (UTC-3) en lugar de UTC.

### Changed
- "Ranking de Grupos" renombrado a "Ranking de Categorías" en el dashboard.
- Dashboard: distribución de gastos ahora agrupa por grupo padre con fallback a subcategoría para categorías sin jerarquía.

---

## [0.5.0] — 2026-05-04

### Added
- **Formulario de feedback** — sección "Reportar / Sugerir" en el sidebar. Envía email al administrador con tipo de reporte, mensaje y datos del usuario. Implementado en `apps.core` sin modelo de DB (D-010).
- **Gráfico de evolución mensual** — línea con 4 series (Ingresos, Gastos, Ahorro, Balance) desde enero hasta el mes actual. Balance con línea punteada (D-008).
- **Dashboard rediseñado** — Balance como card hero con barra de progreso y comparación porcentual vs mes anterior. Donut + ranking de categorías con scroll.
- **Picker visual de íconos** — selector de íconos con radio buttons en formularios de categorías y metas de ahorro.
- **Filtros avanzados de gastos** — filtro por método de pago y tipo de gasto (fijo/variable) con resumen colapsable.
- **Vinculación gasto → meta de ahorro** — al registrar un gasto se puede seleccionar una meta como destino; el monto se deposita automáticamente.
- **Formato ARS en campos de monto** — acepta coma como separador decimal en formularios.

### Fixed
- CSP: habilitado `unsafe-inline` en `style-src` para styles dinámicos del dashboard (D-009).
- Barra de progreso del balance usa clases Bootstrap en lugar de inline color.
- `format_currency()` centralizado en filtro de template.

---

## [0.4.0] — 2026-03-29

### Removed
- **Módulo de presupuestos** (`apps.budgets`) eliminado por completo — vistas, formularios, admin, templates, fixtures, tests y referencias en dashboard/sidebar/perfil (D-007).

---

## [0.3.0] — 2026-03-08

### Added
- **Rate limiting** con django-axes: 5 intentos fallidos → bloqueo 2 horas. Página `account_locked` dedicada.
- **Headers de seguridad** — HSTS, CSP, X-Frame-Options, SESSION/CSRF cookies seguras en prod.
- **Logging estructurado** — eventos de seguridad, performance (RequestTimingMiddleware) y errores.
- **Error tracking** con Sentry (prod).
- **Comando `generate_secret_key`** — genera SECRET_KEY segura con opción `--env-format`.
- **Comando `axes_status`** — muestra y limpia intentos de login fallidos.
- **Comando `view_logs`** — consulta logs por tipo (security, error, app).
- **Healthcheck** `/healthz/` — verifica DB y retorna 200/503.
- **Índices compuestos** en Expense, Income, Saving, Category para queries frecuentes.
- **Constraints de DB** en Category: `system_category_no_user`, `user_category_requires_user`.

### Fixed
- `alert_threshold` del User se usa como default en cada Budget (D-003).
- Income: unificado filtrado de fechas con `get_month_date_range_exclusive`.
- Login redirige al dashboard en lugar de categories.
- Eliminado `MEDIA_ROOT` sin definir y comentarios muertos.

### Changed
- Sidebar: "Configuración" → "Mi cuenta".
- "Nuevo Gasto" estandarizado en toda la UI.

---

## [0.2.0] — 2026-02-17

### Added
- **Metas de ahorro** (`apps.savings`) — crear metas con objetivo y fecha límite, registrar depósitos y retiros, seguimiento de progreso porcentual, auto-completado al llegar al objetivo.
- **Multimoneda** — soporte ARS/USD con tipo de cambio configurable. `amount_ars` calculado en Python via `CurrencyMixin.save()` (D-001).
- **Dashboard** — balance mensual, comparación con mes anterior, últimas transacciones, distribución de gastos por categoría.
- **Categorías personalizadas** — CRUD de categorías por usuario, iconos y colores, tipos Gasto/Ingreso.
- **Paginación** en listados de gastos, ingresos y metas.
- **CI/CD** con GitHub Actions — lint, tests, coverage ≥80%, security checks, django-checks, collectstatic, deploy a Render.
- **Pre-commit hooks** — Ruff, ruff-format, detect-secrets, validaciones de whitespace.
- **Scripts de backup** (`backup_db.ps1`, `restore_db.ps1`) para uso futuro con acceso externo a PostgreSQL.

### Changed
- Arquitectura: mixins unificados en `core/views.py` (`UserOwnedListView`, `UserOwnedCreateView`, etc.).
- Separación de settings en `base.py`, `dev.py`, `prod.py`.

---

## [0.1.0] — 2026-01-15

### Added
- Proyecto inicial Django 5.2 / Python 3.12.
- Autenticación — registro, login, logout, perfil de usuario.
- CRUD de gastos con fecha, descripción, monto y categoría.
- CRUD de ingresos.
- Categorías de sistema predefinidas (`seed_categories`).
- Deploy inicial a Render (Free tier) con PostgreSQL.
- SQLite en desarrollo, PostgreSQL en producción.
