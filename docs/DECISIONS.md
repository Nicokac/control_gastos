# Decisiones de Diseño

Este documento registra decisiones técnicas y de producto tomadas conscientemente,
junto con su justificación. El objetivo es evitar que futuras auditorías las marquen
como issues pendientes.

---

## Índice

| Entrada | Tema | Nota |
|---|---|---|
| [D-001](#d-001--amount_ars-calculado-en-python-no-generatedfield) | amount_ars calculado en Python (no GeneratedField) |  |
| [D-002](#d-002--expense_type-y-payment_method-visibles-en-formulario-de-gastos) | expense_type y payment_method visibles en formulario de gastos | `expense_type` se eliminó después (migración `expenses/0013`) |
| [D-003](#d-003--alert_threshold-global-definido-en-user-no-en-budget) | alert_threshold global definido en User, no en Budget |  |
| [D-004](#d-004--healthz-con-rate-limiting-en-memoria) | healthz con rate limiting en memoria |  |
| [D-005](#d-005--healthz-devuelve-503-cuando-la-db-no-está-disponible) | healthz devuelve 503 cuando la DB no está disponible |  |
| [D-006](#d-006--categorylistview-no-extiende-userownedlistview) | CategoryListView no extiende UserOwnedListView |  |
| [D-008](#d-008--evolución-mensual-enero--mes-actual-no-12-meses-fijos) | Evolución mensual: enero → mes actual (no 12 meses fijos) |  |
| [D-007](#d-007---eliminacion-completa-del-modulo-de-presupuestos) | Eliminacion completa del modulo de Presupuestos | Completada |
| [D-009](#d-009--csp-permite-unsafe-inline-en-style-src) | CSP permite unsafe-inline en style-src |  |
| [D-010](#d-010--feedback-via-gmail-smtp-sin-app-ni-modelo-propio) | Feedback via Gmail SMTP, sin app ni modelo propio | Reemplazada por D-013 y luego por Brevo (DT-108) |
| [D-011](#d-011--jerarquía-de-categorías-grupo--subcategoría-fk-self) | Jerarquía de categorías: grupo → subcategoría (FK self) |  |
| [D-012](#d-012--timezonelocaldate-en-lugar-de-timezonenowdate) | timezone.localdate() en lugar de timezone.now().date() |  |
| [D-013](#d-013--feedback-api-http-de-resend-en-lugar-de-smtp) | Feedback: API HTTP de Resend en lugar de SMTP | Reemplazada: el email hoy sale por Brevo (DT-108, D-020) |
| [D-014](#d-014--deudas-técnicas) | Deudas técnicas | DT-001 a DT-020 |
| [D-016](#d-016--enhancements-relevados-por-qa--dashboard) | Enhancements relevados por QA — Dashboard | DT-021 a DT-028 |
| [D-017](#d-017--enhancements-relevados-por-qa--gastos) | Enhancements relevados por QA — Gastos | DT-029 a DT-095 y DT-108 |
| [D-015](#d-015--deudas-técnicas-descartadas) | Deudas técnicas descartadas | Sub-serie DTD-XXX |
| [D-017](#d-017--arquitectura-de-infraestructura-en-producción) | Arquitectura de infraestructura en producción |  |
| [D-016](#d-016--roadmap-de-lanzamiento-público) | Roadmap de lanzamiento público |  |
| [D-018](#d-018--gastos-compartidos-modelo-sin-cuenta-para-el-miembro) | Gastos Compartidos: modelo sin cuenta para el miembro |  |
| [D-019](#d-019--notificaciones-push-diseño-y-fase-a-registro-de-token) | Notificaciones push: diseño y Fase A (registro de token) |  |
| [D-020](#d-020--dominio-propio-controldegastosar-y-cuentas-de-terceros-del-proyecto) | Dominio propio (controldegastos.ar) y cuentas de terceros del proyecto |  |
| [D-021](#d-021--feedback-de-testers-de-la-prueba-cerrada-de-google-play-14-días-14-reportes) | Feedback de testers de la prueba cerrada de Google Play (14 días, 14 reportes) | DT-096 a DT-118 |

La deuda técnica (`DT-XXX`) está repartida en las secciones marcadas en la columna Nota, en orden de número. Para encontrar una entrada, buscar `### DT-NNN` (o `### DTD-NNN` para las descartadas).

Hay dos entradas con el número D-016 y dos con D-017: se numeraron por separado en su momento. No se renumeran porque otras entradas y commits las citan así.

---

## D-001 — amount_ars calculado en Python (no GeneratedField)

**Issue relacionada:** H-004  
**Fecha:** 2026-03-08  
**Estado:** ✅ Decisión tomada

### Contexto
`amount_ars` es un campo calculado en `CurrencyMixin.save()` que convierte el monto
original a ARS usando el `exchange_rate`. Django 5.x introdujo `GeneratedField` que
permitiría calcularlo directamente en la DB.

### Decisión
Mantener el cálculo en Python via `CurrencyMixin._calculate_amount_ars()`.

### Justificación
- El proyecto no usa `bulk_update()` ni `QuerySet.update()` en ningún path de negocio.
- La migración a `GeneratedField` requeriría un refactor profundo de `CurrencyMixin`,
  nuevas migraciones, y cambios en tests.
- El riesgo de desincronización es teórico en el contexto actual del proyecto.

### Riesgo aceptado
Si en el futuro se introduce `bulk_update()` o `bulk_create()` sin pasar por `save()`,
`amount_ars` podría quedar desincronizado. Mitigación: documentar en cada uso de
bulk ops que deben recalcular `amount_ars` manualmente.

---

## D-002 — expense_type y payment_method visibles en formulario de gastos

**Issue relacionada:** EX-003  
**Fecha:** 2026-03-08  
**Estado:** ✅ Decisión tomada

### Contexto
`expense_type` (Fijo/Variable) y `payment_method` (Efectivo/Débito/Crédito/Transferencia)
son campos opcionales en el formulario de gastos. La auditoría sugirió moverlos a una
sección colapsada por ser de "power user".

### Decisión
Mantenerlos visibles en el formulario principal.

### Justificación
- Ya existe un resumen colapsable en `expense_list` que muestra subtotales por tipo y método.
- Ya existen filtros en `expense_list` que los usan.
- El valor analítico justifica su presencia: permiten segmentar gastos fijos vs variables
  y analizar comportamiento por método de pago.
- Moverlos a sección colapsada reduciría su adopción sin beneficio real de UX.

**Nota (2026-06-14):** `expense_type` fue eliminado por completo del modelo, no solo reubicado. Ver commit `b57d2b7`.

---

## D-003 — alert_threshold global definido en User, no en Budget

**Issue relacionada:** EX-004  
**Fecha:** 2026-03-08  
**Estado:** ✅ Implementado (Fase 17 — tarea 17-10)

### Contexto
`alert_threshold` existe tanto en `User.profile` (global) como en cada `Budget`
(por presupuesto). La auditoría detectó ambigüedad sobre cuál prevalece.

### Decisión
El `alert_threshold` del `User` es el valor global por defecto. El de cada `Budget`
es un override por presupuesto. Si `Budget.alert_threshold` está en su valor default,
se usa el del `User`.

### Implementación
`BudgetForm.__init__()` usa `user.alert_threshold` como valor inicial del campo,
permitiendo al usuario sobreescribirlo por presupuesto. El `Budget.alert_threshold`
almacena el valor efectivo para ese presupuesto específico.

---

## D-004 — healthz con rate limiting en memoria

**Issue relacionada:** H-007  
**Fecha:** 2026-03-08 / Implementado 2026-05-09  
**Estado:** ✅ Implementado

### Contexto
`/healthz/` es una ruta pública que ejecuta una query a la DB en cada request.
Sin rate limiting podría usarse para amplificar carga sobre la DB.

### Decisión
Throttle simple en memoria en `config/urls.py`: máximo 10 requests por IP en ventana de 60 segundos. Retorna HTTP 429 si se supera el límite.

### Justificación
- Sin dependencias extra (usa `defaultdict` + `time.monotonic()`).
- Render Free ya aplica rate limiting externo; esto es una segunda capa liviana.
- `django-axes` está orientado a login, no a endpoints públicos.
- El health checker de Render (`User-Agent: Render/1.0`) queda excluido del throttle — llama cada 5 segundos y un 429 hace que Render mate el proceso.

**Actualización (2026-11-18, v1.35.3):** la exclusión por `User-Agent` se podía falsificar y dejaba el throttle sin efecto. Ahora el throttle se aplica solo a los requests que traen `CF-Connecting-IP` (todo el tráfico de internet pasa por Cloudflare, que pone ese header y rechaza a quien lo falsifica, ver DT-119), y lo que llega sin él (el health check de Render, directo a la instancia) queda exento. Se eligió esto en vez de throttlear también al health check porque, si Cloudflare dejara de estar delante de Render, todo compartiría el contador de `127.0.0.1` y un atacante podría provocar 429 al health check y reinicios en loop; con este criterio, en ese escenario se pierde el throttle pero no la disponibilidad.

### Riesgo aceptado
El dict en memoria se resetea con cada restart del proceso (Render Free reinicia frecuentemente). No persiste entre workers si se escala horizontalmente — aceptable para el contexto actual.

## D-005 — healthz devuelve 503 cuando la DB no está disponible

**Issue relacionada:** H-003, H-007  
**Fecha:** 2026-03-08  
**Estado:** ✅ Decisión tomada

### Contexto
Se detectaron 11 errores 503 en `logs/error.log` para `/healthz/` el 2026-03-07.
La auditoría los marcó como problema a investigar.

### Conclusión
El comportamiento es correcto. Los 503 ocurren cuando la DB no está disponible
(cold start de Render Free, o durante `flush` de DB en desarrollo). El endpoint
captura la excepción y retorna 503 con el mensaje de error — exactamente lo esperado.

### Decisión
No se agrega rate limiting a `/healthz/`. El endpoint es liviano (1 query),
Render Free aplica rate limiting externo, y agregar throttling añadiría
complejidad sin beneficio real en el contexto actual.

### Riesgo aceptado
En teoría un atacante podría usar `/healthz/` para amplificar carga sobre la DB.
En la práctica, el Free tier de Render limita el tráfico entrante antes de llegar
a Django.

## D-006 — CategoryListView no extiende UserOwnedListView

**Issue relacionada:** RE-003  
**Fecha:** 2026-03-08  
**Estado:** ✅ Decisión tomada

### Contexto
La auditoría sugirió que `CategoryListView` debería extender `UserOwnedListView`
del core para consistencia. `UserOwnedListView` aplica `UserOwnedQuerysetMixin`
que filtra automáticamente por `user=request.user`.

### Decisión
Mantener `CategoryListView` con `LoginRequiredMixin` + `ListView` directamente.

### Justificación
- `CategoryListView.get_queryset()` incluye categorías del sistema (sin usuario)
  además de las del usuario — `UserOwnedQuerysetMixin` sobreescribiría este comportamiento.
- `CategoryUpdateView` y `CategoryDeleteView` tienen su propio `get_queryset()`
  que filtra por `user` y `is_system=False` — lógica específica que no encaja
  en el mixin base.
- Forzar la herencia introduciría complejidad (override de get_queryset en subclase)
  sin beneficio real de DRY.

---

## D-008 — Evolución mensual: enero → mes actual (no 12 meses fijos)

**Fecha:** 2026-05-03
**Estado:** ✅ Decisión tomada

### Contexto
El gráfico de evolución mensual en el dashboard necesitaba definir su rango de tiempo.
Las opciones eran: últimos N meses, año completo (12 meses fijos), o enero → mes actual.

### Decisión
Mostrar desde enero del año en curso hasta el mes actual inclusive.
El rango crece mes a mes: en Mayo muestra Ene–May, en Junio muestra Ene–Jun, etc.

### Justificación
- Refleja el año fiscal natural del usuario sin mostrar meses futuros vacíos.
- Evita lógica compleja de "últimos N meses" que cruza años.
- 3 queries fijas (Expense, Income, SavingMovement) independientemente del mes actual.
- Cada query usa agregación por mes en DB (`values("date__month").annotate(Sum)`),
  sin iterar meses en Python.

### Riesgo aceptado
Si el usuario quiere comparar con el año anterior, este gráfico no lo permite.
Queda como mejora futura en una sección de Reportes dedicada.

---

## D-007 - Eliminacion completa del modulo de Presupuestos

**Issue relacionada:** PRD-REMOVE-BUDGETS  
**Fecha:** 2026-03-29  
**Estado:** ✅ Completado

### Contexto
El producto incluia un modulo completo de presupuestos mensuales por categoria
(`apps.budgets`) con integracion en dashboard, navegacion lateral, perfil de usuario
y suite de tests. Se decidio remover la funcionalidad por completo.

### Decision
Eliminar el bloque de Presupuestos de manera total, incluyendo:
- app Django `apps.budgets`
- rutas, vistas, formularios, admin y templates del modulo
- integracion en dashboard y navegacion
- referencias de perfil ligadas a alertas de presupuesto
- fixtures, tests, documentacion y roadmap asociados

### Justificacion
- El modulo no es estructural para el registro de gastos, ingresos, ahorro o categorias.
- No existen otros modelos que dependan de `Budget` mediante claves foraneas entrantes.
- El mayor acoplamiento es de UI, reportes y tests, lo que permite una remocion controlada
  sin redisenar el dominio principal.

### Ejecucion
El plan operativo detallado, con orden de trabajo y archivos alcanzados, queda documentado en:

`docs/archivo/REMOVE_BUDGETS_PLAN.md` (archivado: el plan ya se completó)

### Estado actual
- la UI ya no expone Presupuestos
- `apps.budgets` ya no existe en el repositorio ni en `INSTALLED_APPS`
- fixtures y tests acoplados al modulo fueron retirados o reescritos
- la tabla `budgets_budget` se elimina con la migracion `expenses/0011_drop_budget_table`
- la documentacion ya no menciona el modulo, salvo esta entrada y el plan archivado

---

## D-009 — CSP permite unsafe-inline en style-src

**Fecha:** 2026-05-04
**Estado:** ✅ Decisión tomada

### Contexto
El dashboard usa inline styles para valores dinámicos generados en el template
(ancho del progress bar, height del ranking, color dots de categorías).
La CSP sin `'unsafe-inline'` los bloqueaba en ambos entornos, rompiendo
visualmente la barra de progreso y el scroll del ranking.

Se evaluó migrar a `data-*` + JS, pero `element.style.X = ...` desde JavaScript
también es un inline style y queda igualmente bloqueado por CSP.

### Decisión
Agregar `'unsafe-inline'` a `CSP_STYLE_SRC` en dev.py y prod.py.
El color del progress bar se resuelve con clases Bootstrap (`bg-success/warning/danger`)
para no depender de inline color; el resto de los estilos estáticos permanecen inline.

### Justificación
- App personal sin contenido generado por usuarios — el vector de XSS vía CSS
  es teórico y de impacto mínimo.
- La alternativa correcta (CSS custom properties con nonce) requiere integración
  con django-csp nonce y refactor de templates, complejidad desproporcionada
  para el contexto actual.

### Riesgo aceptado
`unsafe-inline` en `style-src` permite inyección de estilos si existiera XSS,
pero no ejecución de scripts. En una app sin UGC el riesgo es aceptable.

---

## D-010 — Feedback via Gmail SMTP, sin app ni modelo propio

**Fecha:** 2026-05-04
**Estado:** ✅ Implementado

### Contexto
Se necesitaba un formulario de feedback (bugs, mejoras, preguntas) accesible desde
el sidebar que enviara un email al administrador con los datos del reporte.

### Decisión
Implementar como vista en `apps.core` (`FeedbackView`) sin modelo de base de datos.
El reporte se envía directamente por email usando `send_mail()` de Django con el
backend SMTP ya configurado en `email_backend.py`.

### Justificación
- La infraestructura SMTP ya existía (`apply_email_settings`, `EMAIL_HOST`, etc.).
- No se necesita persistencia: el email es suficiente como destino del reporte.
- Agregar un modelo requeriría migraciones y gestión en el admin sin valor adicional.
- En dev, el backend de consola imprime el email en el terminal sin configuración extra.

### Variables de entorno requeridas (prod)
- `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD` — credenciales Gmail SMTP
- `FEEDBACK_EMAIL` — destinatario (default: `kachuknm@gmail.com`)

### Riesgo aceptado
Sin persistencia, los reportes solo existen en la bandeja de entrada del admin.
Si el email falla silenciosamente en producción, el reporte se pierde.
Mitigación: `fail_silently=False` + logging del error + mensaje de error al usuario.

---

## D-011 — Jerarquía de categorías: grupo → subcategoría (FK self)

**Fecha:** 2026-05-07
**Estado:** ✅ Implementado (Fases 1–5)

### Contexto
Las categorías pasaron de ser una lista plana a una jerarquía de dos niveles:
**grupos** (agrupadores visuales, sin parent) → **subcategorías** (las que se asignan
a cada gasto/ingreso, con parent apuntando a un grupo).

### Decisión
Implementar con FK self en `Category.parent = ForeignKey("self", null=True, blank=True)`.
Se decidió limitar a dos niveles (no árbol arbitrario) para simplificar las queries,
los selectores de formulario y la lógica de dashboard.

### Fases implementadas

1. **Modelo**: FK self + `is_subcategory` property + `get_categories_by_group()` + migraciones
2. **Formularios de gastos/ingresos**: selector agrupado con radio buttons bajo cabeceras de grupo
3. **Dashboard**: donut y ranking agrupados por grupo padre (con fallback a subcategoría si no tiene parent)
4. **Filtro de lista de gastos**: filtra por `category__parent_id` (grupo), no por subcategoría
5. **Edición de categorías**: campo `parent` visible al editar subcategorías para mover entre grupos; `?parent=<pk>` en CREATE pre-selecciona el grupo

### Por qué dos niveles

- Los gastos del mundo real se entienden por grupos ("Comida", "Transporte"), no por subcategorías granulares ("Supermercado", "Colectivo").
- Dos niveles cubren el 100% de los casos de uso sin la complejidad de `django-mptt` o `treebeard`.
- `get_categories_by_group()` hace una sola query con `select_related("parent")` — sin N+1.

### Riesgo aceptado (D-011)

Si en el futuro se necesita más de un nivel de jerarquía, la estructura actual de `parent`
solo admite un nivel. Mitigación: la FK self podría extenderse, pero requeriría refactor
de las queries de dashboard y de los selectores.

---

## D-012 — timezone.localdate() en lugar de timezone.now().date()

**Fecha:** 2026-05-08
**Estado:** ✅ Corregido

### Contexto
La app mostraba el día siguiente a partir de las 21:00 hora Argentina. El código usaba
`timezone.now().date()` que devuelve la fecha en UTC. Argentina es UTC-3, por lo que
a las 21:00 local ya son las 00:00 UTC del día siguiente.

### Decisión
Usar `timezone.localdate()` en todo el código de producción que determina "hoy":
vistas, formularios, utils y modelos. `timezone.localdate()` aplica el `TIME_ZONE`
configurado (`America/Argentina/Buenos_Aires`) antes de extraer la fecha.

### Archivos corregidos
- `apps/core/utils.py` — `get_current_month_year()`, `get_years_choices()`
- `apps/expenses/views.py`, `apps/income/views.py`, `apps/reports/views.py`
- `apps/expenses/forms.py`, `apps/income/forms.py`
- `apps/savings/forms.py` — validación de fecha futura
- `apps/savings/models.py` — property `is_overdue`

### Por qué no se tocaron los tests
Los tests usan `timezone.now().date()` para construir datos de prueba (fechas de gastos).
Eso está bien: en el entorno de test la zona horaria no afecta la lógica que se verifica,
y cambiarlos a `localdate()` no aportaría cobertura adicional.

---

## D-013 — Feedback: API HTTP de Resend en lugar de SMTP

**Fecha:** 2026-05-09
**Estado:** ✅ Resuelto

### Contexto
El formulario de feedback (`/feedback/`) fallaba en producción porque Render Free tier
bloquea conexiones salientes en puertos SMTP (25, 465, 587). Se intentaron Gmail SMTP
y Resend SMTP — ambos bloqueados.

### Decisión
Usar la API HTTP de Resend (`resend.Emails.send()`) en lugar del backend SMTP de Django.
La API opera sobre HTTPS (puerto 443), compatible con Render Free.

### Implementación
- `FeedbackView.form_valid()` en `apps/core/views.py` usa `resend.Emails.send()` directamente.
- `RESEND_API_KEY` se lee desde variable de entorno via `settings.RESEND_API_KEY`.
- `DEFAULT_FROM_EMAIL=onboarding@resend.dev` (dominio de prueba de Resend; sin dominio verificado solo se puede enviar al email de la cuenta).
- `FEEDBACK_EMAIL` y `ADMIN_EMAIL` deben coincidir con el email registrado en Resend mientras no se verifique un dominio propio.

### Riesgo aceptado
Sin dominio verificado en Resend, el `from` queda como `onboarding@resend.dev` y el destinatario debe ser el mismo email de la cuenta. Para enviar a cualquier destinatario con remitente propio, verificar un dominio en resend.com/domains.

---

## D-014 — Deudas técnicas

**Fecha:** 2026-05-09 / Actualizado 2026-05-10

### DT-001 — Resend sin dominio verificado

**Estado:** 🚫 Descartado (ver DTD-005)

Sin dominio propio verificado en Resend, el remitente queda fijado en `onboarding@resend.dev` y el destinatario debe coincidir con el email de la cuenta Resend. Para desbloquear envío a cualquier destinatario con remitente propio, verificar un dominio en resend.com/domains y actualizar `DEFAULT_FROM_EMAIL`. No requiere cambios en código.

### DT-002 — Selector de año en gráfico de evolución mensual

**Estado:** ✅ Resuelto (v0.16.0)

El gráfico de evolución ahora incluye un selector de año en el encabezado del card. Al seleccionar un año anterior se muestran los 12 meses completos; para el año actual se muestra enero hasta el mes en curso. Los años disponibles se calculan dinámicamente desde el primer año con datos del usuario.

### DT-003 — healthz: throttle migrado a Django cache

**Estado:** ✅ Resuelto (v0.16.0)

El rate limiting de `/healthz/` se migró de un `dict` en memoria a `django.core.cache`. Con `LocMemCache` (actual) el comportamiento es equivalente pero thread-safe. Para escalar a múltiples workers solo se necesita cambiar `CACHES.BACKEND` a Redis — sin cambios en la lógica del endpoint.

### DT-004 — Tests de integración para mensajes toast en CRUD

**Estado:** ✅ Resuelto (v0.17.0)

Los mensajes toast del framework `django.contrib.messages` generados en operaciones CRUD (crear, editar, eliminar) ahora están cubiertos por tests de integración en todos los módulos:

- **Expenses**: `TestExpenseCreateMessages`, `TestExpenseUpdateMessages`, `TestExpenseDeleteMessages`
- **Income**: `test_create_income_success_adds_success_message`, `test_update_income_adds_success_message`, `test_delete_income_adds_success_message` (corregido: ahora aserta el contenido del mensaje)
- **Categories**: `TestCategoryToastMessages` (Create, Update, Delete)
- **Savings**: `TestSavingToastMessages` (Create, Update, Delete); movimientos ya cubiertos previamente

Los tests usan `follow=True` + `response.context["messages"]` para verificar el mensaje exacto, no solo el status code.

### DT-005 — Sidebar: inconsistencia de comportamiento en mobile

**Estado:** ✅ Resuelto (v0.18.0)

Dos correcciones:
1. **JS — `initMobileOffcanvas()`**: al hacer click en un link dentro del offcanvas mobile, se cierra automáticamente antes de navegar (evitaba que quedara abierto tras cambio de página). Al cruzar el breakpoint md (rotación), se llama `bsOffcanvas.hide()` para limpiar el estado del offcanvas.
2. **CSS**: se agregó una media query `(min-width: 768px)` que oculta el backdrop y el offcanvas mobile cuando el viewport es desktop, previniendo que un backdrop residual bloquee la interfaz tras rotar de portrait a landscape.

### DT-006 — Categorías: orden solo alfabético, sin reordenamiento manual

**Estado:** ✅ Resuelto (v0.21.0)

Las categorías se ordenan alfabéticamente. No hay UI de reordenamiento manual (drag-and-drop o flechas). Evaluar si es necesario según feedback de usuarios.

El problema de scroll en listas largas se resolvió con grupos colapsables (v0.20.0): cada grupo puede expandirse/colapsarse y el estado persiste en localStorage.

### DT-007 — Gastos/Ingresos: sin búsqueda por texto

**Estado:** ✅ Resuelto (v0.19.0)

Se agregó campo `q` en `BaseFilterForm` (heredado por `ExpenseFilterForm` e `IncomeFilterForm`). Los views aplican `description__icontains=q` cuando el parámetro está presente. El campo aparece como primer elemento del formulario de filtros en ambos listados. La búsqueda es case-insensitive y se puede combinar con los demás filtros (mes, año, categoría).

### DT-008 — Exportación de historial (CSV)

**Estado:** ✅ Resuelto (v0.22.0)

Se agregaron `ExpenseExportView` e `IncomeExportView` que heredan de sus respectivas list views para reutilizar la lógica de filtros. La descarga respeta los filtros activos y genera un CSV con BOM (compatible con Excel). Filename con formato `gastos DD.MM.YYYY.csv` / `ingresos DD.MM.YYYY.csv`.

### DT-009 — Dashboard: widget de Gastos Fijos

**Estado:** ✅ Resuelto (v0.23.0)

Widget agregado entre los KPI cards y la distribución de gastos. Muestra pagados/total con barra de progreso y badge de vencidos. Color del card según estado del mes. Solo visible si el usuario tiene gastos fijos activos.

### DT-010 — Gastos Fijos: tooltips con Bootstrap en íconos de estado

**Estado:** ✅ Resuelto (v0.23.0)

Los íconos de estado usan `data-bs-toggle="tooltip"` + `data-bs-title` en lugar de `title` nativo. `initTooltips()` ya existía en `main.js` y se inicializa en `DOMContentLoaded`.

### DT-011 — Ingresos recurrentes

**Estado:** ✅ Resuelto (v1.4.8)

Nuevo módulo `apps/recurring_income` con modelo `RecurringIncome` (nombre, categoría, día esperado de cobro, notas, activo). CRUD completo, lista con toggle de inactivos, estado por mes (cobrado/pendiente/vencido). Botón "Registrar cobro" pre-completa el formulario de Ingreso con categoría y descripción. El cobro queda vinculado via FK `Income.recurring`. Sección "Ingresos Fijos" en sidebar bajo PLANIFICACIÓN. Ver DT-047 para widget pendiente en dashboard.

### DT-012 — Reportes anuales

**Estado:** ✅ Resuelto (v1.7.0)

Vista de reporte anual con comparativa mes a mes: gastos, ingresos, ahorro y balance para cada mes del año. Exportable a xlsx. Complementa el gráfico de evolución mensual del dashboard con una tabla detallada y selector de año. Adicionalmente se agregó exportación xlsx del resumen mensual desde el dashboard.

### DT-013 — Emails transaccionales síncronos en request path

**Estado:** ✅ Resuelto (v1.35.6)

`_send_verification_email`, `_send_welcome_email` y `FeedbackView` hacen llamadas HTTP a Brevo de forma síncrona durante el ciclo de request/response. Si Brevo tarda o falla, el usuario espera hasta el timeout (10s). La solución correcta es una cola de tareas (Celery + Redis, o Django-Q). No se implementa ahora porque Render Free no incluye workers adicionales sin costo extra. Aceptable en MVP con bajo volumen de registros.

**Resolución:** en vez de una cola con worker aparte, `send_in_background` (`apps/core/utils.py`) manda el email desde un `ThreadPoolExecutor` de 2 hilos dentro del mismo proceso de gunicorn. Lo usan la verificación y su reenvío, la bienvenida, el reset web (`BrevoPasswordResetForm`, con el fallback al backend de Django también dentro del hilo) y el reset de la API mobile. Con un solo proceso en Render Free, el problema no era solo la espera de quien se registraba: mientras tanto la app entera quedaba bloqueada. El texto del email se arma antes de pasar al hilo, que no toca la base. Los hilos no son daemon, así que en un reinicio ordenado (deploy) Python espera los envíos en curso; las excepciones se registran con `logger.exception` porque el `Future` las ocultaría. Los tests corren todo sincrónico (`EMAILS_IN_BACKGROUND = False` en un fixture autouse de `conftest.py`), y `test_emails_in_background.py` prueba con el hilo real que el request responde antes de que Brevo termine.

Se descartó una cola en la base procesada por el cron de GitHub Actions, que corre una vez por día y no sirve para verificación ni reset. El feedback (web y API) queda sincrónico a propósito: es poco frecuente y le dice al usuario si el reporte se envió, para que reintente si falló. El resumen semanal también, porque corre en el endpoint del cron y cuenta los envíos.

**Riesgo aceptado:** si el proceso muere de golpe (por ejemplo, por falta de memoria), se puede perder un email en curso. El usuario puede reenviar la verificación o pedir el reset de nuevo.

### DT-014 — `alert_threshold` en User sin funcionalidad activa

**Estado:** ✅ Resuelto (v1.4.9)

Campo `alert_threshold` expuesto en `ProfileForm` y en el template de perfil bajo "Preferencias", junto a moneda principal. En el dashboard, cuando `expense_percentage >= alert_threshold`, aparece una alerta amarilla/roja con link "Cambiar umbral". La barra de progreso cambia a `bg-danger` al superar el umbral y vuelve a `bg-success` cuando está por debajo. El umbral se pasa al contexto del dashboard desde `DashboardView.get_context_data()`.

### DT-015 — Ingresos recurrentes

**Estado:** ✅ Resuelto (v1.4.8) — ver DT-011.

---

### DT-016 — Nombres duplicados entre categorías Sistema y usuario

**Estado:** ✅ Resuelto (v1.1.1)

`CategoryForm.clean_name()` ya validaba duplicados del usuario pero no contra categorías de Sistema. Se corrigieron dos bugs relacionados: (1) `category_type` se resolvía antes de que el campo `type` pasara por `cleaned_data`, dejando la query con tipo vacío; (2) `model.clean()` lanzaba `ValidationError({"user": ...})` pero el form no tiene ese campo, causando `ValueError` en `_post_clean`. Ambos corregidos en `forms.py`. Cobertura agregada en `TestCategoryFormDuplicates`.

### DT-017 — Búsqueda y filtro en Categorías

**Estado:** ✅ Resuelto (v1.3.1)

Campo de búsqueda independiente dentro de cada card (Gastos / Ingresos). Filtra grupos y subcategorías por nombre en tiempo real vía `category_list.js` (compatible con CSP). Incluye botón `×` para limpiar. Los grupos con coincidencia se expanden automáticamente.

### DT-018 — Layout de dos columnas en Categorías con scroll asimétrico

**Estado:** ✅ Resuelto (v1.3.1)

La columna de Gastos suele ser más larga que la de Ingresos. El layout side-by-side hace que al scrollear, la columna de Ingresos quede huérfana arriba. En móvil/pantallas cortas esto desorienta. Opciones: layout de una sola columna con secciones separadas, o scroll independiente por columna. Requiere rediseño del layout.

### DT-019 — Mensajes de error de validación inconsistentes entre formularios

**Estado:** ✅ Resuelto (v1.2.2)

Los formularios de depósito y movimiento de ahorro usaban mensajes genéricos o exponían errores técnicos del form. Estandarizados al patrón `"No pudimos registrar X. Revisá los campos marcados."` que usa el resto de la app.

### DT-020 — Campo "Cotización del dólar" sin valor sugerido al seleccionar USD

**Estado:** ✅ Resuelto (v1.4.9)

Opción B implementada: el `get_initial()` de `ExpenseCreateView` e `IncomeCreateView` busca el último gasto/ingreso en USD del usuario y usa su `exchange_rate` como valor inicial. El campo renderiza el valor en el atributo HTML `value`. En `transaction_form.js`, `toggleExchangeRate()` lee `exchangeRateInput.defaultValue` al habilitar el campo USD y lo copia a `value` si no hay valor actual. El fix es puramente client-side; el backend ya enviaba el dato correctamente.

---

## D-016 — Enhancements relevados por QA — Dashboard

### DT-021 — Dashboard: selector de período (mes/año)

**Estado:** ✅ Resuelto (v1.2.2)

Flechas `‹` `›` en el header del dashboard. La vista lee `?month=X&year=Y` y pasa el período a todos los métodos de datos (balance, recurring, distribución). La flecha derecha y botón "Hoy" solo aparecen fuera del mes actual. No se permite navegar al futuro. El selector de año del gráfico preserva el mes seleccionado vía hidden input.

### DT-022 — Dashboard: cards de Gastos e Ingresos no navegan al detalle

**Estado:** ✅ Resuelto (v1.2.2)

Cards envueltos en `<a>` apuntando a `/expenses/?month=X&year=Y` e `/income/?month=X&year=Y`. Se agregó clase `card-hover` con efecto de elevación al pasar el mouse.

### DT-023 — Dashboard: ranking de categorías sin drill-down

**Estado:** ✅ Resuelto (v1.2.2)

Se agrega `pk` al dict de grupos y subcategorías en `_get_expense_distribution`. El nombre del grupo linkea a `/expenses/?month=X&year=Y&category=<pk>` y cada subcategoría a `/expenses/?month=X&year=Y&subcategory=<pk>`.

### DT-024 — Dashboard: card de Ingresos sin variación vs. mes anterior

**Estado:** ✅ Resuelto (v1.2.2)

El card de Gastos muestra variación porcentual vs. el mes anterior. El card de Ingresos mostraba texto estático "Ingresos estables" sin comparativa cuantitativa. La lógica de variación ya estaba implementada para Gastos. Se aplicó la misma lógica al card de Ingresos: muestra badge verde/rojo con porcentaje, "Sin variación vs [mes]" si es exactamente 0%, o nada si no hay datos del mes anterior.

### DT-025 — Dashboard: ausencia de widget de ahorro y metas

**Estado:** ✅ Resuelto (v1.2.2)

Card de Ahorro integrada en la fila de KPIs junto a Gastos e Ingresos (layout 3 columnas). Muestra total acumulado, barra de progreso global y cantidad de metas activas. Siempre visible — muestra "Sin metas activas" cuando no hay ninguna.

### DT-026 — Dashboard: gráfico de evolución mensual no configurable

**Estado:** ✅ Resuelto (v1.4.2)

Los puntos del gráfico de evolución son clickeables y navegan al dashboard de ese mes (`?month=M&year=Y`). El cursor cambia a pointer al hacer hover. El tooltip incluye el texto "Click para ver ese mes". El selector de año ya existía; el cambio de rango por meses (3/6/12) queda como mejora futura de baja prioridad.

### DT-027 — Dashboard: ausencia de widget de gastos fijos pendientes

**Estado:** ✅ Resuelto (v1.2.2)

El widget de Gastos Fijos ya existía con resumen numérico. Se extendió para mostrar los badges de cada gasto pendiente con nombre y día de vencimiento. Los vencidos se muestran en rojo, los pendientes en gris. La lógica de estado se calcula en la view y se pasa como `recurring_pending`.

### DT-028 — Dashboard: barra de progreso sin contexto temporal

**Estado:** ✅ Resuelto (v1.2.2)

La barra de balance muestra "Gastaste el X% de tus ingresos" sin indicar en qué día del mes estamos. Resuelto agregando "Día 21 de 31" junto al balance disponible, usando `today.day` y el filtro `|date:"t"` de Django.

---

## D-017 — Enhancements relevados por QA — Gastos

### DT-029 — Mes financiero personalizado por fecha de cobro

**Estado:** ✅ Resuelto (v1.5.0)

Campo `financial_month_start_day` (1-28, default 1) en el modelo `User`, expuesto en `ProfileForm` y en el template de perfil. Nueva función `get_financial_period(month, year, start_day)` en `core/utils.py` que calcula el rango [start_day del mes, start_day del mes siguiente). El dashboard usa ese rango para calcular gastos, ingresos y balance. El texto "Día X de Y" refleja los días transcurridos dentro del período financiero y muestra "(período financiero)" cuando el inicio es distinto a 1. El texto es clickeable y navega a Mi Perfil.

### DT-030 — Gastos: búsqueda dentro del picker de categorías

**Estado:** ✅ Resuelto (v1.4.1)

Input de búsqueda encima del grid de categorías en los formularios de Gasto e Ingreso. Filtra en tiempo real ocultando los botones que no coinciden y colapsa el grupo entero si no queda ninguna subcategoría visible. Incluye botón `×` para limpiar. Lógica en `initCategorySearch()` dentro de `transaction_form.js`, compatible con CSP.

### DT-030 — Gastos: duplicar un gasto existente

**Estado:** ✅ Resuelto (v1.2.2)

Botón "Duplicar" en cada fila de la lista que abre el formulario con `?duplicate=<pk>`. El `get_initial` del `ExpenseCreateView` detecta el parámetro y precarga categoría, descripción, monto, moneda, cotización, método de pago y tipo.

### DT-031 — Gastos: estado vacío no distingue filtros activos vs. mes sin datos

**Estado:** ✅ Resuelto (v1.2.2)

Se agrega `has_active_filters` al contexto (detecta q, category, subcategory, payment_method, expense_type). El template muestra "No hay gastos que coincidan con los filtros aplicados." con botón "Limpiar filtros" cuando hay filtros activos, y el mensaje original con "Registrar primer gasto" cuando el mes genuinamente no tiene datos.

### DT-032 — Gastos: búsqueda de texto no opera sobre nombre de categoría

**Estado:** ✅ Resuelto (v1.2.2)

El filtro `q` usa un `Q` combinado que opera sobre `description`, `category__name` y `category__parent__name`. El mismo patrón se aplicó a Ingresos en la misma versión.

### DT-033 — Gastos: campos "Método de pago" y "Tipo" ocultos bajo "Opciones avanzadas"

**Estado:** ✅ Resuelto (v1.2.2)

Eliminado el collapse "Más filtros". Los campos de método de pago y tipo se movieron como columnas inline dentro de la fila de filtros del formulario de lista.

### DT-034 — Gastos: eliminación requiere navegar a página separada

**Estado:** ✅ Resuelto (v1.2.2)

Modal Bootstrap reutilizable con un único form cuyo `action` se actualiza via `data-delete-url` al abrir. La lógica JS vive en `expense_list.js` (externo, compatible con CSP). El mismo patrón se aplicó a Ingresos en v1.2.2 (ver DT-039).

### DT-035 — Gastos: ordenamiento por columnas

**Estado:** ✅ Resuelto (v1.4.1)

Headers Fecha, Categoría, Descripción y Monto son clickeables en las listas de gastos e ingresos. Parámetros `?order_by=<campo>&dir=<asc|desc>`. El header activo muestra un chevron indicando dirección. Clic repetido invierte el orden. Implementado via template tag `sort_url` en `currency_filters.py` que construye la URL preservando los filtros activos.

### DT-036 — Gastos: paginación sin salto directo a página

**Estado:** ✅ Resuelto (v1.4.4)

Input numérico + botón en el componente `pagination.html` para saltar directamente a cualquier página. Solo visible cuando hay más de 2 páginas. Preserva todos los filtros activos via hidden inputs. Prev/next ahora también muestran estado disabled en los extremos.

### DT-037 — Gastos: panel "Ver resumen" sin desglose por categoría individual

**Estado:** ✅ Resuelto (v1.4.3)

El panel "Ver resumen" ahora incluye tres columnas: Por categoría (ordenado por monto descendente, con nombre del grupo padre), Por tipo de gasto y Por método de pago. La query agrega por `category_id` sobre el queryset ya filtrado, sin query adicional al servidor.

### DT-038 — Gastos: filtro por rango de monto

**Estado:** ✅ Resuelto (v1.4.3)

Campos "Monto mínimo" y "Monto máximo" en la fila de filtros de la lista de gastos. Filtran sobre `amount_ars`. Se incluyen en la detección de filtros activos para el estado vacío diferenciado.

### DT-039 — Gastos/Ingresos: paridad de funcionalidad entre secciones

**Estado:** ✅ Resuelto (v1.2.2)

Ingresos recibió: duplicar con `?duplicate=<pk>`, modal de eliminación con confirmación (`income_list.js`), búsqueda por categoría/grupo (Q filter), `has_active_filters` con estado vacío diferenciado, fecha en `d/m/Y`, grupo visible sobre el badge y `select_related("category__parent")`.

### DT-040 — Gastos: donut chart de distribución por categoría

**Estado:** ✅ Resuelto (v1.4.5)

Donut chart (Chart.js) en el panel "Ver resumen" agrupando por grupo de primer nivel (no subcategoría). El hueco central muestra "Total" y el monto; en hover muestra el nombre y monto del grupo activo. Segmentos < 3% se fusionan en "Otros" (gris). Colores sincronizados con los chips de categoría. Click en una porción filtra la tabla al grupo vía `?category=<pk>`. Inicialización lazy al abrir el collapse. Tipo de gasto y método de pago incluyen porcentaje y barra de progreso.

### DT-041 — Gastos: barras horizontales de ranking por categoría

**Estado:** ✅ Resuelto (v1.4.5)

Integrado en la leyenda del donut como barra de 4px debajo de cada ítem. Cada fila muestra: dot de color, nombre del grupo, porcentaje y monto. La barra usa `background-color` inline para evitar conflictos con Bootstrap. La card es scrolleable con fade inferior que desaparece al llegar al fondo. Click en cualquier fila filtra la tabla al grupo.

### DT-042 — Gastos: línea de acumulado diario dentro del mes

**Estado:** ✅ Resuelto (v1.4.6) — extendido en v1.5.1

Gráfico de línea (Chart.js) con el gasto acumulado día a día, visible en "Ver resumen" cuando hay un mes específico filtrado (o el mes actual por default). Se oculta cuando el filtro es solo por año. Query agrupada por `date` sobre el queryset ya filtrado. Tooltip muestra "Día X · $ monto". Inicialización lazy junto al donut al abrir el collapse. En v1.5.1 se agregó un gráfico de barras paralelo ("Gastos por día") que muestra el gasto individual de cada día — click en una barra filtra la tabla a `?date_from=&date_to=` de ese día exacto. Ambos gráficos conviven en layout de dos columnas.

### DT-043 — Gastos: barras apiladas de evolución mensual

**Estado:** ✅ Resuelto (v1.4.6)

Gráfico de barras apiladas (Chart.js) visible en "Ver resumen" cuando el filtro tiene año sin mes específico. Muestra los 12 meses en el eje X con los top 6 grupos apilados; grupos restantes se agrupan en "Otros". Eje Y con formato abreviado (k/M). Tooltip muestra grupo y monto, omite series con $0. Mutuamente excluyente con el acumulado diario (DT-042).

### DT-047 — Dashboard: widget de Ingresos Fijos pendientes

**Estado:** ✅ Resuelto (v1.4.8)

Widget de Ingresos Fijos en el dashboard, idéntico en estructura al de Gastos Fijos. Muestra cobrados/total con barra de progreso verde y badges amarillos para los pendientes. Solo visible cuando el usuario tiene al menos un ingreso fijo activo. Implementado via `_get_recurring_income_data()` en `DashboardView`.

### DT-046 — Landing: demo visual con screenshots reales de la app

**Estado:** ✅ Resuelto (v1.5.2)

La landing actual (`templates/core/landing.html`) tiene solo texto e íconos — sin ninguna visualización real de la app. Se decidió agregar screenshots reales integradas en un layout estilo "feature showcase" (imagen + texto alternados). No se eligió demo en vivo (Opción C) por riesgo de corrupción de datos sin workers disponibles en Render Free.

**Pantallas a capturar** (con datos de ejemplo del usuario Nicolas en dev):

| Pantalla | Qué mostrar |
|---|---|
| Dashboard | Balance, barra de progreso, KPIs, donut de distribución, widget de gastos fijos |
| Gastos | Lista con "Ver resumen" abierto mostrando el donut y acumulado diario |
| Ingresos | Lista del mes con dos registros |
| Metas de ahorro | Meta "Vacaciones 2026" con barra de progreso al 24% |
| Gastos Fijos | Lista con estados pagado/pendiente/vencido |

**Datos de ejemplo cargados en dev (usuario Nicolas):**

Gastos Mayo 2026:
- Supermercado Coto $28.500 · Alimentación · Débito · Variable
- Delivery Pedidos Ya $4.200 · Alimentación · Crédito · Variable
- Carnicería $12.000 · Alimentación · Efectivo · Variable
- Verdulería $3.800 · Alimentación · Efectivo · Variable
- SUBE $5.000 · Transporte · Débito · Fijo
- Uber/Cabify $8.600 · Transporte · Crédito · Variable
- Nafta $22.000 · Transporte · Efectivo · Variable
- Luz (Edesur) $18.500 · Hogar · Débito · Fijo
- Gas $9.200 · Hogar · Débito · Fijo
- Expensas $45.000 · Hogar · Transferencia · Fijo
- Farmacia $6.800 · Salud · Crédito · Variable
- Médico clínico $15.000 · Salud · Efectivo · Variable
- Obra social $28.000 · Salud · Débito · Fijo
- Netflix $8.500 · Streaming · Crédito · Fijo
- Spotify $4.200 · Entretenimiento · Crédito · Fijo
- Cine $7.500 · Entretenimiento · Efectivo · Variable
- Librería $5.600 · Educación · Efectivo · Variable
- Ropa $35.000 · Varios · Crédito · Variable
- Regalo cumpleaños $12.000 · Varios · Efectivo · Variable
- Restaurante $18.900 · Alimentación · Crédito · Variable

Ingresos Mayo 2026:
- Sueldo Mayo $500.000 · Sueldos
- Ingreso Proyecto $85.000 · Freelance

Gastos Fijos:
- Internet Fibertel $12.500 · vence día 5 · Pagado
- Gimnasio $18.000 · vence día 10 · Pendiente
- Netflix $8.500 · vence día 15 · Pendiente

Meta de ahorro:
- Vacaciones 2026 · Objetivo $500.000 · Ahorrado $120.000 (24%)

**Implementación:** las imágenes van en `static/img/landing/`. El layout alterna imagen (derecha/izquierda) con texto descriptivo por sección.

### DT-044 — Gastos Fijos: soporte para gastos temporales (cuotas)

**Estado:** ✅ Resuelto (v1.4.7)

Campos opcionales `total_installments` y `start_date` en `RecurringExpense`. Propiedades `installments_paid`, `installments_remaining` y `auto_deactivate_if_complete()`. Al registrar el último pago, el gasto se desactiva automáticamente. Badge en la lista: "6 cuotas" sin pagos, "cuota 3/6" con pagos. Validación cruzada en el formulario: ambos campos son requeridos juntos o ninguno.

### DT-045 — Gastos Fijos: lista sin filtro de inactivos

**Estado:** ✅ Resuelto (v1.4.7)

Inactivos ocultos por defecto. Cuando existen, aparece el botón "Mostrar inactivos (N)" en el header de la tabla. Al activarlo muestra todos y el botón cambia a "Ocultar inactivos (N)". Toggle via query param `?inactive=1`.

### DT-048 — Ícono representativo de la app

**Estado:** ✅ Resuelto (v1.12.0)

La app web usa el ícono genérico de Bootstrap Icons (`bi-wallet2`) y no tiene favicon personalizado. La app mobile usa `Icons.account_balance_wallet` de Material Design en la pantalla de login. Ninguna de las dos tiene un ícono propio que identifique la marca.

**Why:** se detectó al desarrollar la app mobile que la identidad visual carece de un ícono propio. El ícono del sistema es funcional pero no diferencia la app.

**Resolución:** se diseñó un ícono personalizado (billetera azul con íconos de casa, personas, dinero y tendencia alcista). Se configuró `flutter_launcher_icons` en `pubspec.yaml` y se generaron todos los tamaños para Android (mdpi→xxxhdpi + adaptive icon API 26+) e iOS. Ícono fuente en `assets/icons/app_icon.png`.

### DT-049 — Mobile: deshacer "marcar pagado" en gastos fijos

**Estado:** ✅ Resuelto (v1.12.0)

Al marcar un gasto fijo como pagado desde la app mobile, se crea un `Expense` vinculado al recurrente. No existe forma de revertir esta acción desde la app — el usuario debe ir a la lista de Gastos y eliminar el registro manualmente.

**Why:** acción detectada durante el desarrollo de `recurring_list_screen.dart`. No hay endpoint `unmark-paid` en la API.

**Resolución:** se agregó `POST /api/v1/recurring/{id}/unmark-paid/` en `RecurringExpenseViewSet`. Elimina el `Expense` del mes actual vinculado al recurrente y reactiva el recurrente si se había desactivado por completar la última cuota. La opción "Revertir pago" aparece en el menú contextual de la app mobile solo cuando el estado es `paid`.

### DT-050 — Integración Cafecito (donaciones)

**Estado:** ✅ Resuelto (v1.13.0)

La app no tiene ningún mecanismo para que los usuarios apoyen económicamente el proyecto. Cafecito.app es la plataforma de donaciones más usada en Argentina y es apropiada como primer paso antes de implementar un modelo de suscripción completo.

**Why:** se quiere validar la disposición a pagar de los usuarios antes de invertir en la infraestructura de pagos recurrentes (Stripe + modelo freemium). Cafecito es cero fricción técnica y permite recibir apoyo voluntario de forma inmediata.

**Resolución:** botón "Invitame un Cafecito" agregado en el sidebar web (pie), en la tarjeta "Acerca de" del perfil web, y en la pantalla "Acerca de" de la app móvil. URL: [cafecito.app/niicok](https://cafecito.app/niicok)

### DT-052 — Cotización del dólar automática

**Estado:** ✅ Resuelto (v1.14.0)

Al seleccionar USD en gastos o ingresos, la cotización oficial se completa automáticamente vía dolarapi.com (precio de venta). Se cachea 15 minutos en Django cache. El usuario puede editarlo libremente. Al editar un registro existente, se muestra el valor guardado originalmente como referencia. No se implementó modelo `ExchangeRate` — la caché por request es suficiente para el volumen actual.

---

### DT-053 — Detección de suscripciones encubiertas

**Estado:** ✅ Resuelto (v1.37.0 web · Mobile 1.32.0+43)

Si un gasto con la misma descripción y monto similar aparece 2-3 meses consecutivos, la app no lo detecta ni sugiere convertirlo en gasto fijo.

**Why:** muchos gastos recurrentes (Spotify, Netflix, membresías) se cargan manualmente mes a mes sin que el usuario los vincule. Ya existe toda la infraestructura de `recurring`; solo falta la detección.

**Camino de resolución:** query mensual sobre `Expense` agrupada por descripción normalizada. Si aparece ≥3 meses seguidos con monto en rango ±20%, mostrar banner en la lista de gastos: "¿Convertir en gasto fijo?". Un click pre-completa el formulario de `RecurringExpense`.

**Resolución web (v1.37.0):**
- **Detección al vuelo, sin tabla de candidatos** (`apps/recurring/detection.py`): gastos de los últimos 6 meses sin gasto fijo ni meta de ahorro, agrupados en Python con `normalize_text` de las reglas (la normalización no existe en SQL y son pocos cientos de filas por usuario). Siempre 3 consultas, sin importar la cantidad de gastos.
- **Criterio**: racha de meses seguidos con **exactamente un** gasto por mes, que termina en el mes actual o el anterior (si dejó de aparecer hace dos meses, ya no es un gasto activo), de al menos 3 meses, misma moneda y montos dentro de ±20% de la mediana. "Exactamente uno" deja afuera "super", "uber" y similares, que se repiten varias veces por mes; un mes con dos cargas corta la racha, a propósito.
- **Exclusiones**: gastos ya vinculados a un gasto fijo; descripciones iguales al nombre de un gasto fijo existente (activo o no: el usuario ya lo conoce); aportes a metas de ahorro, que se repiten pero no son un gasto fijo; y las sugerencias descartadas.
- **Vincular los pagos detectados al crear** (decisión del usuario): si no, el pago de este mes ya cargado deja el gasto fijo como pendiente y llega un recordatorio push de algo pago. Se vinculan solo los gastos de la racha, con `update()` para no disparar las alertas de gastos de `post_save`. La vista recalcula la sugerencia desde la clave normalizada en vez de recibir ids del request: no hay forma de vincular gastos ajenos.
- **"No, gracias" persiste** en `DismissedRecurringSuggestion` (usuario, descripción normalizada): sin esto la sugerencia volvería en cada visita.
- **Una sugerencia a la vez**, la de más meses (y después mayor monto), en un banner arriba de la lista de Gastos (decisión del usuario). Al resolverla aparece la siguiente.
- 31 tests en `apps/recurring/tests/test_detection.py`. El test de consultas de la lista de gastos sube su tope de 11 a 14.

**Resolución mobile (Mobile 1.32.0+43):**
- **API sin endpoint nuevo de creación**: `POST /recurring/` acepta `suggestion` (solo escritura, ignorado al editar) y vincula con el mismo `link_suggestion_expenses` que la web. `GET /recurring/suggestions/` y `POST /recurring/dismiss-suggestion/` como acciones del viewset existente.
- **La sugerencia se busca antes de crear el gasto fijo**: después, su nombre coincide con un gasto fijo y la detección la excluye. Por eso `link_suggestion_expenses` recibe la sugerencia ya calculada en vez de la clave.
- **Banner que falla en silencio**: si la consulta de sugerencias falla, no se muestra nada; no es información crítica y no debe tapar la lista de gastos con un error.
- El formulario de gasto fijo de la app recibe la sugerencia por `extra` de go_router, la precarga y manda la clave al guardar. Al volver, el banner vuelve a consultar.
- 13 tests de API (`apps/api/tests/test_recurring_suggestions.py`) y 7 de widgets (`test/widget/recurring_suggestion_test.dart`). Verificado en emulador contra el backend local: banner, formulario precargado, 3 pagos vinculados y mes pagado, y descarte persistido.

---

### DT-054 — Proyección de cierre de mes

**Estado:** ✅ Resuelto (v1.15.0 web · v1.16.0 mobile)

El dashboard muestra el gasto acumulado hasta hoy pero no proyecta cómo cerrará el mes al ritmo actual.

**Why:** los datos pasados informan; la proyección permite actuar. "A este ritmo terminás el mes con −$45.000" convierte la app de registro histórico en herramienta de decisión.

**Resolución web (v1.15.0):** con el período financiero ya configurable (`financial_month_start_day`), calcular `gasto_diario_promedio * días_restantes` y sumarlo al acumulado. Mostrar como badge en el hero del dashboard. Sin modelo nuevo, solo lógica en `DashboardView`.

**Resolución mobile (v1.16.0):** los campos `projection_available`, `projected_expense` y `projected_balance` se agregaron al endpoint `GET /api/v1/dashboard/`. La lógica reutiliza `get_financial_period()` con el `financial_month_start_day` del usuario, idéntica a la web. En Flutter, `_ProjectionBanner` se muestra entre `BalanceCard` y los botones rápidos solo cuando `projection_available == true`.

---

### DT-055 — Importación de resúmenes bancarios

**Estado:** 🧪 Resuelto en beta (v1.20.1) — Fases 1 y 2

La carga era 100% manual. No existía forma de importar movimientos desde el banco.

**Why:** la fricción de carga manual es la principal causa de abandono en apps de finanzas personales. Importar el resumen del banco y mapear columnas automáticamente es el salto de calidad más grande posible en UX.

**Resolución (Fase 1 — beta):** vista de importación (`/expenses/import/`) que acepta PDF de resumen Visa Macro. `apps/expenses/importers.py` parsea con `pdfplumber` usando coordenadas de columna (robusto a descripciones de largo variable). Preview editable con Tom Select, contador de filas categorizadas, botón de confirmación bloqueado hasta completar categorías. Impuestos (sellos, IIBB, IVA, DB.RG) se agrupan en una sola fila "Impuestos tarjeta", deschequeada por defecto. Sugerencia de categoría por historial del usuario (descripción exacta) con prioridad sobre sugerencia por nombre. Modal para crear subcategoría — y grupo nuevo si hace falta — sin salir de la pantalla. Filas en USD piden la cotización del día (precompletada desde `dolarapi.com`) antes de habilitar la confirmación. Detección de duplicados contra gastos ya cargados (fecha+descripción+monto), marcados visualmente y excluidos por defecto. Errores de fila al confirmar muestran detalle (cuál fila y por qué). Progreso de categorización se guarda en `localStorage` atado a un hash del resumen, para no perderlo ante un cierre accidental de pestaña — requiere volver a subir el mismo PDF para restaurarlo, ya que el archivo no se persiste en el servidor.

**Resolución (Fase 2 — beta, alcance completo):** cada fila del preview tiene un selector de tipo (Puntual / Fijo / Cuota), con sugerencia automática — `installment_match` detecta el patrón "Cuota X/Y" en la descripción, y una lista curada de comercios conocidos (`_KNOWN_FIXED_SERVICES` en `importers.py`) sugiere "Fijo". El usuario siempre confirma manualmente el tipo, la sugerencia nunca se aplica sola. Al confirmar una fila Fijo/Cuota, `ExpenseImportConfirmView` busca un `RecurringExpense` activo del usuario con nombre exactamente igual a la descripción: si existe, vincula el `Expense` nuevo a ese recurrente sin crear uno duplicado (esto absorbe el alcance que originalmente iba a ser la Fase 3); si no existe, crea el `RecurringExpense` — con `total_installments`, `starting_installment` y `start_date` tomados de la fila para las cuotas — y vincula el gasto. Las cuotas sin ambos números completos (por si el parser falló) bloquean la confirmación con mensaje de error específico. `_build_import_preview` expone `matches_existing_recurring` por fila (match exacto contra recurrentes activos del usuario); en el preview aparece "Se vincula a tu gasto fijo existente" apenas el usuario marca esa fila como Fijo/Cuota, antes de confirmar — evita que el vínculo sea una sorpresa recién visible después de importar.

**Por qué sigue en beta:** soporte actual limitado a resúmenes Visa Banco Macro — el agregado de otros bancos queda como roadmap futuro (nuevo parser por banco, o generalizar `importers.py` para detectar el formato). La lista de servicios conocidos para sugerir "Fijo" es curada a mano y no cubre todos los casos; el usuario puede corregir el tipo manualmente en cualquier fila. El badge "Beta" se mantiene visible en el botón "Importar" de la lista de gastos y en el header de la pantalla de importación — ambos aclaran el alcance actual (Banco Macro) — hasta validar el flujo completo con más resúmenes reales y, eventualmente, sumar más bancos.

**Riesgo aceptado:** un resumen de otro banco no va a parsear correctamente (el parser está atado a las coordenadas X específicas del layout de Macro). Si el usuario sube un PDF de otro formato, el resultado es una lista vacía o filas mal separadas, sin error explícito más allá de "no se encontraron transacciones". El matching de recurrentes existentes es por nombre exacto — si el usuario edita la descripción de una fila antes de confirmar, no va a coincidir con un recurrente ya creado y se genera uno nuevo en su lugar.

**Paridad con mobile — decisión consciente de no portar (2026-09-29):** DT-055 completo (Fases 1 y 2) es **web-only**. No hay equivalente en Flutter ni está planeado en el corto plazo.

**Why:** el flujo requiere subir un archivo, revisar un preview con muchas filas editables (categoría, tipo, cuotas), crear categorías al vuelo y resolver casos borde (USD, duplicados, impuestos agrupados) — una experiencia que encaja mejor en pantalla grande que en mobile. Además la funcionalidad todavía está en beta y atada a un solo banco; portarla ahora significaría mantener dos implementaciones de algo que puede seguir cambiando de forma.

**Estado de paridad general (relevado 2026-09-29):** mobile 1.16.0 está sincronizado con la web hasta v1.18.0 inclusive (DT-063 — semáforo de gastos fijos — ya portado, ver `PendingRecurringCard`). La única brecha actual entre mobile y web es DT-055 (v1.19.0 en adelante), y es intencional.

**Cuándo reevaluar:** cuando DT-055 salga de beta (parser probado con más resúmenes reales, o soporte multi-banco), evaluar un flujo simplificado en mobile — sin las interacciones ricas de la web, priorizando algo directo (subir PDF, ver preview, confirmar) sobre paridad exacta con la UI web.

---

### DT-056 — Insights automáticos mensuales

**Estado:** ✅ Resuelto (v1.38.0 web · Mobile 1.34.0+45)

La app muestra datos pero no genera observaciones sobre ellos.

**Why:** "gastaste 23% más en Delivery que tu promedio de 6 meses" o "mejor mes de ahorro del año" son frases que generan engagement y valor percibido sin que el usuario tenga que interpretar los gráficos.

**Camino de resolución:** conjunto de reglas sobre queries que ya existen (evolución mensual, distribución por categoría). Renderizar como tarjetas en el dashboard o en una sección "Resumen del mes". Sin ML, solo comparativas sobre datos históricos del usuario.

**Resolución (web, v1.38.0):** tarjeta "Tu {mes} en resumen" en el inicio, calculada en `apps/reports/insights.py`. Decisiones:
- **Resume el último período cerrado, no el mes en curso.** Un mes a medias contra un promedio de meses completos siempre parece bajo, y el ritmo del mes en curso ya lo cubren la proyección al cierre y el gráfico de ritmo (DT-111, DT-117). Al navegar a un mes pasado se resume ese mes. Con inicio de período distinto de 1, se retrocede hasta el último período cuyo fin ya pasó.
- **Período financiero**, igual que el balance del inicio.
- **Cuatro reglas**: subcategoría ±25% contra su promedio (solo si la diferencia pesa al menos el 5% del gasto del período, para no destacar montos chicos), total ±10%, y mejor mes de ahorro del año (ingresos menos gastos; los aportes a metas cuentan como ahorro). Las subcategorías se ordenan por impacto; el total va después, porque suele ser consecuencia de ellas, y el mejor mes va primero. Máximo 3.
- **Promedio sobre los períodos con gastos** de los últimos 6, con un mínimo de 3: un mes sin gastos suele ser falta de carga, no un mes barato. Sin historial suficiente no se muestra la tarjeta.
- **Las frases se arman en el backend** (`Insight.text` y `Insight.as_html`) para que la web, la app y un aviso futuro digan lo mismo. En HTML, los montos llevan `sensitive-amount` (botón del ojo, DT-065) y el nombre de la categoría se escapa.
- **La tarjeta va fuera del estado vacío del inicio**: el día que empieza un período todavía no hay movimientos, y es justo cuando el resumen del anterior es más útil.
- **2 consultas fijas**: sumas condicionales por período agrupadas por subcategoría, y lo mismo para ingresos; funcionan igual en SQLite y PostgreSQL.

**Resolución (app, Mobile 1.34.0+45):** `/api/v1/dashboard/` suma el campo `insights` (`month`, `year`, `label` e `items` con `kind`, `tone`, `text` y `masked_text`), o `null` si no hay resumen. La app muestra la misma tarjeta en el inicio. El backend manda el texto ya enmascarado (`Insight.masked_text`, montos como `••••••`) para que la app no tenga que reconstruir las frases ni formatear montos: con el ojo cerrado solo elige el otro texto.

---

### DT-057 — Calendario de compromisos futuros

**Estado:** ✅ Resuelto (v1.17.0 web · v1.16.0 mobile)

Ya se soportan gastos en cuotas y gastos fijos, pero no había vista prospectiva de los próximos meses.

**Why:** saber cuánto del ingreso futuro ya está comprometido en cuotas y vencimientos permite planificar antes de asumir nuevos compromisos.

**Resolución:** se descartó el timeline de 3-6 meses y el formato calendario — el usuario quería un número directo, no un calendario visual. Se implementó `get_next_month_commitment()` en `apps/core/utils.py`, reutilizado por la vista web (`DashboardView`) y la API (`/api/v1/dashboard/`). Suma `last_expense.amount_ars` de los `RecurringExpense` activos (incluye cuotas en curso, ya excluidas si se completaron por `auto_deactivate_if_complete`) y lo compara contra `last_income.amount_ars` de los `RecurringIncome` activos. Los recurrentes sin pago/cobro previo no tienen monto estimable y se listan aparte (`*_unestimated`) para no subestimar el total con $0. Solo se calcula para el período actual — no aplica al navegar meses pasados. Widget nuevo en dashboard web y mobile (`_NextMonthCommitmentCard`).

---

### DT-058 — Patrimonio neto (cuentas y saldos)

**Estado:** ⏳ Pendiente

La app trackea flujo (gastos e ingresos) pero no el saldo real de cada cuenta del usuario.

**Why:** sin modelo de cuentas, la app no puede responder "¿cuánto tengo en total?". Efectivo, banco, billetera virtual y dólares físicos son realidades cotidianas en Argentina.

**Camino de resolución:** modelo `Account` (nombre, tipo, moneda, saldo inicial). Los gastos e ingresos pueden vincularse opcionalmente a una cuenta para actualizar el saldo. Widget de patrimonio neto en el dashboard. Transformaría la app de tracker de flujo a foto financiera completa.

---

### DT-059 — Gastos compartidos v2: balances y liquidación

**Estado:** ⏳ Pendiente

Hoy `SharedExpense` registra quién pagó pero no calcula quién le debe a quién ni permite liquidar saldos.

**Why:** el paso natural después de registrar gastos compartidos es saber el balance neto entre los miembros del hogar (estilo Splitwise). Es la funcionalidad que hace que otros usuarios de la casa también quieran usar la app.

**Camino de resolución:** calcular balance neto por par de miembros sobre el período seleccionado. Vista de liquidación: "Juan le debe $12.300 a Ana". Botón "Liquidar" que registra un pago de compensación. En el futuro: invitar a otro usuario real de la app al hogar (requiere modelo de invitaciones).

---

### DT-060 — Modo oscuro en la web

**Estado:** ✅ Resuelto (v1.15.0)

La app web no tiene modo oscuro. Bootstrap 5.3 ya trae soporte nativo via `data-bs-theme="dark"`.

**Why:** detectado en auditoría UX (−5 puntos). Es una preferencia de una parte significativa de los usuarios y Bootstrap 5.3 lo hace relativamente directo.

**Camino de resolución:** toggle en el perfil/settings que persiste en `localStorage`. Aplicar `data-bs-theme` al `<html>`. Revisar los estilos custom en `main.css` que puedan necesitar ajustes para el tema oscuro (principalmente colores hardcodeados).

---

### DT-061 — Ahorro por reglas automáticas

**Estado:** ⏳ Pendiente

Las metas de ahorro requieren depósito manual. No hay forma de automatizar aportes periódicos.

**Why:** "depositar automáticamente 10% de cada ingreso en la meta Vacaciones" reduce la fricción de ahorro y mejora el cumplimiento de metas. La vinculación gasto→meta ya existe; falta automatizarla.

**Camino de resolución:** modelo `SavingRule` (porcentaje o monto fijo, trigger: al registrar ingreso / mensual, meta destino). Al cumplirse el trigger, crear automáticamente un `SavingMovement`. UI simple en la pantalla de detalle de la meta.

---

### DT-062 — Export/backup completo de datos del usuario

**Estado:** ✅ Resuelto la exportación (v1.36.0) · ⏳ Importación pendiente

La exportación actual cubre solo gastos e ingresos en Excel con filtros. No hay forma de exportar todos los datos ni de importarlos de vuelta.

**Why:** "mis datos son míos" es un argumento de confianza que reduce la fricción de registro. Complementa el delete de cuenta que ya existe. También sirve como mecanismo de migración si el usuario cambia de dispositivo.

**Camino de resolución:** vista de exportación completa que genera un ZIP con JSONs de todas las entidades del usuario (gastos, ingresos, categorías, metas, gastos fijos, compartidos). Opcionalmente, importación desde ese mismo formato para restore o migración.

**Resolución (exportación, v1.36.0):** en vez del ZIP con JSON se eligió un solo Excel con una hoja por entidad (`apps/users/data_export.py`, vista `DataExportView`). El que pide sus datos casi siempre es un usuario no técnico que quiere abrirlos y entenderlos, y un JSON no le sirve. Por eso cada fila trae nombres (grupo y subcategoría, meta, gasto fijo, quién pagó) en vez de ids, y las fechas son fechas reales de Excel. Las categorías de sistema solo aparecen si el usuario las ocultó, porque son las mismas para todos. Se excluye lo técnico o generado por el sistema: `DeviceToken`, los logs de recordatorios, alertas y resúmenes, `Notification` y `RolloverSuggestion`. El archivo se arma en memoria al pedirlo; el volumen por usuario es chico (el usuario local con más datos tarda 0,03 s), y un test fija que las consultas no crecen con la cantidad de registros.

**Camino para la importación:** se puede leer el mismo Excel, resolviendo categorías por (tipo, grupo, subcategoría) y metas o gastos fijos por nombre. No se hace hasta que alguien lo necesite: hoy no hay un caso de migración real, y un import mal resuelto puede duplicar datos.

---

### DT-051 — Modelo de suscripción freemium

**Estado:** ⏳ Pendiente

La app no tiene diferenciación entre usuarios gratuitos y de pago. Todo el contenido es accesible para todos los usuarios registrados. No hay modelo de ingresos recurrentes implementado.

**Why:** el proyecto apunta a generar ingresos pasivos como SaaS. El modelo freemium está definido en `docs/MONETIZACION.md` pero no está implementado técnicamente.

**Camino de resolución (ver MONETIZACION.md para detalle completo):**
1. Fase M-1: definir features Free vs Premium, diseñar modales de upgrade, registrar cuenta Stripe
2. Fase M-2: modelo `Subscription` en Django + integración Stripe + guards en API
3. Fase M-3: página de precios y billing en web
4. Fase M-4: paywall en Flutter + RevenueCat
5. Fase M-5: trial 14 días + lanzamiento

---

### DT-063 — Urgencia en gastos fijos pendientes (días restantes y semáforo)

**Estado:** ✅ Resuelto (v1.18.0 web · v1.16.0 mobile)

Hoy el card "Gastos Fijos" del dashboard (web y mobile) lista los ítems pendientes de forma plana, sin jerarquía de urgencia. El modelo `RecurringExpense` ya tiene `due_day` y `status_for()` que distingue `pending`/`overdue`, pero esa información no se traduce en ninguna señal visual de proximidad.

**Problema concreto:** un gasto que vence mañana y uno que vence en 20 días se muestran igual. No hay alerta si algo vence sin registrar pago.

**Why:** el objetivo es que el usuario sepa de un vistazo qué pagar hoy, qué mañana y qué puede esperar, sin tener que ir a la sección de Gastos Fijos para entenderlo.

**Resolución:** se agregó `days_until_due` en la API y en la view del dashboard (solo para el período actual). Los chips de gastos fijos pendientes se ordenan por proximidad y muestran "Vencido" / "Hoy" / "Mañana" / "En X días" / "día N" con semáforo de color rojo/ámbar/gris. Sin migraciones ni cambios de modelo. Corregidos también dos tests preexistentes frágiles por fecha fija.

**Ver también:** DT-057 (comprometido del mes que viene, ya resuelto).

---

### DT-064 — Tests de expenses/income con fecha UTC en vez de localdate

**Estado:** ✅ Resuelto (sin versión web: solo tests)

`conftest.py` (`expense_factory`, `income_factory`) y varios tests en `apps/expenses/tests/test_views.py` usaban `timezone.now().date()` para fechar gastos/ingresos de prueba. Como `timezone.now()` devuelve UTC y Argentina es UTC-3, cualquier test corrido entre las 21:00 y las 23:59 hora local construye una fecha que ya es "mañana" en UTC — un día que puede caer fuera del mes actual real si se corre cerca de fin de mes, haciendo fallar los tests que dependen del filtro de "mes actual" de `ExpenseListView` (`timezone.localdate()`).

**Why:** detectado al correr la suite completa de noche — 4 tests de `TestExpenseListView`/`TestExpenseExportView` fallaron porque el gasto de prueba quedaba fechado en el mes siguiente. Mismo patrón que ya se había corregido puntualmente en DT-063 ("dos tests preexistentes frágiles por fecha fija") y en D-012 para el código de producción, pero sin aplicarlo a los fixtures compartidos.

**Resolución aplicada:** `expense_factory` e `income_factory` en `conftest.py` ahora usan `timezone.localdate()` como default. Los 2 call-sites de `test_views.py` que fallaron (`test_list_shows_total_period_summary`, `test_list_builds_payment_method_summary`) se corrigieron puntualmente.

**Pendiente:** quedan ~20 ocurrencias más de `timezone.now().date()` en `apps/expenses/tests/test_views.py` (la mayoría usa la fecha como valor arbitrario dentro del mismo test, sin depender de un filtro de mes — bajo riesgo real, pero mismo antipatrón). No se tocaron todas para no hacer un refactor grande fuera del alcance de la tarea que detectó el bug. Si vuelve a aparecer un fallo nocturno similar, candidato a limpiar todas de una vez.

**Resolución final (2026-11-19):** eran unas 160 ocurrencias en 24 archivos de tests, más `date.today()` en los tests de integración (en Linux coincide con la hora de Buenos Aires porque Django fija `TZ`, pero en Windows depende del sistema) y el fixture `current_month` con `timezone.now().month`. Se reemplazaron todas por `timezone.localdate()`. Para que no vuelva, `apps/core/tests/test_dates_in_tests.py` recorre `conftest.py` y los tests de `apps/` y falla si encuentra `timezone.now().date()`, `.year`/`.month`/`.day` sobre `timezone.now()`, `date.today()` o `datetime.today()`. Se verificó corriendo la suite completa con `django.utils.timezone.now` fijado en el 30/11 a las 23:30 de Argentina (ya 1/12 en UTC), con un plugin de pytest temporal que no quedó en el repo.

---

### DT-065 — Botón "ojo" para ocultar montos sensibles

**Estado:** ✅ Resuelto (v1.21.0 web · Mobile 1.16.0+9)

No existía forma de ocultar rápidamente los montos en pantalla (balance, gastos, ingresos) en web ni mobile. Si alguien usa la app en público (transporte, oficina compartida), sus datos financieros quedaban expuestos a cualquiera que mire la pantalla.

**Why:** patrón estándar en apps de finanzas personales y bancos — un ícono de ojo que alterna entre mostrar el valor real y un placeholder, sin ocultar la navegación ni el resto de la UI.

**Alcance resuelto:** solo Dashboard (balance principal, KPIs, proyección, comprometido del mes que viene, donut de distribución, últimos movimientos, gastos fijos pendientes). Persistente por dispositivo — no requiere backend ni sincroniza entre dispositivos.

**Resolución (web):** nuevo filtro de template `sensitive_currency` (`apps/core/templatetags/currency_filters.py`) que envuelve el monto en `<span class="sensitive-amount">`, usado solo en `dashboard.html` (no toca el filtro `currency` original usado en el resto de la app). CSS en `main.css` (`body.amounts-hidden .sensitive-amount { filter: blur(6px) }`), compatible con modo oscuro. JS en `dashboard.js` con persistencia en `localStorage`.

**Resolución (mobile):** `amounts_visibility_provider.dart` (`Notifier<bool>` con `shared_preferences`, mismo patrón que `theme_provider.dart`) + widget `SensitiveText` que reemplaza `Text` en los montos del dashboard, mostrando `••••••` cuando está oculto.

---

### DT-066 — Fecha de vencimiento de gasto fijo: no editable

**Estado:** 🚫 Descartado — error de reporte, confirmado por el usuario

Se había reportado que no se podía editar el día de vencimiento (`due_day`) de un gasto fijo después de creado. Revisando el código (`apps/recurring/forms.py`, `apps/api/v1/serializers/recurring.py`, `mobile/lib/features/recurring/screens/recurring_form_screen.dart`) el campo nunca estuvo bloqueado — ni en `read_only_fields` ni deshabilitado en ningún formulario. El usuario confirmó que el campo funciona correctamente y que el reporte había sido un error propio (probablemente una confusión puntual al usar la app). No se tocó código.

---

### DT-067 — Balance positivo de fin de mes no se traslada automáticamente

**Estado:** ✅ Resuelto (v1.29.0 web · Mobile 1.25.0+29)

Al cerrar un mes, el balance positivo (ingresos − gastos) no se trasladaba como "sobrante" al mes siguiente ni se vinculaba a ninguna meta de ahorro. El usuario tenía que registrarlo manualmente como un ingreso o un depósito a una meta.

**Why:** es un paso manual repetitivo y fácil de olvidar — el dato (cuánto sobró) ya existía en el dashboard, solo faltaba un mecanismo para "hacer algo" con él.

**Opción elegida:** de las 3 evaluadas originalmente, se implementó la **opción 1 (sugerencia pasiva)**. Se descartaron la 2 (regla automática configurable, que depende de DT-061 — ahorro por reglas automáticas — todavía no implementado) y la 3 (categoría especial automática sin confirmación) porque el usuario puede legítimamente querer gastar el sobrante en el período actual en vez de ahorrarlo, y un automatismo sin confirmación no deja ese camino abierto sin fricción.

**Resolución:**
- Modelo nuevo `RolloverSuggestion` (`apps/savings/models.py`): `user`, `period_start`, `period_end`, `amount`, `status` (`PENDING`/`DEPOSITED`/`DISMISSED`), `saving` (FK nullable, se completa solo si se destina a una meta), `resolved_at`. Constraint de unicidad por `(user, period_start, period_end)` — nunca se duplica la sugerencia de un mismo período. Migración `0008_rollover_suggestion`.
- `apps/savings/services.py` (nuevo): `get_period_balance` (ingresos − gastos − depósitos a ahorro de un rango de fechas, mismo criterio que ya usaba `DashboardView._get_balance_data`), `get_previous_period` (período financiero inmediatamente anterior, respetando `financial_month_start_day` por usuario — no necesariamente el mes calendario), `get_or_create_rollover_suggestion` (crea la sugerencia solo si el período anterior cerró con balance positivo y no existe ya una para ese período) y `get_dismissed_amount_for_current_period` (para el aviso informativo, ver abajo).
- **Dashboard** (`DashboardView`, web): al entrar al período actual real (nunca al navegar un período histórico), se evalúa/crea la sugerencia del período anterior. Si está `PENDING`, se muestra un banner con "Destinar a una meta" / "Descartar". Si el usuario la descartó, el dashboard del período **siguiente** muestra un aviso informativo "Disponible este mes: incluye $X que sobraron el período anterior" — solo una vez, no se arrastra más de un período. El balance no se modifica en ningún caso: es puramente informativo, nunca se suma como ingreso real (evita doble conteo).
- **Acciones** (`apps/savings/views.py`): `RolloverDismissView` (marca `DISMISSED`) y `RolloverDepositView` (si hay una sola meta activa deposita directo; si hay varias, pantalla de selección `rollover_deposit_select.html`; si no hay ninguna, redirige a crear una). El depósito usa `Saving.add_deposit()` ya existente, y marca la sugerencia `DEPOSITED` con la meta elegida.
- **API** (`RolloverSuggestionViewSet`, `apps/api/v1/views/savings.py`): acciones `dismiss`/`deposit` sobre `/api/v1/rollover-suggestions/{id}/`. El endpoint de dashboard (`/api/v1/dashboard/`) expone `rollover_suggestion` y `rollover_available_amount` con el mismo criterio que la vista web.
- **Mobile**: `RolloverSuggestionBanner` (nuevo widget) en el dashboard, con el mismo flujo de descartar/destinar (selector de meta vía diálogo si hay más de una activa). `SavingsListNotifier.dismissRollover`/`depositRollover` invalidan el `dashboardProvider` tras resolver, igual que ya hacían `deposit`/`withdraw`.
- **Costo de performance aceptado**: el chequeo agrega 5 queries fijas por carga de dashboard (balance del período anterior + 2 lookups de `RolloverSuggestion`), sin N+1 — documentado y ajustado en los tests de `django_assert_max_num_queries` existentes.
- 17 tests de servicios, 10 de modelo, 19 de vistas/integración web, 14 de API — además de los tests de query count ajustados.

**Ampliación posterior — 2 hallazgos de prueba manual real:**
1. **Flujo de "crear meta" interrumpido**: si el usuario no tenía ninguna meta activa al tocar "Destinar a una meta", se lo mandaba a crear una pero el flujo terminaba ahí — tenía que volver manualmente al dashboard y repetir la acción. Se corrigió pasando el id de la sugerencia como query param (`?rollover=<id>` web, `?rollover=<id>` mobile) a través de la creación: `SavingCreateView.get_success_url()` (web) y `SavingFormScreen`/`app_router.dart` (mobile) detectan el parámetro y, tras crear la meta, redirigen directo al depósito en vez de a la lista.
2. **Balance del período actual se iba a negativo al confirmar el traslado**: el `SavingMovement` de depósito se fecha en el período **actual** (hoy), pero el dinero conceptualmente "venía" del período anterior — sin una entrada compensatoria, el balance de "hoy" veía un retiro sin su correspondiente ingreso. Se corrigió creando, además del depósito, un `Income` por el mismo monto fechado el último día del período anterior, con una categoría de sistema nueva ("Sobrante de mes anterior", `is_system=True`, creada de forma lazy vía `get_or_create_rollover_income_category()` para no depender de `seed_categories`). Es un registro normal: el usuario puede editarlo o borrarlo como cualquier otro ingreso, sin restricciones especiales — decisión explícita para no agregar un caso "protegido" al sistema de ingresos.

**Segunda ampliación — "Descartar" también debía registrar un ingreso real:** probando en producción local, el usuario señaló que si no se ahorra el sobrante, la intención es gastarlo en el mes corriente — y para eso el dinero tiene que figurar como ingreso real, no solo como un dato informativo al costado ("Disponible este mes"). Se cambió el comportamiento de descartar: `confirm_rollover_dismiss()` (nuevo, simétrico a `confirm_rollover_deposit()`) crea un `Income` por el sobrante, fechado **hoy** (no en el período anterior, porque la decisión de usarlo se toma ahora), con la misma categoría de sistema. Esto volvió obsoleto el aviso informativo "Disponible este mes" y la función `get_dismissed_amount_for_current_period()` — ambos eliminados. El botón pasó de "Descartar" a "Usar este mes", y el banner ahora aclara de entrada la consecuencia de cada opción (el usuario hizo notar que nada explicaba, antes de confirmar, que iba a quedar registrado como ingreso).

**Bug encontrado y corregido en el mismo tramo:** `confirm_rollover_deposit`/`confirm_rollover_dismiss` armaban la descripción del movimiento con `f"{fecha:%B %Y}"` (`strftime`), que depende del locale del sistema operativo — en Windows sin locale español mostraba "Sobrante de **September** 2026" en vez de "septiembre". A diferencia del filtro `date:"F Y"` de los templates Django (que sí respeta `LANGUAGE_CODE`), `strftime` de Python puro lo ignora. Corregido usando el helper ya existente `get_month_name()` (`apps/core/utils.py`), que no depende del locale del SO.

---

### DT-068 — Pop-up de aviso de nuevas actualizaciones

**Estado:** ✅ Resuelto (v1.22.0 web · Mobile 1.16.0+10)

No había ningún aviso dentro de la app cuando salía una versión nueva. El usuario se enteraba solo si entraba a "Novedades" por su cuenta, o si la Play Store actualizaba la app mobile sin que lo note.

**Why:** mejora la percepción de que el producto está vivo y evita que el usuario mobile quede en una versión vieja sin saberlo, sobre todo mientras el proyecto está en fase de iteración rápida.

**Hallazgo durante la implementación:** ya existía un sistema de detección "hay novedades" en web vía `localStorage` (`whats_new_seen`), usado para mostrar un badge "Nuevo" en el link del sidebar, marcado como visto al entrar a `/novedades/`. El plan original de este DT proponía un campo en la DB (`User.last_seen_version`) — se descartó por ser redundante: se optó por reusar la misma clave de `localStorage` ya existente, una sola fuente de verdad en vez de dos sistemas de tracking en paralelo.

**Resolución (web):** `apps/core/context_processors.py` expone `LATEST_RELEASE` (la primera entrada de `WHATS_NEW`) a todos los templates. `base.html` renderiza un modal Bootstrap con el contenido de la última versión si el usuario está logueado. `main.js` (`initWhatsNewModal()`) decide si mostrarlo comparando `localStorage.whats_new_seen` contra la versión del modal — si coincide, no se muestra. Al cerrar el modal (cualquier botón) o hacer clic en "Ver todas las novedades", se marca como visto con la misma clave que ya usaba el badge del sidebar.

**Resolución (mobile):** no existe pantalla de "Novedades" en mobile, así que se implementó un `AlertDialog` nativo (`core/utils/whats_new.dart`) que se dispara una vez al entrar al dashboard, comparando `ApiConstants.appVersion` contra `shared_preferences` (misma key `whats_new_seen_version`). El resumen de texto (`ApiConstants.latestReleaseSummary`) es manual — hay que actualizarlo junto con `appVersion` en cada bump, igual que ya se hacía con la versión.

**Riesgo aceptado:** en mobile, el resumen de novedades es un string fijo (no una lista completa como en web) porque no existe una estructura tipo `WHATS_NEW` en el cliente Flutter — mantenerla sincronizada manualmente es la misma carga operativa que ya existía para `appVersion`, no se agrega proceso nuevo.

---

### DT-069 — Color del botón "Invitame un Cafecito" inconsistente en mobile

**Estado:** ✅ Resuelto (Mobile 1.16.0+10)

El botón de Cafecito en mobile no mantenía el mismo color que en la web.

**Why:** es parte de la identidad de marca del botón (DT-050); debería verse igual en ambas plataformas.

**Causa real:** no era un problema de tema claro/oscuro como se sospechaba — el color estaba directamente hardcodeado mal: `Color(0xFFFF5C00)` (naranja) en vez de `#7C64BF` (violeta de marca). La pantalla "Acerca de" (`about_screen.dart`) nunca tuvo el color correcto desde que se implementó.

**Resolución:** corregido a `Color(0xFF7C64BF)`, y se fijó explícitamente `color: Colors.white` en el ícono y el texto del botón para que no hereden del tema del dispositivo (mismo criterio que el botón web, que tampoco depende de `data-bs-theme`).

---

### DT-070 — Evaluación e instalación de skills de agente (Claude Code)

**Estado:** 🟡 En progreso — fase 1 (instalación oficial) ✅ y fase 2 (skill custom `sync-docs`) ✅ completadas 2026-10-03

Se evaluó qué skills/plugins de Claude Code podrían asistir el desarrollo del proyecto, organizados en 4 módulos: (1) publicación en tiendas, (2) deuda técnica/roadmap/versionado, (3) diseño visual/UX, (4) QA/testing. Se pidieron dos análisis externos independientes y se cruzaron.

**Why:** el proyecto es mantenido por un único desarrollador con asistencia de Claude Code. Automatizar partes repetitivas del proceso (checklist de Play Store, sincronización de docs, QA) reduce la carga manual y el riesgo de olvidos (ya pasó con `FLUTTER_ROADMAP.md` desactualizado 3 meses — ver más abajo).

**Hallazgo clave — Módulo 2 no tiene cobertura pública:** ninguna skill encontrada en ninguno de los dos análisis maneja el patrón específico de este repo — `docs/DECISIONS.md` con formato `DT-XXX`, `docs/FLUTTER_ROADMAP.md`, y doble versionado desacoplado (`APP_VERSION` en `apps/core/views.py` para web, `version` en `mobile/pubspec.yaml` para mobile, cada uno con su propio changelog). Las alternativas más cercanas (`changelog-generator`, `doc-freshness`, `docs-sync`) asumen un esquema de versión única con Conventional Commits, que no calza con este proyecto. **Decisión: construir una skill propia con `skill-creator` en vez de adaptar una de terceros.**

**Instaladas (alta confianza — oficiales), confirmado 2026-10-03:**
- `dart-flutter@dart-flutter` v1.0.6 (scope user) — plugin oficial de Flutter/Dart (`flutter/agent-plugins`), base de conocimiento mobile
- `superpowers@claude-plugins-official` v6.4.1 (scope user) — ya estaba instalado de antes; metodología de trabajo (brainstorm → plan → TDD → debug → verify), capa de proceso, no de dominio
- `code-review@claude-plugins-official` y `frontend-design@claude-plugins-official` — ya estaban instalados de antes (no forman parte de esta evaluación, pre-existentes)
- Skills oficiales de Anthropic (`skill-creator`, `webapp-testing`) — ya disponibles sin instalación adicional en esta sesión

**Nota (resuelta):** `claude plugin list` mostró `superpowers@claude-plugins-official` aparentemente duplicado — v5.1.0 en scope `local` y v6.4.1 en scope `user`. Investigado: la instalación `local` v5.1.0 pertenece a otro proyecto (`portafolio_de_activos`, instalada 2026-06-16), no a `control_gastos` — cada proyecto tiene su propio scope `local` independiente. No afecta a este repo, que usa la v6.4.1 de scope `user`. No se tocó.

**Instalado — `flutter@flutter-skills` v1.0.0 (scope user), confirmado 2026-10-03:**
Marketplace `zakariaf/Flutter-Skills` (40 skills para Riverpod 3.x + Material 3 + go_router — prácticamente el stack mobile real de este proyecto). Se reconsideró la decisión original de descartarlo (ver "Descartadas" más abajo, ahora corregida): el README del repo aclara que las 40 skills fueron destiladas de +10 apps Flutter en producción, reconciliadas a **un solo stack canónico** (misma terminología, mismo vocabulario, sin contradicciones entre sí) y revisadas adversarialmente — no es un paquete sin curar de un autor individual, el riesgo que motivó el descarte original no aplica acá. Instalado completo en vez de una sola skill porque el propio repo lo ofrece así vía plugin marketplace (mismo mecanismo que `dart-flutter`), y las 40 ya vienen reconciliadas entre sí.

Relevantes para el Módulo 3 (diseño/UX) de esta evaluación:
- `ui-states-and-feedback` — resuelve loading/empty/error/content en un solo switch, ataca directo las preguntas de UX ad-hoc mencionadas al abrir este DT ("¿dónde pongo este botón?", "¿cómo muestro un estado vacío?")
- `design-system-structure` — organización tokens→theme→componentes, con gate CI contra valores sin tokenizar (relevante tras el bug de color hardcodeado de DT-069)
- `accessibility-as-code`, `adaptive-layout`, `testing-strategy`, `release-and-store-shipping` — cobertura adicional útil, no evaluadas a fondo todavía

**Sigue pendiente — el problema de paridad web↔mobile no lo resuelve ninguna skill externa.** Ninguna de las 40 conoce el lenguaje visual específico de este proyecto (qué es "Primary", "Income", "Expense" en este repo puntual) ni compara Bootstrap (web) contra Dart (mobile) — es exactamente el mismo tipo de gap que llevó a construir `sync-docs` para el Módulo 2. Candidata futura: una skill de proyecto `control-gastos-design-system` que defina los tokens reales (colores de Primary/Success/Warning/Danger/Income/Expense/Savings, spacing, radios, etc.) e inspeccione `static/css/` + `templates/` contra `mobile/lib/` para marcar colores hardcodeados y mismatches entre plataformas.

**Evaluadas, pendientes de decisión (requieren probar antes de confiar):**
- Django: tres paquetes comunitarios candidatos (`affaan-m`, `andreassendev`, `jeffallan`) ofrecen `django-patterns`/`django-security`/`django-verification` — elegir uno solo, no mezclar autores
- Play Store compliance: `android/skills` → `play-policy-insights` (oficial Google) cruza código vs. declaraciones de Data Safety, pero está pensado para Android nativo — no confirmado que funcione bien sobre un proyecto Flutter
- UX/accesibilidad adicional: `design-review` (`humbleteam/design-review`, heurísticas de Nielsen + WCAG 2.2, formato Before/After/Why) y una skill de WCAG 2.2 AA dedicada — candidatas para auditar pantallas web existentes, no instaladas todavía

**Descartadas explícitamente:**
- Paquetes grandes de un solo autor sin revisar (40+ skills de `flutter-claude-skills`, distinto del marketplace `zakariaf/Flutter-Skills` ya instalado) — riesgo de instrucciones superpuestas/contradictorias sin curación
- Cualquier skill que requiera credenciales de Google Cloud/Play Console (`yasserstudio/gpc-skills`, `PollyGlot/google-play-cli-skills`) — demasiado sensible sin auditar el código fuente primero
- `git-workflow-automation` / `changelog-generator` — asumen Conventional Commits + versión única, no el esquema real del repo

**Skill custom construida — `sync-docs` (Módulo 2), confirmado 2026-10-03:**
Creada en `.claude/skills/sync-docs/` (skill de proyecto, no global) con `skill-creator`. Automatiza el Paso 2-5 del flujo manual que se venía siguiendo toda esta sesión: entrada en `docs/DECISIONS.md` (`DT-XXX` o la sub-serie `DTD-XXX` para descartes dentro de `D-015`), entrada en `CHANGELOG.md`, propuesta de bump de versión (web/mobile, **nunca aplicado sin confirmación explícita del usuario**), y actualización de `docs/FLUTTER_ROADMAP.md` cuando el cambio toca mobile. Se dispara explícitamente (el usuario la pide), no automáticamente.

Validada con 3 test cases representativos (fix mobile puro, feature web+mobile, reporte investigado y descartado), corridos con y sin la skill (subagentes en paralelo) en 2 iteraciones:

- **Hallazgo principal (ambas iteraciones):** sin la skill, el bump de versión se aplica directamente sin pedir confirmación en el 100% de los casos que lo involucran — exactamente el riesgo que la skill fue diseñada para evitar. Con la skill, 0% de los casos aplicó un bump sin proponerlo primero.
- **Iteración 1 → 2:** pass rate con skill pasó de 94% a 100% tras dos ajustes — (a) agregar un ejemplo explícito y literal de qué fix NO amerita una entrada en `DECISIONS.md` (el criterio "decisión de diseño no-obvia" por sí solo no bastaba, tanto el agente con skill como el baseline crearon una entrada de más para un fix simple en la primera corrida); (b) documentar explícitamente la sub-serie `DTD-XXX` que ya existía en el repo real pero no estaba mencionada en el draft inicial de la skill.
- Resultados completos (incluyendo HTML de revisión lado a lado) en `sync-docs-workspace/` — directorio local, no versionado (agregado a `.gitignore`).

**Próximo paso:** evaluar una por una las candidatas de Django y Play Store antes de confiarles tareas reales (quedan pendientes, no se avanzó en esta sesión).

---

### DT-071 — Mobile: colores semánticos hardcodeados en vez de tema

**Estado:** ✅ Resuelto

Revisión de las 18 pantallas de la app mobile con las skills `design-system-structure`, `ui-states-and-feedback`, `adaptive-layout` y `accessibility-as-code` (plugin `flutter@flutter-skills`, ver DT-070). Hallazgo de mayor repetición: `app.dart` define `ColorScheme.fromSeed(seedColor: Color(0xFF0d6efd))`, pero casi ninguna pantalla lo consume. En su lugar, cada archivo repetía literales hex para la temática de cada tipo de dato: `Colors.red[700]`/`Colors.red.withValues(alpha: 0.05)` (gastos), `Colors.green[700]` (ingresos), `Colors.orange[700]` (pendientes/vencidos), `Color(0xFF0d6efd)` (compartidos), `Color(0xFF28a745)` (ahorros). Confirmado en 21 archivos (14 pantallas + 7 widgets compartidos).

**Why:** mismo patrón de bug que causó DT-069 (color de marca hardcodeado mal en `about_screen.dart`) — sin una fuente única de verdad, cada pantalla puede divergir del resto o de la web sin que se note hasta que alguien lo reporta.

**Resolución:** se creó `mobile/lib/core/theme/app_semantic_colors.dart`, un `ThemeExtension<AppSemanticColors>` registrado en `_lightTheme`/`_darkTheme` de `app.dart`, con slots separados por tipo de uso (decisión tomada explícitamente para no mezclar significados que hoy comparten el mismo hex por casualidad):

- **Tipo de dato:** `expense`, `income`, `savings`, `shared`, `recurring`
- **Resultado de una acción:** `success`, `danger` (snackbars de éxito/error genéricos, antes mezclados con los colores de ingreso/gasto)
- **Urgencia de vencimiento:** `overdue`, `dueSoon`, `onTrack` (antes mezclados con los mismos verdes/rojos/naranjas)

Los valores usan la paleta real del proyecto (`#dc3545`, `#28a745`, `#fd7e14`, `#0d6efd` — `CATEGORY_COLOR_CHOICES`) en vez de los `Colors.red[700]`/`Colors.green[700]` de Material que se usaban antes, lo que de paso corrige pequeñas diferencias de tono contra la web. Se migraron las 21 pantallas/widgets detectadas, accediendo a los colores vía `context.semanticColors.<slot>` (extensión `AppSemanticColorsX` sobre `BuildContext`). Dos casos sin slot exacto (depósito/retiro en `saving_detail_screen.dart`, pago/reversión en `recurring_list_screen.dart`) se resolvieron reusando `success`/`dueSoon` en vez de crear slots de un solo uso.

Se actualizaron `balance_card_test.dart` y `pending_recurring_card_test.dart` (fallaban porque el `MaterialApp` de prueba no registraba la extensión) agregando `theme: ThemeData(extensions: const [AppSemanticColors.light])`. Verificado con `flutter analyze` (sin issues nuevos) y `flutter test` (mismo resultado que el baseline: 40 pasan / 12 fallan por un problema de aislamiento entre archivos de test preexistente, no relacionado a este cambio — pendiente de investigar aparte).

Los colores de "gasto"/"ingreso" en textos de error/advertencia puntuales (ej. el aviso de "este grupo no tiene subcategorías" en los formularios) se dejaron mapeados al slot de tipo de dato correspondiente por consistencia visual del formulario, no porque sean semánticamente un error.

---

### DT-072 — Mobile: errores de red mostrados sin mapear (`e.toString()` crudo)

**Estado:** ✅ Resuelto

Mismo origen que DT-071 (revisión con las 4 skills de `flutter@flutter-skills`). Segundo hallazgo de mayor repetición: cuando un `AsyncValue`/`FutureBuilder` cae en estado de error, la pantalla renderiza el mensaje de la excepción directo (`Text('Error: $e')` o equivalente) en vez de un mensaje mapeado y amigable. Confirmado en 13 de las 18 pantallas (`categories_screen`, `expense_form_screen`, `expense_list_screen`, `income_form_screen`, `income_list_screen`, `recurring_form_screen`, `recurring_list_screen`, `saving_detail_screen`, `savings_list_screen`, `settings_screen`, `shared_expense_form_screen`, `shared_expense_list_screen`, `household_members_screen`). Además, varios de estos casos (`expense_form_screen`, `income_form_screen`, `recurring_form_screen`, `shared_expense_form_screen`, `settings_screen`) no ofrecían ninguna acción de reintento junto al error (incluyendo el selector "¿Quién pagó?" en `shared_expense_form_screen`, que silenciaba el error por completo con `SizedBox.shrink()`).

**Why:** el texto de una excepción (`SocketException`, `DioException`, etc.) es ruido técnico en inglés que no le dice nada al usuario final sobre qué pasó ni qué puede hacer — y si el texto de la excepción cambia (ej. al actualizar una librería), cambia la UX sin que nadie lo note.

**Resolución:** se creó `mobile/lib/core/widgets/error_state_view.dart`, un `ErrorStateView(error, onRetry, message, compact)` (mismo criterio visual que el `EmptyState` ya existente en `core/widgets/`) que muestra un mensaje genérico amigable con botón de reintento, revelando el detalle técnico de la excepción solo bajo `kDebugMode`. Se agregó un modo `compact` (ícono chico, fila horizontal) para los casos embebidos dentro de un formulario en vez de ocupar la pantalla completa (ej. error al cargar categorías dentro de `expense_form_screen`), distinto del modo completo usado en las pantallas de lista. Migradas las 13 pantallas detectadas; el reintento invalida el provider correspondiente en cada caso (`ref.invalidate(...)` o el `.reload()` del notifier, según cuál expusiera la pantalla).

Un cuarto caso relacionado pero distinto —`settings_screen.dart` retorna `SizedBox.shrink()` si `user == null` dentro del estado `data` (no es loading, error ni contenido real, sino un cuarto estado silencioso)— quedó fuera de esta resolución: es un caso borde raro (solo ocurre en la ventana entre un logout y la navegación fuera de la pantalla) y no es el patrón de "error sin mapear" que motivó esta DT.

---

### DT-073 — Mobile: loading sin forma del contenido final (spinner centrado en vez de skeleton)

**Estado:** ✅ Resuelto

Tercer hallazgo de mayor repetición de la misma revisión con `flutter@flutter-skills` (ver DT-070/071/072). Regla 7 de `ui-states-and-feedback`: el estado de carga debería anticipar la forma del resultado (un esqueleto con la silueta de la lista/card que va a aparecer), no un spinner centrado que no da ninguna pista de qué se está cargando y provoca un salto de layout brusco cuando llega la data. Solo el dashboard (`DashboardSkeleton`) seguía este patrón; las pantallas de lista (`expense_list_screen`, `income_list_screen`, `recurring_list_screen`, `savings_list_screen`, `shared_expense_list_screen`, `household_members_screen`) usaban `Center(child: CircularProgressIndicator())`.

**Why:** mismo motivo que ya justificó `DashboardSkeleton` en su momento — un esqueleto reduce la sensación de espera y evita el salto de layout, pero solo se había aplicado una vez y no se generalizó al resto de las listas.

**Resolución:** se creó `mobile/lib/core/widgets/list_skeleton.dart` (`ListSkeleton(itemCount, withCard)`), reusando los bloques `SkeletonBox`/`SkeletonLine` ya existentes en `core/widgets/skeleton.dart` (los mismos que usa `DashboardSkeleton`). Dos variantes según la silueta real de cada pantalla: tile simple (ícono circular + 2 líneas + monto) para listas tipo `ListTile` (gastos, ingresos, recurrentes, compartidos, miembros del hogar), y `withCard: true` (card con barra de progreso) para ahorros, que usa `Card` + `LinearProgressIndicator` en vez de `ListTile`. `categories_screen.dart` quedó fuera: su estructura (secciones expandibles de grupos/subcategorías) no coincide con ninguna de las dos siluetas y generalizar ahí requeriría un skeleton dedicado, no una reutilización directa.

---

### DT-074 — Mobile: targets táctiles menores a 44x44px en selectores de color/ícono

**Estado:** ✅ Resuelto

Cuarto hallazgo de la revisión con `flutter@flutter-skills` (ver DT-070/071/072/073), regla 8 de `accessibility-as-code`: todo elemento interactivo debe tener un área táctil mínima de 44x44px, aunque el elemento visual sea más chico. Confirmado en `categories_screen.dart` (círculos de color 32x32 y celdas de ícono con `GestureDetector` colapsado al tamaño visual de 40x40 en vez de ocupar la celda del grid) y `saving_form_screen.dart` (círculos de color 36x36 con `InkWell`).

**Why:** un círculo de 32-36px es un blanco difícil de tocar con precisión, sobre todo para usuarios con poca destreza motriz o pantallas grandes con dedos gruesos — el estándar de 44x44 (Apple HIG / Material) existe justamente para evitar toques fallidos en elementos pequeños agrupados.

**Resolución:** en los 3 selectores de color (`categories_screen` grupo/subcategoría, `saving_form_screen`), se envolvió el círculo visual en un `SizedBox(width: 44, height: 44)` + `Center`, manteniendo el tamaño visual del círculo sin cambios — solo crece el área táctil, no el diseño. En el selector de ícono de `categories_screen` (dentro de un `GridView` de celdas ~48x48), el `GestureDetector` envolvía directamente el `Container` de 40x40 sin `Center`, por lo que colapsaba a ese tamaño en vez de ocupar la celda completa del grid — se agregó `Center` para que el `GestureDetector` se estire a toda la celda disponible. El selector de íconos de `saving_form_screen` (72px de ancho + ícono + texto + padding) ya superaba los 44px de alto real sumando su contenido, no requirió cambios.

---

### DT-075 — Mobile: selectores de color/ícono sin nombre accesible para lectores de pantalla

**Estado:** ✅ Resuelto

Quinto hallazgo de la misma revisión con `flutter@flutter-skills` (ver DT-070 a 074), regla de `accessibility-as-code` de no depender solo de una señal visual: los círculos de color en `categories_screen.dart` y `saving_form_screen.dart` indicaban el color seleccionado solo con un borde + ícono de check, pero el color en sí (rojo, verde, azul, etc.) no tenía ningún texto alternativo — un lector de pantalla anunciaba el elemento como un botón sin nombre. El selector de ícono de categorías (42 opciones tipo `bi-cart`, `bi-piggy-bank`) tenía el mismo problema: ningún nombre descriptivo, solo la clave técnica interna.

**Why:** el estado seleccionado ya cumplía parcialmente la regla de "no depender solo del color" (hay un ícono de check visible), pero identificar *cuál* opción es cada círculo — antes de seleccionarla — solo era posible viéndola. Sin nombre accesible, un usuario de lector de pantalla no puede elegir un color o ícono con intención, solo "el tercer botón" sin saber qué representa.

**Resolución:** se creó `mobile/lib/core/constants/category_colors.dart` con `categoryColorNames` (mapa hex→nombre en español para los 10 colores de `CATEGORY_COLOR_CHOICES`) y `categoryColorName(hex)`, reusado en ambas pantallas via `Semantics(label: ..., button: true, selected: ...)` envolviendo cada círculo. Para el selector de ícono de categorías, se agregó `_categoryIconNames` (42 nombres descriptivos, ej. `bi-cart` → "Carrito de compras") y `categoryIconName(name)` en `core/utils/category_icons.dart`, junto al resto de los mapeos de ese mismo ícono, aplicado igual con `Semantics`. El selector de íconos de `saving_form_screen` (6 opciones) no necesitó cambios: ya muestra el nombre como `Text` visible junto al ícono, que un lector de pantalla ya anuncia por defecto.

---

### DT-076 — Mobile: validación de categoría duplicada (snackbar + inline) y en el campo equivocado

**Estado:** ✅ Resuelto

Sexto hallazgo de la misma revisión con `flutter@flutter-skills` (ver DT-070 a 075), tabla de superficie de `ui-states-and-feedback` (inline es lo recomendado para validación de formulario, no snackbar). Los 4 formularios de transacciones (`expense_form_screen`, `income_form_screen`, `recurring_form_screen`, `shared_expense_form_screen`) mostraban "Seleccioná una categoría" en un `SnackBar` desde `_submit()`, aun cuando ya existía un `FormField<int>` con `errorText` conectado — validación duplicada por dos canales distintos.

Al revisar el código se encontró un segundo bug, más relevante: el `FormField` que validaba `_categoryId == null` estaba conectado al `errorText` del campo **"Grupo de categoría"**, no al campo **"Categoría"** (son dos selectores visuales distintos cuando el grupo tiene subcategorías). Si el usuario elegía bien el grupo pero no la subcategoría, el mensaje de error aparecía bajo "Grupo" — un campo ya correctamente completado — en vez de bajo "Categoría", que es el que realmente faltaba.

**Why:** un snackbar es efímero y puede perderse si el usuario no lo ve a tiempo, mientras que el `errorText` inline queda visible hasta que se corrige — mostrar ambos para el mismo error es ruido, y mostrar el error en el campo equivocado directamente confunde sobre qué hay que corregir.

**Resolución:** en los 4 formularios, el `FormField` de "Grupo de categoría" ahora valida `_groupId == null` (su propio campo). Se envolvió el bloque del selector de "Categoría" (el `InkWell`/`InputDecorator` que antes no tenía validación propia) en un nuevo `FormField<int>` que valida `_categoryId == null` y conecta su `errorText`. Se eliminó el chequeo manual + `SnackBar` redundante en `_submit()` de los 4 formularios, dejando solo `if (_categoryId == null) return;` como guarda silenciosa para el caso en que el grupo no tenga subcategorías (ahí no hay campo de "Categoría" visible al que atribuir el error, porque el grupo mismo se usa como categoría).

---

### DT-077 — Mobile: `settings_screen` mostraba pantalla en blanco ante `user == null`

**Estado:** ✅ Resuelto (sin bump de versión — sin impacto visible real)

Caso borde detectado durante DT-072 pero dejado fuera de esa resolución porque no era el mismo patrón ("error sin mapear"). `settings_screen.dart` retornaba `SizedBox.shrink()` dentro del estado `data` de `authProvider` cuando `user == null` — un cuarto estado no representado explícitamente (ni loading, ni error, ni contenido real).

**Why:** se investigó cuándo ocurre realmente: `authProvider` pasa a `AsyncData(null)` de forma sincrónica en `logout()` (`auth_provider.dart:75`), y el `GoRouter` tiene un `redirect` conectado a ese mismo provider vía `refreshListenable` (`app_router.dart:69-83`) que fuerza la navegación a `/login` en cuanto detecta `isLoggedIn == false`. En la práctica, `user == null` en esta pantalla dura exactamente un frame — la pantalla jamás llega a ser percibida por el usuario antes de que el router la reemplace por `/login`. No es un bug con impacto real, pero `SizedBox.shrink()` seguía siendo un estado silencioso sin justificación explícita en el código.

**Resolución:** cambiado a `Center(child: CircularProgressIndicator())` — mismo widget que el estado `loading`, ya que conceptualmente es "esperando salir de esta pantalla", no contenido vacío. Cambio de una línea, sin bump de versión ni entrada en CHANGELOG por no tener impacto visible observable (criterio de CLAUDE.md para cambios internos).

---

### DT-078 — Mobile: `ApiConstants.appVersion` hardcodeada se desincronizó de `pubspec.yaml`

**Estado:** ✅ Resuelto

Durante el release de hoy (DT-071 a 077, 6 bumps de versión: 1.16.0+10 → 1.16.6+17) se detectó que la pantalla "Acerca de" seguía mostrando "Versión 1.16.0" en un dispositivo real, pese a que `pubspec.yaml` ya estaba en 1.16.6. Causa: `about_screen.dart` no leía la versión real del build — usaba `ApiConstants.appVersion`, una constante de texto en `core/constants/api_constants.dart` que había que actualizar a mano en cada bump, y que quedó desactualizada durante toda la sesión (corregida recién al notarlo, fuera del flujo normal de `sync-docs`). `whats_new.dart` (DT-068) también dependía de la misma constante para comparar contra la versión ya vista.

**Why:** es el mismo patrón de fondo que ya motivó DT-071 (colores hardcodeados) — un valor que debería tener una sola fuente de verdad (`pubspec.yaml`) estaba duplicado manualmente en otro archivo, sin nada que verificara la sincronización. Ninguna de las 4 skills de `flutter@flutter-skills` usadas hoy (`ui-states-and-feedback`, `design-system-structure`, `accessibility-as-code`, `adaptive-layout`) tiene jurisdicción sobre esto: analizan patrones de UI en el código, no el proceso de release ni constantes de versión duplicadas entre archivos sin relación estructural visible. La skill `sync-docs` tampoco lo cubre — su alcance es proponer el bump de versión en `pubspec.yaml`/`CHANGELOG.md`/`FLUTTER_ROADMAP.md`, pero nunca fue diseñada para verificar que *otros* archivos que hardcodean la versión (como este) queden sincronizados.

**Resolución:** se agregó la dependencia `package_info_plus` y se eliminó `ApiConstants.appVersion` por completo. `about_screen.dart` ahora lee `PackageInfo.fromPlatform().version` dentro de un `FutureBuilder` (muestra "Versión…" mientras resuelve). `whats_new.dart` usa la misma lectura async para comparar contra la versión ya vista en `shared_preferences` — el formato del string (`version:` de `pubspec.yaml`, sin el build number) es idéntico al que devolvía la constante manual, así que no dispara el popup de novedades de forma espuria a usuarios que ya lo vieron. La pantalla "Acerca de" ya no puede desincronizarse de lo que realmente está compilado, sin depender de que alguien se acuerde de actualizar una constante en cada bump.

---

### DT-079 — Mobile: 5 mejoras relevadas por el usuario tras uso real de la app

**Estado:** ✅ Resuelto

Lista de puntos relevados directamente por el usuario usando la app en el día a día (no por una skill ni revisión automatizada):

1. **Falta de contenido legal en mobile**: la app no tenía acceso a Términos y condiciones ni Política de privacidad, ya publicados en la web (`/terms/`, `/privacy/`).
2. **Inconsistencia visual en Configuración**: los campos de "Cuenta" y "Preferencias" (Email, Nombre, Apellido, Usuario, Moneda, Día de inicio) usaban `OutlineInputBorder()` sin radio (esquinas casi cuadradas), distinto del look del `SegmentedButton` en "Apariencia".
3. **Fuente grande en los mismos campos**: tamaño default de Material (~16px), percibido como grande para una pantalla de configuración densa.
4. **"Gastos por categoría" sin vista de monto**: el gráfico de torta del dashboard solo mostraba el porcentaje de cada categoría, sin forma de ver el acumulado real en pesos.

**Why:** son ajustes de experiencia real detectados con uso cotidiano, no bugs — la app funcionaba correctamente, pero la consistencia visual entre secciones y la falta de una vista alternativa en el gráfico de gastos eran mejoras pendientes de UX que ningún análisis automatizado (ni las skills de `flutter@flutter-skills`, orientadas a patrones de código, no a preferencias de producto) iba a señalar.

**Resolución:**
- **Legal**: 2 `ListTile` nuevos en `about_screen.dart` ("Términos y condiciones", "Política de privacidad") que abren las páginas ya existentes en la web vía `url_launcher`, reusando el mismo patrón que "Sitio web" — sin duplicar contenido legal en dos lugares.
- **Bordes y fuente**: en `settings_screen.dart` se centralizaron `_inputBorder` (radio 12) y `_inputFontSize` (14) como constantes reusadas en los 6 campos de "Cuenta" y "Preferencias".
- **Toggle %/monto**: nuevo `expenseChartViewProvider` (`core/providers/expense_chart_view_provider.dart`, mismo patrón que `amountsHiddenProvider` de DT-065 — persistido en `shared_preferences`) y un `SegmentedButton` chico junto al título en `expense_chart.dart` que alterna cada fila de categoría entre porcentaje y monto (`SensitiveText`, respetando el botón de ocultar montos existente).

---

### DT-080 — Backend: no se podía cargar un ingreso con grupo sin subcategorías

**Estado:** ✅ Resuelto

Un usuario reportó en producción el error "Error al guardar el ingreso" al intentar cargar un ingreso usando un grupo de categoría sin subcategorías (ej. "Otros ingresos") como categoría directa — flujo que mobile permite explícitamente desde que se corrigió DT-049 relacionada (ver comentario en `income_form_screen.dart`: "los ingresos admiten esto, a diferencia de los gastos"). Reproducido en emulador contra producción con `flutter run`, capturando el `DioException` real (el `catch (_)` de `income_provider.dart` lo silenciaba sin loguear nada, dificultando el diagnóstico). El body de la respuesta 400 reveló **dos bugs de backend independientes**:

1. **`description: ["Este campo no puede estar en blanco."]`**: `Income.description` nunca tuvo `blank=True` (a diferencia de `Expense.description`, que sí lo tiene), pese a que mobile etiqueta el campo como "Detalles opcionales" y lo deja vacío por defecto. La web nunca mostró este bug porque el HTML del form (`income_form.html`) tenía `required` explícito, exigiéndolo siempre — era intencional ahí, pero no en mobile.
2. **`category: ["Categoría no válida para este usuario."]`**: `IncomeSerializer.validate_category` validaba contra `Category.get_user_categories()`, que excluye explícitamente los grupos ("los grupos no se asignan a transacciones"). Pero el endpoint de categorías que consume mobile (`CategoryViewSet`) no aplica ningún filtro de "válida para transacción" — devuelve todas las categorías del tipo pedido sin distinguir, incluyendo grupos sueltos. La web nunca mostró este bug porque `IncomeForm` usa `Category.get_income_categories()` directamente como queryset del campo (que sí incluye grupos de ingreso sin subcategorías) — mismo criterio para "mostrar" y "validar". La API tenía dos criterios distintos para la misma pregunta.

**Why:** ambos bugs son el mismo patrón de fondo que ya se vio en DT-071/DT-078 — una regla de negocio (qué es una "categoría válida", si la descripción es obligatoria) duplicada en más de un lugar sin que nada garantizara que coincidieran. La API nunca reusó la lógica ya correcta de los forms web, reimplementó su propio criterio y quedó desalineada.

**Resolución:**
- `apps/income/models.py`: `description` ahora tiene `blank=True` (migración `0010_alter_income_description`), igual que `Expense`. Se quitó el `required` del HTML de `income_form.html` en la web, ya innecesario y redundante con la validación real.
- `apps/api/v1/serializers/income.py`: `validate_category` ahora usa `Category.get_income_categories(user)` en vez de `get_user_categories(user, CategoryType.INCOME)` — mismo criterio que ya usaba la web en `IncomeForm`.
- **`RecurringIncomeSerializer` no se tocó**: su `validate_category` también usa `get_user_categories()`, pero ahí es correcto — el form web de ingresos recurrentes (`RecurringIncomeForm`) usa el mismo criterio, y `recurring_form_screen.dart` en mobile nunca permite usar un grupo directo (siempre exige elegir subcategoría, a diferencia del ingreso puntual). No era el mismo bug.
- Test nuevo `test_crear_ingreso_con_grupo_sin_subcategorias` en `apps/api/tests/test_income.py`, reproduciendo el escenario exacto reportado (grupo sin subcategorías + descripción vacía). Actualizados `test_description_required` → `test_description_optional` en `test_forms.py` y `test_models.py`, que afirmaban el comportamiento viejo.
- Verificado end-to-end: suite completa (990 tests, 83.91% cobertura) + reproducción manual en emulador Android contra Django local con el fix aplicado, confirmando que el ingreso se guarda correctamente.

---

### DT-081 — Mobile: pantalla de login genérica, sin identidad de marca

**Estado:** ✅ Resuelto

La pantalla de login usaba un ícono genérico de Material (`Icons.account_balance_wallet`) en vez del logo real de la app, y no comunicaba el estado de madurez del producto (app recién publicada, con usuarios reales pero todavía en etapa de pulido activo) ni quién la desarrolla.

**Why:** discutido directamente con el usuario — mostrar la versión de la app en el login se descartó (no aporta nada al flujo de login, ya está en "Acerca de"); un badge de estado a nivel de feature puntual ya existe (DT-055, "Beta" en importación de resúmenes) pero no a nivel de toda la app; y la idea de sumar una firma de autor es un patrón común en apps indie/solo-dev para generar confianza.

**Resolución:**
- Reemplazado el ícono de Material por el logo real de la app (`assets/icons/app_icon.png`, el mismo usado por `flutter_launcher_icons`).
- **Problema encontrado:** ese PNG tiene fondo blanco sólido (sin canal alfa) pensado para que el sistema operativo lo recorte como ícono de launcher — usado directo en una pantalla de fondo oscuro, se veía como un cuadrado blanco pegado. Se generó `assets/icons/app_icon_fg.png`, una copia con el fondo *exterior* removido (transparencia real, `RGBA`). El marco blanco redondeado que rodea la ilustración de la billetera es parte del diseño del logo en sí (no "fondo sobrante") y se mantiene a propósito, igual que el ícono de cualquier app real (WhatsApp, Gmail, etc. también tienen su propio marco de color).
- Agregado un badge "BETA" (`Colors.amber`, texto oscuro) junto al título, mismo lenguaje visual que el badge "Beta" ya usado en la web para DT-055.
- Agregada una firma "Hecho con ❤️ by NK" al pie de la pantalla.

---

### DT-082 — Web: el reset de password nunca usaba Brevo

**Estado:** ✅ Resuelto (v1.29.4)

Hallazgo incidental mientras se investigaba el mecanismo de `BrevoPasswordResetView` para construir el recupero de contraseña de mobile (ver DT-083). `BrevoPasswordResetView.send_mail` sobrescribía un método que la vista de Django no tiene ni usa: `PasswordResetView.form_valid` llama a `form.save()`, y es `PasswordResetForm.save()` quien llama a `self.send_mail(...)`, el del form. Los tests existentes llamaban a `view.send_mail(...)` directamente (y el del fallback parcheaba `PasswordResetView.send_mail` con `create=True`, creando el método que no existe), así que pasaban sin probar el flujo real.

**Confirmación (2026-11-09):** un test con `POST` real a `users:password_reset` mostró que `send_brevo_email` se llamaba 0 veces. En producción (Render) no hay `EMAIL_HOST` ni `EMAIL_BACKEND`, así que el backend por defecto de Django intentaba un SMTP en `localhost:25`, fallaba y `PasswordResetForm.send_mail` solo lo registraba en el log ("Failed to send password reset email"): la persona veía "te enviamos un correo" y nunca le llegaba nada. El reset desde mobile (DT-083) no estaba afectado porque llama a `send_brevo_email` directamente.

**Why:** quien olvidaba la contraseña en la web no tenía forma de recuperarla, y sin ningún error visible.

**Resolución:** `BrevoPasswordResetForm` (en `apps/users/forms.py`) sobrescribe `send_mail` del form: envía por Brevo y, si falla, usa el `send_mail` original (backend de Django). La vista lo usa como `form_class` y se borró el `send_mail` muerto de la vista. Los tests (`TestPasswordResetEmail` en `apps/users/tests/test_views_coverage.py`) ahora hacen el `POST` real: envío por Brevo, fallback al backend de Django y email inexistente sin envío.

**Pendiente relacionado:** el remitente de Brevo sigue siendo `kachuknm@gmail.com` (fijo en `apps/core/utils.py`). Pasarlo a `noreply@controldegastos.ar` con SPF/DKIM es parte de D-020.

---

### DT-108 — Producción sin emails desde mayo de 2026: API key de Brevo desactivada

**Estado:** ✅ Resuelto (2026-11-10)

Al verificar en producción el arreglo de DT-082, Sentry mostró `401 Unauthorized` de `https://api.brevo.com/v3/smtp/email`. En Brevo, la key `control-gastos-render` figuraba **Desactivada**, con último uso el 17/5/2026. No había bloqueo de IPs activo y la key nunca se commiteó (el historial del repo solo tiene placeholders `xkeysib-xxxx`). La causa más probable es la regla de Brevo que desactiva las claves API tras 90 días sin uso: con poco tráfico, no hubo emails entre mayo y agosto.

**Impacto (mayo a noviembre de 2026):** ningún email de producción salió. No llegaron el reset de password (web y mobile), la verificación de email ni la bienvenida al registrarse, y el feedback de usuarios se perdió (el fallback Resend → SMTP tampoco está configurado en Render y el feedback no se guarda en la base). No bloqueó el acceso: `email_verified` no es requisito para loguearse.

**Why:** los emails fallaban en silencio. `send_brevo_email` devuelve `False` y registra el error, pero el log no incluía el motivo de Brevo y nadie revisaba esos eventos; la pantalla de reset decía igual "te enviamos un correo".

**Resolución:**
- Key nueva `render-produccion` en Brevo, con acceso restringido (Emails transaccionales: Todos; Cuenta: Leer; el resto Ninguno) y vencimiento el 10/11/2027. Cargada como `BREVO_API_KEY` en Render. Verificado: el email de reset llegó.
- `send_brevo_email` agrega al log el código y el motivo que devuelve Brevo (por ejemplo `401: Key not found`), para que Sentry muestre la causa exacta.
- `check_brevo_account()` (en `apps/core/utils.py`) consulta `GET /v3/account` y registra un error si falla. Lo llama el cron diario (`RecurringRemindersCronView`, workflow "Recordatorios push"): mantiene la key en uso y, si deja de funcionar, Sentry avisa en menos de un día. La respuesta del cron incluye `brevo_ok`.

**Riesgo aceptado:** no está confirmado que una consulta de lectura cuente como actividad para la regla de 90 días. Si no cuenta, el chequeo igual detecta la desactivación al día siguiente. La key vence el 10/11/2027 y hay que renovarla antes. El remitente sigue siendo `kachuknm@gmail.com`, que Brevo reescribe como `kachuknm@11205565.brevosend.com`; se resuelve con el dominio propio (D-020).

---

### DT-083 — Mobile: sin recupero de contraseña

**Estado:** ✅ Resuelto

La web tiene recupero de contraseña completo (Django `PasswordResetForm` + `default_token_generator`, email vía `BrevoPasswordResetView`), pero no había ningún endpoint de API ni pantallas en mobile — un usuario que olvidara la contraseña no tenía forma de recuperarla desde el celular.

**Why:** discutido con el usuario — se evaluó el alcance completo (deep link automático desde el email) contra uno simplificado (el usuario copia un código del email a mano en la app). Se eligió el segundo por ser mucho más rápido de construir hoy sin requerir configurar Android App Links + verificación de dominio del servidor, que es trabajo real aparte.

**Resolución:**
- **Backend** (`apps/api/v1/serializers/auth.py`, `apps/api/v1/views/auth.py`): dos endpoints nuevos, `POST /api/v1/auth/password/reset/` (solicita el reset, nunca revela si el email existe — mismo criterio anti-enumeración que un login fallido) y `POST /api/v1/auth/password/reset/confirm/` (confirma con `uid` + `token` + nueva contraseña). Ambos reusan el mecanismo exacto de Django (`default_token_generator`, `SetPasswordForm`) que ya usa la web — un email generado por la API sirve también para confirmar vía el link web, y viceversa, porque el token es el mismo.
- El email de reset (`templates/users/emails/password_reset.txt`) se extendió para mostrar, además del link de siempre, el `uid`/`token` como "Código 1"/"Código 2" en texto plano fácil de copiar — un solo email sirve para ambas plataformas, sin duplicar contenido.
- **Mobile**: nuevo `password_reset_provider.dart` (mismo patrón de manejo de errores que `auth_provider.dart`, mapea el primer error del body de DRF a un mensaje legible), 2 pantallas nuevas (`forgot_password_screen.dart` para pedir el email, `reset_password_screen.dart` para ingresar los 2 códigos + nueva contraseña), y un link "¿Olvidaste tu contraseña?" agregado al login. Rutas `/forgot-password` y `/reset-password` agregadas al `redirect` del router como parte del grupo `onAuth` (accesibles sin sesión, pero redirigen a `/dashboard` si ya hay una activa).
- 10 tests nuevos en `apps/api/tests/test_auth.py`, incluyendo uno que verifica que el token queda invalidado tras un uso exitoso (propiedad de seguridad de `PasswordResetTokenGenerator`, que incluye el hash de la password en el cálculo).
- Verificado end-to-end: 998 tests de Django pasando (84.10% cobertura) + flujo completo reproducido manualmente en emulador contra Django local — solicitud de reset, confirmación con los códigos reales extraídos de la base, y login exitoso con la contraseña nueva.

---

### DT-084 — Mobile: reportar bugs/sugerencias sin tener que describir el error en palabras

**Estado:** ✅ Resuelto

La web tiene un formulario de Reportar/Sugerir (tipo: bug/mejora/pregunta/otro + mensaje, sin persistencia, directo por email — ver D-010), pero mobile no tenía nada equivalente. El usuario tenía que describir verbalmente cualquier error técnico, como pasó el día anterior con DT-080 (hubo que agregar `debugPrint` a mano y reproducir el bug juntos para ver el error real).

**Why:** el objetivo explícito era que el usuario no tuviera que "contar en palabras" un error técnico. Se evaluaron 3 niveles de captura (solo errores de red, errores de red + UI, logs de sesión completos) y se eligió el más acotado: capturar únicamente el último `DioException` no manejado, que cubre la inmensa mayoría de los bugs reportables en esta app (casi todo pasa por la API) sin requerir un sistema de logging en memoria más invasivo.

**Resolución:**
- **Backend**: se extrajo la lógica de envío con fallback Brevo → Resend → SMTP de `FeedbackView` (que antes la tenía duplicada inline) a una función compartida `send_feedback_email()` en `apps/core/utils.py`, reusada tanto por la vista web existente como por el endpoint nuevo — evita triplicar la misma lógica de 3 intentos de envío. Nuevo endpoint `POST /api/v1/feedback/` (`apps/api/v1/views/feedback.py`), mismos 4 tipos que la web, con un campo opcional `technical_context` que se anexa al cuerpo del email como sección separada cuando viene presente.
- **Mobile — captura automática del error**: un interceptor nuevo (`_LastErrorInterceptor` en `api_service.dart`) agregado *después* del `_AuthInterceptor` existente, para que un refresh de token exitoso (401 resuelto) nunca se reporte como error real. Guarda el último `DioException` (método + path + status code + mensaje + cuerpo de la respuesta) en un `ValueNotifier` estático simple — se evaluó pasar esto por un provider de Riverpod, pero `ApiService` es un singleton estático sin acceso al árbol de providers (se crea de forma lazy en la primera llamada), así que un `ValueNotifier` leído directo evita tocar la inicialización de la app.
- **Mobile — pantalla nueva**: `feedback_screen.dart` con selector de tipo (`ChoiceChip`, mismos 4 tipos que la web), mensaje, y — solo si hay un error capturado — una casilla tildada por default "Incluir el último error técnico detectado" mostrando el detalle, que el usuario puede destildar. Acceso agregado en Configuración → Información, junto a "Acerca de".
- 7 tests nuevos en `apps/api/tests/test_feedback.py` (incluye casos con y sin `technical_context`, tipo inválido, mensaje vacío, falla de envío → 502). Test existente de feedback web actualizado (`test_feedback.py`, el mock de `send_mail` ahora apunta a `apps.core.utils` en vez de `apps.core.views`, por el refactor).
- Verificado end-to-end: 1005 tests de Django pasando (84.20% cobertura) + flujo completo reproducido manualmente en emulador — caso sin error previo (reporte simple, confirmado con banner verde) y caso con error real forzado (backend apagado → `DioException` de conexión rechazada capturado y mostrado correctamente en la pantalla de reporte, con el path `POST /income/` real incluido).

---

### DT-085 — Usuario nuevo no podía cargar un gasto: grupo de sistema sin subcategorías

**Estado:** ✅ Resuelto

Usuario reportó en escritorio: "al querer cargar un gasto, no me aparecen las categorías del sistema". Investigado a fondo: la migración `0011_simplify_system_groups` (eliminación del módulo de presupuestos/simplificación de categorías) dejó un único grupo de sistema por tipo — **"Sin clasificar"** (EXPENSE) y **"Sueldo"** (INCOME) — pero **ninguno de los dos quedó con subcategorías de sistema propias**, solo recibieron subcategorías de usuario reasignadas desde los grupos eliminados. Confirmado en la base local (que corrió las mismas migraciones que producción): ambos grupos tenían 0 subcategorías de sistema.

**Alcance real:** afecta a **Gastos en ambas plataformas** (web y mobile). `Category.get_user_categories()`/`get_expense_categories()` (usadas por `ExpenseForm` en la web y por la validación de categoría de la API que consume mobile) **solo devuelven subcategorías** (`parent__isnull=False`) — nunca grupos. Cualquier usuario que no cree manualmente al menos una subcategoría propia dentro de "Sin clasificar" se encuentra con el dropdown de categoría vacío, sin forma de cargar un gasto. Es un bug de onboarding crítico, no un caso borde: afecta a todo usuario nuevo real que no sepa que primero tiene que ir a crear una subcategoría.

**Por qué Ingresos no mostraba el mismo síntoma:** `get_income_categories()` tiene un comportamiento distinto — si el grupo no tiene subcategorías, **incluye el grupo mismo** como opción válida ("los ingresos admiten esto, a diferencia de los gastos", ver DT-079/DT-080). Por eso "Sueldo" vacío no bloqueaba cargar un ingreso, aunque la experiencia seguía siendo pobre (una sola opción genérica en vez de subcategorías con sentido).

**Why:** el problema no estaba en el flujo del formulario (que funciona correctamente en ambas plataformas), sino en los **datos faltantes** tras la migración 0011 — nunca se sembraron subcategorías de sistema de reemplazo cuando se simplificaron los grupos.

**Resolución:** migración de datos nueva `0012_seed_default_subcategory` que agrega una subcategoría de sistema por grupo: **"Varios"** dentro de "Sin clasificar" (EXPENSE) y **"Otros"** dentro de "Sueldo" (INCOME), con color `#6c757d` (gris, de la paleta oficial `CATEGORY_COLOR_CHOICES` — el grupo original usaba `#adb5bd`, que no está en la paleta). Usa `get_or_create` para ser segura de re-ejecutar. No se tocó ningún código de frontend (web ni mobile) — el fix es 100% de datos, porque el flujo de ambos formularios ya era correcto una vez que existe al menos una subcategoría.

4 tests nuevos en `apps/categories/tests/test_models.py` (`TestDefaultSystemSubcategories`). Importante: los tests de este proyecto corren con `--nomigrations` (`pyproject.toml`), así que los `RunPython` de datos —incluida esta migración— nunca se ejecutan en la suite de test; los tests recrean el escenario del bug manualmente (grupo de sistema sin subcategorías) en vez de depender de la migración 0012, para seguir protegiendo la regla aunque los datos reales cambien.

---

### DT-086 — Ocultar categorías de sistema por usuario (fase 1)

**Estado:** ✅ Resuelto (fase 1 — solo ocultar)

Usuario reportó: "me gustaría poder editar las categorías de Sistema, hay unas preexistentes que no uso, o en mi cabeza las catalogo diferente". Editar una categoría de sistema directamente no es viable — modificaría el nombre/color para **todos** los usuarios, ya que es un registro compartido (`is_system=True, user=None`). Se dividió la solución en dos fases confirmadas con el usuario:

- **Fase 1 (esta, resuelta):** ocultar una categoría de sistema de los selectores de alta, por usuario, sin tocar la categoría compartida.
- **Fase 2 (diferida):** renombrar una categoría de sistema "para mí", reflejado en todos los lugares donde se muestra (serializers de Expense/Income, templates web, tiles mobile). Mayor alcance — se deja para una sesión aparte.

**Why:** ocultar no afecta a otros usuarios ni a transacciones ya cargadas con esa categoría — decisión confirmada explícitamente: "siguen mostrándose normal, solo se oculta del selector al crear uno nuevo". Esto evita que ocultar una categoría rompa el historial de gastos/ingresos existentes.

**Resolución:**
- Modelo nuevo `CategoryOverride` (`apps/categories/models.py`): `user` + `category` + `is_hidden`, con constraint de unicidad por par usuario/categoría y validación en `clean()` de que solo se puede crear sobre una categoría `is_system=True` (una categoría propia no tiene sentido "ocultarla para mí", ya se puede borrar). Migración `0013_categoryoverride`.
- `Category._exclude_hidden()` nuevo, usado por `get_user_categories()`, `get_income_categories()` y `get_groups()` — los tres métodos que alimentan los **selectores de alta** de gasto/ingreso en ambas plataformas. Una categoría oculta desaparece de esos selectores pero sigue existiendo y referenciada normalmente en cualquier transacción ya cargada.
- **Importante:** `CategoryListView` (pantalla de administración de categorías, web) **no** usa esos métodos filtrados — se reescribió `_build_full_tree()` para consultar directo (sin pasar por `_exclude_hidden`), porque si no, una vez oculta, la categoría desaparecería también de la pantalla donde el usuario la administra, sin forma de revertir el ocultamiento.
- **API** (`CategoryViewSet`): acciones `POST /api/v1/categories/{id}/hide/` y `.../unhide/`, bloqueadas con 403 si se intenta ocultar una categoría propia (no tiene sentido — se borra directamente). `CategorySerializer` expone `is_hidden` (calculado por usuario autenticado, siempre `False` para categorías no-sistema).
- **Web**: `CategoryHideView`/`CategoryUnhideView` (`apps/categories/views.py`), mismo criterio 404 si la categoría no es de sistema. Botón ojo/ojo-tachado en `category_list.html` sobre cada grupo/subcategoría de sistema, handler en `category_list.js` (reusa `getCsrfToken()` de `main.js`).
- **Mobile**: botones equivalentes en `categories_screen.dart` (`_GroupTile`, `_SubcatTile`), métodos `hideCategory()`/`unhideCategory()` en `ExpenseRepository`.
- 7 tests de modelo (`TestCategoryOverride` en `test_models.py`), 5 tests de API (`TestCategoryHideEndpoint`), 4 tests de vista web (`TestCategoryHideView`).

---

### DT-087 — Monto estimado en Gastos Fijos

**Estado:** ✅ Resuelto

Usuario reportó: "¿Por qué en Gastos Fijos no puedo poner el monto? (lo agregué en Notas, siento que lo necesito ver)". El monto de un gasto fijo hoy solo existe una vez que se registra el primer pago real (`Expense` vinculado) — hasta ese momento, la lista no mostraba ninguna referencia de cuánto suele costar.

**Why:** el usuario quería ver un monto de referencia al crear el gasto fijo, pero sin que compita con el monto real una vez que existe un pago. Decisión confirmada explícitamente: "se deja de usar, el monto real manda siempre" — el estimado es puramente un fallback de visualización mientras no hay ningún pago registrado, nunca se usa junto al real ni lo sobreescribe.

**Resolución:**
- Campo nuevo `estimated_amount` (opcional) en `RecurringExpense` (`apps/recurring/models.py`). Migración `0004_recurringexpense_estimated_amount`.
- Dos properties nuevas en el modelo: `display_amount` (el monto real del último `Expense` vinculado si existe, sino `estimated_amount`, sino `None`) y `is_estimated_amount` (booleano, verdadero solo cuando `display_amount` viene del estimado). Toda la regla de negocio vive en el modelo — ni la web ni mobile la duplican.
- **Web**: campo agregado a `RecurringExpenseForm` y al formulario, columna "Último pago" en `recurring_list.html` ahora muestra el estimado (con etiqueta "Estimado" y el signo `~`) cuando no hay pago real.
- **API/mobile**: `RecurringExpenseSerializer` expone `estimated_amount`, `display_amount` y `is_estimated_amount`. La lista mobile (`recurring_list_screen.dart`) pinta el monto en gris con la etiqueta "Estimado" cuando corresponde; al marcar como pagado (`_markPaid`), el diálogo de monto ahora precompleta con el estimado si no hay pago previo, en vez de quedar vacío.
- Tests: 3 de modelo (`display_amount`/`is_estimated_amount`), 3 de API, 4 de vista web.

---

### DT-088 — Umbral de alerta mensual por categoría

**Estado:** ✅ Resuelto

Usuario reportó: "me gusta que exista un umbral de alerta (¿se pueden agregar otros personalizados? ej, que me avise cuando en la categoría ropa llego a X monto)". La app ya tenía un sistema de presupuestos por categoría más completo en el pasado, descartado explícitamente (ver DTD-001) por agregar complejidad de configuración sin beneficio claro. El usuario pidió algo más simple esta vez.

**Why:** decisión confirmada explícitamente — "badge/indicador simple en la categoría", sin dashboard ni dependencias nuevas. El umbral es una preferencia visual, no una regla de negocio que bloquee ni condicione nada (a diferencia del budget descartado).

**Resolución:**
- Campo nuevo `monthly_alert_threshold` (opcional) en `Category` (`apps/categories/models.py`). Migración `0014_category_monthly_alert_threshold`. Validado en `clean()`: solo aplica a subcategorías de gasto (no a grupos, no a categorías de ingreso) — un umbral en un grupo o en ingresos no tiene sentido en este diseño.
- Dos métodos nuevos en el modelo (no properties, porque dependen del usuario — una categoría de sistema es compartida pero el gasto es por usuario): `current_month_spent(user)` (total gastado en el mes en curso en esa categoría) y `is_over_alert_threshold(user)` (booleano).
- **Dónde se configura y se muestra**: decisión confirmada explícitamente — todo en la pantalla de Categorías ya existente, sin pantalla ni dashboard nuevo. El campo se agrega al mismo form de crear/editar categoría (`CategoryForm`), visible solo para subcategorías de gasto. El badge aparece en `category_list.html` junto a la subcategoría cuando se supera el umbral, con el monto gastado del mes y un tooltip con el umbral configurado.
- `CategoryListView._build_full_tree()` calcula el gasto mensual de todas las categorías con una sola consulta (`Expense.get_by_category()`, ya existente) en vez de N+1 queries por subcategoría.
- **API/mobile**: `CategorySerializer` expone `monthly_alert_threshold`, `current_month_spent` e `is_over_alert_threshold`. Mobile solo permite configurar el umbral al **crear** una subcategoría de gasto (`categories_screen.dart`) — no hay edición de categorías propias en mobile hoy, es una limitación preexistente de esa pantalla, no algo nuevo de esta tarea. El badge se muestra igual en la lista mobile.
- Tests: 9 de modelo, 4 de vista web, 4 de API.

---

### DT-089 — Diferenciar débito automático de vencimiento en Gastos Fijos

**Estado:** ✅ Resuelto

Usuario reportó: "en gastos fijos me salen alertas de vencimiento, pero yo lo tengo en débito automático, no quiero que me salga vencido porque se paga solo". `status_for()` marcaba `overdue` a cualquier gasto fijo no pagado cuyo día de vencimiento ya pasó, sin distinguir si el usuario necesita pagarlo manualmente o si se cobra solo.

**Why:** decisión confirmada explícitamente — "queda como 'pendiente' sin alerta roja". Un débito automático no necesita recordatorio de vencimiento porque no depende de una acción del usuario; marcarlo vencido genera ansiedad injustificada.

**Resolución:**
- Campo nuevo `is_auto_debit` (default `False`) en `RecurringExpense` (`apps/recurring/models.py`). Migración `0005_recurringexpense_is_auto_debit`.
- `status_for()` modificado: si `is_auto_debit=True`, nunca devuelve `"overdue"` — cae directo en `"pending"` sin importar cuánto tiempo pasó del vencimiento. Sigue devolviendo `"paid"` normalmente cuando hay un `Expense` vinculado ese mes.
- **Web**: checkbox agregado al form (`RecurringExpenseForm`), junto al día de vencimiento. En la lista (`recurring_list.html`), un débito automático pendiente usa un ícono y badge distintos ("Débito automático", azul) en vez del ícono de reloj amarillo genérico de "Pendiente" — para que la ausencia de alerta se entienda como diseño, no como un estado raro.
- **API/mobile**: `RecurringExpenseSerializer` expone `is_auto_debit` directo (campo simple, sin lógica adicional). Mobile: `SwitchListTile` en el form de creación/edición, mismo criterio visual que la web en la lista (`recurring_list_screen.dart`).
- Tests: 4 de modelo (incluye que un recurrente sin `is_auto_debit` sigue comportándose igual que antes), 4 de vista web, 2 de API.

---

### DT-090 — Lote de correcciones: legales, bordes mobile y registro

**Estado:** ✅ Resuelto

Usuario reportó 6 problemas relevados por uso real:
1. Web: faltan links a Términos/Privacidad en pantallas autenticadas.
2. Mobile: sin criterio de bordes redondeados entre pantallas.
3. General: las URLs de Términos/Privacidad "no funcionan".
4. Mobile: no se puede tocar "ver contraseña" en Crear cuenta.
5. Mobile: no hay botón de volver en Crear cuenta.
6. General: aclarar en los legales que el borrado de cuenta también se puede pedir sin loguearse.

**Hallazgo clave (puntos 1 y 3 resultaron ser el mismo bug):** `terms.html`, `privacy.html`, `account_deletion.html` y `feedback.html` ponían su contenido dentro de `{% block content %}`, pero `base.html` solo renderiza ese bloque para usuarios autenticados — un visitante anónimo cae en `{% block auth_content %}`, que estas páginas nunca sobreescribían. Resultado: cualquiera sin sesión que visitara `/terms/`, `/privacy/` o `/account-deletion/` veía la página **vacía** (sin contenido, sin error visible). Esto explica por qué el usuario percibía que las URLs "no funcionan" — Django respondía 200 OK igual, pero sin nada que mostrar. No es un bug nuevo introducido en esta tarea: es preexistente, nunca antes cubierto por tests.

**Resolución:**
- **Punto 1 y 3 (web):** el contenido de cada página legal se extrajo a un partial (`core/_terms_body.html`, `_privacy_body.html`, `_account_deletion_body.html`, `_feedback_body.html`), incluido desde **ambos** bloques (`content` y `auth_content`) para que se vea igual logueado o no. Footer global nuevo (`components/footer.html`) agregado a `base.html` con links a Términos/Privacidad/Reportar, visible en todas las pantallas (autenticadas y no), dentro de `<main>` para heredar el margen del sidebar sin CSS/JS adicional.
- **Punto 3 (mobile):** `AndroidManifest.xml` no declaraba `<queries>` para `VIEW`+`https`, requerido en Android 11+ para que `url_launcher` pueda abrir links externos — agregado junto al de `PROCESS_TEXT` ya existente. `about_screen.dart` no manejaba ningún error al abrir un link (`launchUrl` sin try/catch ni chequeo de resultado); ahora muestra un snackbar si falla.
- **Punto 2 (mobile):** constante nueva `AppRadius` (`core/theme/app_radius.dart`, solo `card = 16`). Se corrigieron 4 `Card` que pisaban el theme global (`CardThemeData` en `app.dart`, radio 16) con un radio hardcodeado de 12 (`savings_list_screen.dart`, `saving_detail_screen.dart`, `categories_screen.dart`, `dashboard_screen.dart`). Decisión explícita del usuario: no se tocaron las listas de Gastos/Ingresos (`ExpenseTile`/filas planas sin Card) — cambiar ese diseño a tarjetas individuales habría alterado el look de las pantallas más usadas de la app, fuera del alcance pedido ("solo unificar el radio existente").
- **Punto 4 (mobile):** `register_screen.dart` directamente no tenía el ícono de mostrar/ocultar contraseña (a diferencia de `login_screen.dart`, que sí lo tenía) — no era un bug de icono roto, el botón no existía. Agregado en ambos campos (contraseña y confirmación), cada uno con su propio estado independiente.
- **Punto 5 (mobile):** `login_screen.dart` navegaba a `/register` con `context.go(...)` en vez de `context.push(...)` — `go()` reemplaza el stack de navegación en vez de apilarlo, por eso Flutter no podía mostrar el botón de volver automático (no había nada debajo en el stack al cual volver). Cambiado a `push()`.
- **Punto 6:** `account_deletion.html` ya prometía un flujo de borrado "sin loguearse" vía el formulario de Reportar/Sugerir, pero `FeedbackView` tenía `LoginRequiredMixin` — el texto legal prometía algo que el código no permitía. Se quitó el mixin; `FeedbackForm` ahora pide el email como campo obligatorio solo cuando no hay sesión (`require_email` en `__init__`), para poder identificar la cuenta a borrar. El texto de `terms.html` y `privacy.html` se actualizó para mencionar explícitamente esta vía sin loguearse en la sección de eliminación de cuenta (antes solo estaba en el footer de `account_deletion.html`, nunca en el cuerpo de los otros dos documentos).
- Tests nuevos: 8 en Django (`TestFeedbackViewAnonymous`, `TestLegalPagesRenderForBothAuthStates`, `TestAppFooterLegalLinks`), 9 en Flutter (`register_screen_test.dart`, navegación + toggle de contraseña).
- Al correr la suite completa se encontró además un test preexistente frágil (`TestRecurringAutoDebit::test_list_no_badge_for_regular_recurring`, de DT-089) que buscaba la cadena "débito automático" en toda la página en vez de solo en la tabla de gastos fijos — rompía apenas esa frase aparecía en el modal de "novedades" (`WHATS_NEW`) por cualquier otro motivo. Se acotó la búsqueda al `<tbody>` de la tabla.

**Ampliación posterior — radio de los campos de texto:** el usuario preguntó si los campos de Nuevo Gasto/Ingreso también debían tener bordes redondeados. A diferencia del punto 2 (que era una inconsistencia real entre pantallas), los inputs ya eran consistentes entre sí — las 15 pantallas con formularios usaban `OutlineInputBorder()` sin personalizar, heredando el radio chico por defecto de Material 3 (~4px), que contrastaba visualmente con el radio 16 ya unificado en los `Card`. Decisión del usuario: unificar a 16px en toda la app, vía theme global en vez de archivo por archivo. Se agregó `inputDecorationTheme` en `app.dart` (mismo `AppRadius.card`) y se quitaron los 52 `border: OutlineInputBorder()` explícitos en 14 pantallas (el theme global no sobreescribe un `border` puesto a mano en el widget, así que había que eliminarlos para que el theme tomara efecto). `settings_screen.dart` tenía además su propia constante `_inputBorder` con radio 12 hardcodeado — corregida para usar `AppRadius.card`.

---

### DT-091 — Web: selector de color sin colores visibles en Nueva/Editar Meta de Ahorro

**Estado:** ✅ Resuelto (v1.35.4)

Encontrado probando DT-067 en local: en `/savings/new` (y presumiblemente `/savings/edit/<id>`), la sección "Color" del formulario muestra 4 círculos de radio nativos sin color — ninguna de las 4 opciones (verde/azul/rojo/naranja, `SAVING_COLORS` en `apps/savings/forms.py`) se ve pintada.

**Why:** `templates/savings/saving_form.html` pinta cada opción con `<div class="color-btn" data-color-bg="{{ value }}">`, un patrón que depende de JS (`initDynamicColors()` en `static/js/main.js`, que busca `[data-color-bg]` y setea `style.backgroundColor` en runtime) **y** de una clase CSS `.color-btn` que nunca se definió en ningún `.css` del proyecto — sin esa clase el `<div>` no tiene tamaño (0x0), así que aunque el JS aplicara el color no habría nada visible, solo el `<input type="radio">` nativo del navegador por detrás.

**Contraste con el patrón que sí funciona:** `templates/categories/category_form.html` resuelve el mismo problema (selector de color para categorías) con `style="background-color:{{ hex }}"` **inline, renderizado directamente por Django** — sin depender de JS ni de una clase CSS externa. Es el patrón correcto y ya probado en el proyecto; `saving_form.html` quedó con una implementación distinta y rota, probablemente escrita antes de que existiera el patrón de categorías.

**Camino de resolución:** reescribir la sección "Color" de `saving_form.html` siguiendo el mismo patrón que `category_form.html` (clase `color-swatch` + `style="background-color:{{ hex }}"` inline), reemplazando el `data-color-bg` + clase CSS inexistente. Revisar también si `saving_form.html` reutiliza el mismo bloque para editar una meta existente (no solo crear) para no dejar ese caso sin corregir.

**Resolución (2026-11-19, v1.35.4):** cada opción es un `<span class="color-swatch" style="background-color:...">` junto a un radio `visually-hidden`. A diferencia de categorías (que usa botones + JS porque tiene color libre), acá son 4 opciones fijas, así que la elegida se marca solo con CSS (`.color-option input:checked + .color-swatch`, mismo borde que `.color-swatch--active`, con variante dark) y el foco de teclado con `:focus-visible`. Crear y editar comparten el template, así que quedan corregidos los dos. Test en `TestSavingUpdateView`.

---

### DT-092 — Política de Privacidad no mencionaba a Sentry como proveedor de terceros

**Estado:** ✅ Resuelto (v1.29.3)

Encontrado al completar el formulario de "Seguridad de los datos" de Google Play Console: la app declara (correctamente) que comparte "Registros de fallos" con un tercero con fines de "Análisis", porque Sentry está activo en producción (`SENTRY_DSN` configurado en Render, `config/settings/prod.py`). Pero `templates/core/_privacy_body.html` solo mencionaba a Render, Cloudflare R2 y Brevo como proveedores — Sentry nunca apareció, pese a que `sentry_sdk.init()` corre en cada deploy con esa variable seteada.

**Why:** una Política de Privacidad que no coincide con lo declarado en el formulario de Data Safety de Google Play es un riesgo de rechazo en la revisión, y más importante, no es honesta con el usuario sobre a dónde van sus datos — aunque sea un dato técnico sin PII (`send_default_pii=False` ya estaba configurado, así que Sentry no recibe IP, nombre, email ni datos financieros).

**Resolución:** se agregó una oración a la sección 3 ("Dónde se almacenan tus datos") nombrando a Sentry y aclarando que los registros de error no incluyen información personal ni financiera. Se actualizó también la sección 2 para reflejar que existe esa única excepción al "no compartimos con terceros". Fecha de "última actualización" del documento actualizada a octubre 2026.

---

### DT-093 — API: sin rate limiting en registro y password-reset

**Estado:** ✅ Resuelto (parcial — solo API, ver nota)

Encontrado en una auditoría de seguridad de 20 puntos pedida por el usuario (checklist genérico de un video, contrastada contra el código real). `django-axes` protege el login (web y, por transitividad, también el login de la API, porque `TokenObtainPairSerializer.validate()` pasa por `django.contrib.auth.authenticate()` → `AxesStandaloneBackend`), pero `RegisterView`, `PasswordResetRequestView` y `PasswordResetConfirmView` (`apps/api/v1/views/auth.py`) eran `AllowAny` sin ningún límite de requests.

**Why:** sin límite, un script simple puede crear cuentas en loop o disparar `PasswordResetRequestView` repetidamente — cada llamada exitosa manda un email real vía Brevo, con costo y cuota limitada. Es un vector de abuso barato de explotar y barato de cerrar.

**Resolución:**
- `REST_FRAMEWORK` (`config/settings/base.py`) gana `DEFAULT_THROTTLE_CLASSES` (`ScopedRateThrottle`) y `DEFAULT_THROTTLE_RATES` (`register: 5/hour`, `password_reset: 5/hour`). `ScopedRateThrottle` solo actúa sobre vistas que declaran `throttle_scope` explícitamente — no afecta a ningún otro endpoint existente.
- `RegisterView.throttle_scope = "register"`; `PasswordResetRequestView` y `PasswordResetConfirmView` comparten `throttle_scope = "password_reset"` (mismo límite, mismo "bucket" — tiene sentido porque ambos pasos del mismo flujo deberían contar juntos).
- **Gotcha de testing descubierto en el camino:** `SimpleRateThrottle.THROTTLE_RATES` (clase base de `ScopedRateThrottle`, en DRF) se fija como atributo de **clase** al importar el módulo — lee `api_settings.DEFAULT_THROTTLE_RATES` una sola vez. La señal `setting_changed` recarga `api_settings`, pero no reasigna ese atributo ya fijado, así que `override_settings(REST_FRAMEWORK=...)` dentro de un test individual **no cambia el límite efectivo** en ese test — sigue rigiendo el valor real de `base.py`. Los tests de throttling se escribieron contra el límite real (`settings.REST_FRAMEWORK["DEFAULT_THROTTLE_RATES"][...]`, leído dinámicamente) en vez de intentar sobreescribirlo.
- Se agregó una fixture `autouse=True` en `conftest.py` raíz (`_clear_throttle_cache`) que limpia `django.core.cache.cache` antes y después de cada test — sin esto, el `LocMemCache` (backend de cache del proyecto) persiste hits de throttling entre tests de toda la suite, no solo entre los de auth, y podía bloquear tests no relacionados que pegan varias veces al mismo endpoint en la misma corrida de pytest.
- **Alcance diferido explícitamente:** las vistas web equivalentes (`apps/users/views.py::RegisterView`, `BrevoPasswordResetView`) son Django CBVs normales, no DRF — `ScopedRateThrottle` no aplica ahí. Decisión confirmada con el usuario: queda fuera de esta tarea: usar la UI no es tan barato de scriptear a mano como golpear la API de login mobile, y el fix equivalente requeriría otra herramienta (`django-ratelimit` o un mecanismo casero con cache). Si se retoma, el camino de resolución es ese.
- 2 tests nuevos en `apps/api/tests/test_auth.py` (`TestAuthEndpointsThrottling`): confirman que tras `N` requests exitosos (`N` = el límite real configurado) el siguiente devuelve `429`.

---

### DT-094 — Importador de PDF: validación solo por extensión del nombre

**Estado:** ✅ Resuelto

Otro hallazgo de la misma auditoría de seguridad: `ExpenseImportView.post()` (`apps/expenses/views.py`) validaba el PDF del resumen de tarjeta solo chequeando que el nombre del archivo terminara en `.pdf` (`pdf_file.name.lower().endswith(".pdf")`). Un archivo con extensión falsa llegaba a escribirse a disco (`NamedTemporaryFile`) y recién fallaba al intentar parsearlo con `pdfplumber`.

**Why:** el riesgo real resultó menor de lo que sugería el checklist genérico de origen — el `try/except Exception` ya capturaba el fallo de `pdfplumber` sin crashear ni filtrar detalles al usuario, y Django ya limitaba el tamaño de upload a 2.5MB por el default implícito (`DATA_UPLOAD_MAX_MEMORY_SIZE`/`FILE_UPLOAD_MAX_MEMORY_SIZE`, nunca declarados explícitamente). Aun así, validar solo por nombre es una práctica floja fácil de mejorar, y el límite de tamaño implícito no documentado es un accidente de configuración, no una decisión.

**Resolución:**
- `ExpenseImportView.post()` ahora valida la firma real del archivo (magic bytes) antes de escribirlo a disco: los primeros 5 bytes deben ser `%PDF-` (la firma estándar de cualquier PDF válido, independiente del nombre). Si no coincide, se rechaza con un mensaje claro ("El archivo no es un PDF válido.") sin llegar a tocar el filesystem ni a `pdfplumber`.
- `config/settings/base.py` declara explícitamente `DATA_UPLOAD_MAX_MEMORY_SIZE` y `FILE_UPLOAD_MAX_MEMORY_SIZE` en 5MB — mismo orden de magnitud que el default implícito de Django, pero ahora es una decisión documentada en vez de un accidente. Es el único endpoint de upload del proyecto, así que el límite global no afecta nada más.
- 4 tests nuevos en `apps/expenses/tests/test_views.py` (`TestExpenseImportViewFileValidation`): sin archivo, nombre sin extensión `.pdf`, contenido falso con nombre `.pdf` (rechazado por la firma), y un PDF con firma válida pero sin transacciones parseables (debe pasar la validación de firma y fallar después, en el parseo — error distinto).

---

### DT-095 — Sin protección contra bots en registro y feedback

**Estado:** ✅ Resuelto

Tercer y último punto de la auditoría de seguridad de 20 puntos: ni `RegisterForm` (alta de cuenta, web) ni `FeedbackForm` (reporte/sugerencia, accesible sin login) tenían ningún mecanismo contra bots — ningún captcha, ningún honeypot. Ambos son formularios públicos: `RegisterView` es de alta libre, y `FeedbackView` perdió su `LoginRequiredMixin` en DT-090 para permitir pedir eliminación de cuenta sin sesión.

**Why:** sin protección, un bot puede completar cualquiera de los dos formularios en loop. El de registro ya está mitigado parcialmente por el rate limiting de DT-093 (API) y por `django-axes` en el login, pero el formulario web de registro y el de feedback seguían abiertos. Un captcha real (reCAPTCHA/hCaptcha/Turnstile) agrega fricción real al usuario y una dependencia de un servicio de terceros — para el volumen de tráfico actual de la app, un honeypot es la opción de menor costo que igual corta el tipo de bot más común (uno que completa todos los campos del formulario, sin lógica para detectar ni evitar campos ocultos).

**Resolución:**
- `HoneypotMixin` nuevo en `apps/core/forms.py`: agrega un campo `website` (`CharField`, `required=False`) a cualquier form que lo herede. `clean_website()` rechaza el envío con un `ValidationError` genérico si el campo llega con contenido — sin decirle al bot específicamente que fue el honeypot el que lo detectó.
- El campo se oculta en el template, no en el form: `style="position:absolute; left:-9999px; top:-9999px;"` en vez de `type="hidden"`, porque algunos bots más sofisticados saltean específicamente los campos `hidden`. `tabindex="-1"` y `aria-hidden="true"` evitan además que quede en el flujo de tabulación o que un lector de pantalla lo anuncie a un usuario real con alguna necesidad de accesibilidad.
- `RegisterForm` (`apps/users/forms.py`) y `FeedbackForm` (`apps/core/forms.py`) ahora heredan de `HoneypotMixin`. `templates/users/register.html` y `templates/core/_feedback_body.html` renderizan `{{ form.website }}` dentro del wrapper oculto.
- `FeedbackForm` se renderiza desde un único partial (`_feedback_body.html`, incluido tanto en el bloque `content` como `auth_content` del template padre — ver DT-090), así que un solo honeypot cubre el formulario con y sin sesión.
- Alcance explícitamente acotado a estos 2 formularios (los únicos públicos sin ya tener otra mitigación): el login ya tiene `django-axes`, y los endpoints de la API ya tienen el throttling de DT-093 — un honeypot no aplica a una API JSON (no hay HTML que un bot "vea" ni evite).
- Tests nuevos: `apps/core/tests/test_forms.py` (nuevo archivo, 3 tests directos del mixin con un form dummy, sin necesitar DB), más 1 test en `apps/users/tests/test_views.py` y 1 en `apps/core/tests/test_feedback.py` confirmando que el envío con el honeypot completado no crea el usuario / no manda el email.

---

## D-015 — Deudas técnicas descartadas

Ítems evaluados y descartados conscientemente. Se registran para evitar re-evaluarlos sin contexto.

### DTD-002 — Consistencia visual de categorías Sistema

**Estado:** 🚫 Descartado

**Motivo:** El comportamiento es correcto y uniforme — cualquier grupo (Sistema o usuario) permite agregar subcategorías propias, y las subcategorías de Sistema no tienen editar/eliminar. La aparente inconsistencia reportada era confusión visual por el estado colapsado/expandido, no un bug real. No requiere cambios.

---

### DTD-003 — Estado expandido de grupos en Categorías

**Estado:** 🚫 Descartado

**Motivo:** El comportamiento actual es correcto: todos los grupos arrancan expandidos en la primera visita y el estado se persiste en `localStorage` por ID de grupo (`category_collapsed_groups`). Si un grupo aparece expandido es porque el usuario nunca lo cerró, no porque haya una lógica inconsistente. Cambiar el default a "colapsado" perjudicaría la primera experiencia obligando al usuario a expandir todo. No requiere cambios.

---

### DTD-001 — Presupuestos por categoría

**Estado:** 🚫 Descartado

**Motivo:** Agrega complejidad de configuración (el usuario debe definir límites por categoría cada mes) sin un beneficio claro dado el flujo actual de la app. Los gastos fijos ya cubren el caso de uso de control de compromisos mensuales. Reevaluar si surge demanda concreta de usuarios.

---

### DTD-004 — Gastos fijos: "el selector de fecha se traba" (DT-104)

**Estado:** 🚫 Descartado

**Motivo:** reporte de un tester de TestFi (D-021). El formulario de gastos fijos no tiene selector de fecha: el día de vencimiento es un desplegable de 28 opciones. Se probó en el emulador a 360 dp: abrirlo, desplazarse y elegir un día; abrirlo y cerrarlo varias veces seguidas con "atrás"; y abrirlo con el teclado visible. Nunca se trabó. Lo único raro era que el menú ocupaba casi toda la pantalla y tapaba el formulario, lo que pudo dar la impresión de una app "congelada". Por eso, aunque no es un bug, se limitó la altura del menú (`menuMaxHeight: 400`, unos 8 días visibles) para que el formulario siga viéndose detrás.

---

### DTD-005 — Resend sin dominio verificado (DT-001)

**Estado:** 🚫 Descartado

**Motivo:** el proyecto dejó de usar Resend. Todos los emails salen por la API de Brevo con el dominio `controldegastos.ar` autenticado (DKIM y DMARC, D-020), así que ya no hay remitente ni destinatarios restringidos que desbloquear.

---

## D-017 — Arquitectura de infraestructura en producción

**Fecha:** 2026-05-13
**Estado:** ✅ Verificado y en producción

### Arquitectura real

| Componente | Proveedor | Detalle |
| ---------- | --------- | ------- |
| **Hosting** | Render Free | `control-gastos-fr8z.onrender.com` |
| **Base de datos** | Render PostgreSQL Free | Host interno `dpg-d5e5c8ili9vc73et5r90-a` |
| **Email transaccional** | Brevo API HTTP | Reset, verificación, bienvenida, feedback |
| **Backups DB** | Cloudflare R2 | Dump diario via GitHub Actions, `pg_dump` |
| **Error tracking** | Sentry | DSN configurado en Render |
| **CI/CD** | GitHub Actions | Push a `main` → deploy automático |

### Decisiones tomadas

- **Brevo en lugar de Resend/SMTP**: Render Free bloquea puertos SMTP (25, 465, 587). Brevo ofrece API HTTP sin restricciones. Resend requería dominio propio verificado. Ver D-013.
- **Render PostgreSQL en lugar de Neon**: DB gestionada por el mismo proveedor de hosting. Sin dependencia externa adicional.
- **Cloudflare R2 para backups**: Render Free no incluye backups automáticos ni acceso externo a la DB. El dump se hace desde GitHub Actions usando `DATABASE_URL` con el external URL de Render. R2 tiene 10 GB free tier.

### Variables de entorno activas (sin secretos)

```env
ALLOWED_HOSTS=control-gastos-fr8z.onrender.com
DJANGO_SETTINGS_MODULE=config.settings.prod
DEBUG=False
ADMIN_EMAIL=kachuk_nm@hotmail.com
FEEDBACK_EMAIL=kachuk_nm@hotmail.com
SERVER_EMAIL=kachuknm@gmail.com
```

Secretos gestionados en Render Dashboard: `SECRET_KEY`, `DB_*`, `BREVO_API_KEY`, `SENTRY_DSN`.

### Variables huérfanas a limpiar

Las siguientes variables están en Render pero no tienen efecto (código migró a Brevo HTTP):

- `DEFAULT_FROM_EMAIL`, `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_PORT`, `EMAIL_USE_SSL`, `EMAIL_USE_TLS`, `RESEND_API_KEY`

---

## D-016 — Roadmap de lanzamiento público

**Fecha:** 2026-05-11

**Estado:** ✅ Lanzada. App Android 1.27.2+37 publicada en Google Play (producción, solo Argentina) el 2026-11-13; web en `controldegastos.ar` desde la 1.29.5.

Hoja de ruta para preparar la app para usuarios reales. Ítems ordenados por prioridad y dependencias.

**Prerequisito bloqueante:** DT-001 resuelto con Brevo API (Render Free bloquea SMTP; se usa HTTP API en su lugar).

### RL-001 — Recuperar contraseña (P0)

**Estado:** ✅ Resuelto (v0.25.0)

Flujo completo implementado con `BrevoPasswordResetView` que envía via Brevo API HTTP para evitar el bloqueo SMTP de Render Free. Probado en producción.

### RL-002 — Landing page pública (P1)

**Estado:** ✅ Resuelto (e11b874)

Vista pública en `/` que muestra la app a usuarios no autenticados. Los autenticados redirigen al dashboard.

**Tareas:**

- `LandingView` en `apps/core/views.py`
- Template `templates/core/landing.html` con hero, features y CTA
- Lógica de redirección en `apps/reports/views.py`
- Secciones: hero, features (Gastos/Ingresos/Ahorros/Dashboard), CTA registro/login, footer con links legales

### RL-003 — Términos y condiciones (P1)

**Estado:** ✅ Resuelto (v0.26.0)

**Tareas:**

- `TermsView` + URL `/terms/` en `apps/core/`
- Template `templates/core/terms.html`
- Checkbox "Acepto los términos" en formulario de registro (`apps/users/forms.py`)
- Links en footer (`templates/base.html`) y página de registro

**Contenido clave:** uso personal no comercial, no somos asesores financieros, datos en servidores de Render, derecho a eliminar cuenta.

### RL-004 — Política de privacidad (P1)

**Estado:** ✅ Resuelto (v0.26.0)

**Tareas:**

- `PrivacyView` + URL `/privacy/` en `apps/core/`
- Template `templates/core/privacy.html`
- Link en footer

**Contenido clave:** qué datos se recopilan (email, transacciones), cómo se usan (solo para la app), no se venden datos, cómo eliminar cuenta, cookies (sesión y CSRF).

### RL-005 — Confirmación de email (P1)

**Estado:** ✅ Resuelto (v0.28.0)

**Implementación:**

- Campo `email_verified` en `apps/users/models.py` + migración `0002_email_verified.py`
- `apps/users/tokens.py` — `EmailVerificationTokenGenerator` basado en `PasswordResetTokenGenerator`; el token se invalida automáticamente al verificar (el hash incluye `email_verified`)
- `_send_verification_email()` en `apps/users/views.py` — envía link via Brevo API; link válido 7 días
- `VerifyEmailView` — GET con `uidb64` + `token`; setea `email_verified=True` y redirige
- `ResendVerificationView` — reenvío manual desde dashboard
- Banner en `base.html` para usuarios no verificados

**Flujo:** Registro → email con link → click → `email_verified=True` → banner desaparece

### RL-006 — Backup automático de DB (P1)

**Estado:** ✅ Resuelto (v0.27.0)

Debe implementarse **antes del lanzamiento**, no después. Pérdida de datos en el primer día sería catastrófica.

**Tareas:**

- Script `scripts/backup_db.sh` con `pg_dump` + subida a S3 o Cloudflare R2
- GitHub Action con cron diario (`.github/workflows/backup.yml`)
- Documentar proceso de restore en `docs/BACKUP.md`

**Alternativa:** Render plan pago ($7/mes) incluye backups automáticos — evaluar según costo vs. complejidad.

### RL-007 — Email de bienvenida (P2)

**Estado:** ✅ Resuelto (v0.30.0)

**Implementación:**

- Template `templates/users/emails/welcome.txt` con tips de uso (registrar gasto, categorías, presupuestos, metas)
- `_send_welcome_email(user)` en `apps/users/views.py` — envía via Brevo API
- Llamado desde `VerifyEmailView` solo en la primera verificación exitosa

### RL-008 — Tour / guía inicial (P2)

**Estado:** ✅ Resuelto (v0.32.0 — Shepherd.js)

**Tareas:**

- Campo `has_seen_tour` en `apps/users/models.py`
- Integrar Shepherd.js o librería similar
- Definir pasos: dashboard → registrar gasto → metas de ahorro → categorías
- Activar en primer login, botón "Ver tour de nuevo" en perfil

**Orden de ejecución sugerido:**

```text
Prerequisito:  DT-001 — dominio verificado en Resend

Semana 1:      RL-001 Recuperar contraseña
               RL-003 Términos y condiciones
               RL-004 Política de privacidad

Semana 2:      RL-006 Backup DB  ← antes del lanzamiento
               RL-002 Landing page
               RL-005 Confirmación de email

Semana 3:      RL-007 Email de bienvenida
               RL-008 Tour inicial
```

**Checklist pre-lanzamiento consolidado** _(actualizado 2026-05-12)_

#### ✅ Completado

- [x] Recuperar contraseña (RL-001) — `ca5ce04`
- [x] Landing page pública (RL-002) — `e11b874`
- [x] Términos y condiciones (RL-003) — `3746b96`
- [x] Política de privacidad (RL-004) — `3746b96`
- [x] Checkbox aceptación en registro — `3746b96`
- [x] Seguridad prod: DEBUG=False, SECRET_KEY, ALLOWED_HOSTS
- [x] Healthcheck `/healthz/` con throttling
- [x] Sentry para errores
- [x] `check --deploy` en CI (ci.yml línea 189)
- [x] Rate limiting (django-axes)
- [x] CSP headers
- [x] HTTPS hardening (HSTS, cookies secure)

#### P0 — Bloqueantes

- [x] `render.yaml` versionado en repo (config declarativa de deploy) — resuelto v0.29.0
- [x] Docs email unificados (README actualizado para reflejar Brevo) — resuelto v0.29.0

#### P1 — Muy recomendados

- [x] Confirmación de email al registrarse (RL-005) — resuelto v0.28.0
- [x] Backup automático de DB (RL-006) — workflow diario a Cloudflare R2, probado en producción
- [x] Smoke tests post-deploy — resuelto v0.31.0 (`.github/workflows/smoke.yml`)
- [x] SLA mínimo documentado (qué esperar en plan free) — resuelto v0.31.0 (README)

#### P2 — Nice to have

- [x] Email de bienvenida (RL-007) — resuelto v0.30.0
- [x] Tour / guía inicial (RL-008) — resuelto v0.32.0 (Shepherd.js)
- [ ] Prueba de restore de backup — 1 hora

#### Verificaciones manuales

- [x] URL de Render funcionando — confirmado en QA (2026-05-13)
- [x] Variables de entorno en Render correctas — confirmado en QA (2026-05-13)
- [x] Brevo: dominio verificado, SPF/DKIM configurado — `controldegastos.ar` con DKIM, SPF y DMARC en pass (D-020, 2026-11-10)
- [ ] Probar envío real de email (verificación + reset password) — el reset se probó en producción el 2026-11-10 (D-020); falta la verificación de email
- [ ] Probar registro completo como usuario nuevo (email verificación + bienvenida)
- [ ] Probar en mobile (tour + navegación general)

---

## D-018 — Gastos Compartidos: modelo sin cuenta para el miembro

**Fecha:** 2026-06-01
**Estado:** ✅ Implementado (v1.6.0)

### Contexto
Se necesitaba un módulo para que una persona registre gastos del hogar indicando quién pagó cada cosa (ej: Nico pagó la luz, Pedro pagó el super).

### Decisión
Implementar `HouseholdMember` como un modelo simple de nombre, sin cuenta en la app. El dueño de la cuenta registra todos los gastos y asigna el pagador.

### Justificación
- Cubre el 90% del caso de uso sin la complejidad de invitaciones, tokens de aceptación y permisos multi-usuario.
- El miembro no necesita cuenta para que el registro sea útil — la app es una herramienta de registro personal, no colaborativa.
- Si en el futuro hay demanda de que el miembro cargue sus propios gastos, el modelo `HouseholdMember` puede evolucionar a un sistema de invitación por email vinculando a un `User`.

### Riesgo aceptado
El miembro no puede cargar gastos por su cuenta ni ver el historial. Si el dueño de la cuenta borra un miembro, los gastos quedan sin pagador asignado (campo `paid_by` en NULL). Aceptable para el MVP.

---

## D-019 — Notificaciones push: diseño y Fase A (registro de token)

**Fecha:** 2026-10-30
**Estado:** ✅ Implementado (Fases A-D en Mobile 1.26.0+34, publicada el 2026-11-09; Fase E completa en Mobile 1.36.0+47 / Web 1.40.0)

### Contexto
El proyecto no tenía ningún sistema de notificaciones (push, email proactivo, ni recordatorios programados) — todo lo relacionado a "alertas" (`monthly_alert_threshold`, `alert_threshold`) es puramente pasivo: se calcula y muestra solo cuando el usuario abre el dashboard. Se decidió construir la primera notificación proactiva real: recordatorio push de gastos fijos próximos a vencer.

### Diseño de producto acordado
- **Canal**: push notification (mobile), vía Firebase Cloud Messaging (FCM). No email para esta fase.
- **Anticipación**: 3 días antes del `due_day` del gasto fijo.
- **Mensaje diferenciado por `is_auto_debit`** (ver DT-089): un gasto fijo normal recibe un tono de acción pendiente ("Tu [nombre] vence en 3 días"); uno marcado como débito automático recibe un mensaje informativo sin urgencia ("Tu [nombre] se debita automáticamente en 3 días") — coherente con el criterio ya aplicado en DT-089 de no tratar el débito automático como algo que el usuario deba "hacer".
- **Disparador**: GitHub Actions cron diario (mismo patrón que `.github/workflows/backup.yml`), no Celery — evita agregar un broker/worker nuevo a la infraestructura para una tarea que corre una vez al día.

### Plan de fases
- **Fase A (✅ completa, esta entrada)**: app `apps/notifications` nueva, modelo `DeviceToken` (token FCM por usuario/dispositivo, único a nivel global porque Firebase puede reasignar un token a otra instalación), endpoint `POST/DELETE /api/v1/notifications/device-token/` para que mobile registre/desregistre su token al loguearse/desloguearse. Sin envío de ningún push todavía — solo la base de datos de tokens.
- **Fase B (✅ completa)**: integración real de Firebase, dividida en dos entregas:
  - **B1 (✅ completa)**: envío desde Django vía `firebase-admin`.
  - **B2 (✅ completa)**: SDK en Flutter (`firebase_core`, `firebase_messaging`), `google-services.json`, permiso de notificaciones y registro/desregistro del dispositivo contra el endpoint de la Fase A.
- **Fase C (✅ completa)**: recordatorios reales, divididos en dos entregas:
  - **C1 (✅ completa)**: management command que recorre `RecurringExpense` activos, calcula vencimientos a 3 días, dispara el push y evita reenvíos duplicados.
  - **C2 (✅ completa)**: cómo se ve el aviso en mobile (ícono, canal propio, app en primer plano, navegación al tocarlo).
  - **C3a (✅ completa)**: historial de avisos y preferencia para desactivar los recordatorios (backend).
  - **C3b (✅ completa)**: campanita en el dashboard mobile con punto de no leídos y pantalla de notificaciones.
- **Fase D (✅ completa)**: workflow de GitHub Actions con el cron diario contra producción.

### Fase A — Resolución técnica
- `apps/notifications/models.py`: `DeviceToken` (`user` FK, `token` único, `platform` choices ANDROID/IOS default ANDROID, `is_active`, `last_used_at` auto_now). `unique=True` en `token` en vez de `unique_together` con `user`, porque el mismo token físico de Firebase puede pertenecer a usuarios distintos a lo largo del tiempo (reinstalación en otro dispositivo/cuenta) — nunca a dos usuarios a la vez.
- `apps/api/v1/views/notifications.py::DeviceTokenView`: `POST` usa `update_or_create` por `token` — si el token ya existe (de otro usuario o inactivo), lo reasigna/reactiva en vez de fallar por duplicado. `DELETE` desactiva (no borra) el token del usuario autenticado al desloguearse, y es un no-op silencioso si el token no le pertenece (evita que un usuario pueda desactivar el dispositivo de otro a través del endpoint).
- 16 tests nuevos (`apps/notifications/tests/test_models.py`, `apps/api/tests/test_notifications.py`), cubriendo: creación, unicidad del token, reasignación entre usuarios, reactivación, y que no se pueda desactivar un token ajeno.

### Fase B1 — Resolución técnica (envío desde backend)
- **Proyecto Firebase**: `control-de-gastos-3a281`, app Android `app.controlgastos`. Solo Android en esta fase.
- **Credenciales**: `FIREBASE_CREDENTIALS_PATH` apunta al JSON de la cuenta de servicio, guardado fuera del repo. En Render se carga como Secret File (`/etc/secrets/`) en vez de pegar el JSON en una variable de entorno: evita problemas de saltos de línea en la clave privada y permite usar el mismo mecanismo (ruta a archivo) en local y en producción. Vacía = envío desactivado, con un warning en el log; no rompe nada.
- `apps/notifications/services.py::send_push_to_user(user, title, body, data)`: envía con `send_each_for_multicast` a todos los tokens activos del usuario y devuelve cuántos lo recibieron. La app de Firebase se inicializa de forma perezosa en el primer envío, no al arrancar Django, para que un problema de credenciales no tumbe el servidor web.
- **Limpieza de tokens**: solo `UnregisteredError` y `SenderIdMismatchError` desactivan el token (app desinstalada o token de otro proyecto). Un error transitorio (`UnavailableError`, cuota) no lo desactiva, para no perder dispositivos válidos por una caída momentánea de FCM.
- `send_test_push <username>`: management command para verificar el circuito de punta a punta antes de la Fase C.
- `google-services.json` en `.gitignore`: no es un secreto fuerte, pero se descarga de la consola de Firebase y no hace falta versionarlo (el build de mobile es local).
- 9 tests nuevos (`apps/notifications/tests/test_services.py`), mockeando solo la llamada a Firebase (API externa): envío desactivado sin credenciales, sin tokens activos, aislamiento por usuario, contenido del mensaje, desactivación de tokens inválidos, errores transitorios y el comando.

### Fase B2 — Resolución técnica (registro desde mobile)
- **FID en vez de token FCM**: `firebase_messaging` 17 deprecó `getToken()`/`onTokenRefresh` y `firebase-admin` 7 deprecó `MulticastMessage(tokens=)`. Ambos reemplazos apuntan al mismo identificador: el Firebase Installation ID (FID). Se adoptó FID en las dos puntas (`register()`/`onRegistered`/`unregister()` en Flutter, `MulticastMessage(fids=)` en Django) para no construir la feature sobre APIs ya deprecadas. No hizo falta migrar datos: ningún dispositivo se había registrado todavía. El campo `DeviceToken.token` guarda el FID; no se renombró para no generar una migración solo cosmética.
- **Flag obligatorio en el manifest**: el registro por FID está deshabilitado por defecto en Android. Sin `<meta-data android:name="firebase_messaging_installation_id_enabled" android:value="true"/>` en `AndroidManifest.xml`, `register()` falla con `IllegalStateException: API disabled`.
- **FID persistido en el dispositivo** (`SharedPreferences`, clave `push_registered_fid`): Android no garantiza volver a emitir `onRegistered` en cada arranque si la app ya estaba registrada. Guardarlo permite reenviarlo al backend en cada arranque con sesión (reactiva el dispositivo y actualiza `last_used_at`) y saber cuál desactivar en el logout. Si el envío al backend falla por red, el FID queda guardado igual y se reintenta en el próximo arranque.
- **Ciclo de vida**: el registro se dispara tras el login y al arrancar con sesión, sin bloquear la UI (`unawaited`). El push nunca rompe el login: cualquier error se registra con `debugPrint` y se sigue. En el logout se desregistra **antes** de borrar el JWT (el `DELETE` del backend necesita saber qué usuario desactiva) y con un timeout de 5 s para que un backend caído no trabe el cierre de sesión.
- **Verificación end-to-end en emulador** (Pixel 8, API 34 con Google Play, backend local): registro del FID, push de `send_test_push` recibido con la app en segundo plano, y logout que desactiva el dispositivo (un segundo envío llega a 0 dispositivos).
- 11 tests nuevos en mobile: `test/unit/push_notification_service_test.dart` (permiso denegado, registro, envío y persistencia del FID, reenvío del FID guardado, falla de red, desregistro) y 3 en `auth_provider_test.dart` (registro tras login, login exitoso aunque falle el push, desregistro antes del JWT y logout aunque falle el push).

### Fase C1 — Resolución técnica (recordatorios desde backend)
- **Un push agrupado por usuario y por día** (decisión de producto): si vencen varios gastos fijos el mismo día, llega una sola notificación con todos (ej. "En 3 días vencen Alquiler y Luz; se debita automáticamente Internet."), en vez de una por gasto. Los débitos automáticos se incluyen con tono informativo, como se acordó en el diseño (DT-089).
- **Qué gastos se avisan** (`apps/notifications/reminders.py::recurrings_due_on`): activos, de usuarios con al menos un dispositivo activo, con vencimiento exactamente dentro de 3 días (`timezone.localdate()`, hora de Argentina), sin pago registrado en el mes de ese vencimiento y cuyo `start_date` no sea posterior a ese mes.
- **Día de vencimiento inexistente**: un gasto con `due_day` 29-31 vence el último día del mes en los meses más cortos (ej. día 31 → 30/11 o 28/2). Sin esto, esos gastos nunca recibirían aviso en esos meses.
- **Sin duplicados**: modelo `RecurringReminderLog` con `UniqueConstraint(recurring, due_date)`. El cron puede ejecutarse más de una vez el mismo día (reintento manual o de GitHub Actions) sin reenviar. Se registra solo si el push llegó a al menos un dispositivo: si no llegó (credenciales ausentes, dispositivos inválidos), puede reintentarse en otra ejecución.
- **Payload** `{"type": "recurring_reminder"}` para que mobile sepa a qué pantalla navegar al tocar el aviso (C2).
- Comando `send_recurring_reminders [--date AAAA-MM-DD]`: `--date` permite simular otro "hoy" para probar sin esperar a un vencimiento real.
- 21 tests nuevos (`apps/notifications/tests/test_reminders.py`): selección (vence/no vence, inactivo, pagado, pago del mes anterior, inicio posterior, sin dispositivo), fechas (día 31 en mes de 30, días 29-31 en febrero, cambio de mes y de año), envío (agrupación con débito automático mezclado, aislamiento entre usuarios, doble ejecución, reintento si no se entregó, hora local por defecto) y el comando.

### Fase C2 — Resolución técnica (cómo se ve el aviso en mobile)
- **Ícono**: `res/drawable/ic_stat_notification.xml`, vector blanco sobre transparente (billetera de Material Icons) declarado como `default_notification_icon`, con `default_notification_color` en el azul de marca `#0d6efd`. Android pinta el ícono pequeño como silueta: el ícono de la app a color se veía como un círculo vacío.
- **Canal propio** `recurring_reminders` ("Recordatorios de gastos fijos"), creado en `MainActivity.onCreate` y declarado como `default_notification_channel_id`. El usuario puede silenciar solo los recordatorios desde los ajustes de Android. El id no debe cambiar nunca: Android guarda la configuración del usuario por id de canal.
- **App en primer plano**: Android no muestra la notificación del sistema; se muestra un `SnackBar` con botón "Ver" vía un `ScaffoldMessenger` global en `app.dart`. Se prefirió a `flutter_local_notifications` para no sumar una dependencia nativa por un caso que dura segundos.
- **Al tocar la notificación** (`onMessageOpenedApp` en segundo plano, `getInitialMessage` con la app cerrada): `routeForPushData` traduce el `type` del payload a una ruta (`recurring_reminder` → `/recurring`). Se espera a que resuelva la sesión antes de navegar; en arranque en frío se arma `/dashboard` debajo para que "atrás" vuelva al dashboard en vez de cerrar la app.
- **Verificado end-to-end en emulador** en los tres estados: app abierta (aviso con "Ver"), minimizada (ícono y canal correctos, abre Gastos fijos) y cerrada desde recientes (arranca y abre Gastos fijos con el dashboard detrás).
- Sin dependencias nuevas. 3 tests nuevos de `routeForPushData`; el resto (canal nativo, `SnackBar`, navegación) se cubrió con la verificación manual.

### Fase D — Resolución técnica (ejecución diaria en producción)
- **Endpoint protegido en vez de correr el comando desde GitHub Actions**: Render free no tiene cron jobs ni shell. Correr `send_recurring_reminders` desde un runner contra la DB de producción (como `backup.yml`) obligaba a copiar también la clave de Firebase a GitHub y a instalar todo el proyecto en cada ejecución. En cambio, `.github/workflows/reminders.yml` hace un `POST /api/v1/notifications/cron/recurring-reminders/` y el envío corre dentro de Render, que ya tiene la clave como Secret File.
- **Autenticación**: header `X-Cron-Secret` comparado con `CRON_SECRET` con `hmac.compare_digest`. Sin JWT ni sesión (`authentication_classes = []`): un usuario logueado no puede dispararlo. `CRON_SECRET` vacío = endpoint desactivado (403), igual que `FIREBASE_CREDENTIALS_PATH` vacío desactiva el envío. Excluido del schema de la API.
- **Horario**: 12:00 UTC (09:00 de Argentina), para que el aviso llegue de mañana. GitHub puede demorar los cron unos minutos; no importa porque el cálculo usa `timezone.localdate()`.
- **Render dormido**: el plan free apaga el servicio sin tráfico y el primer request puede tardar ~1 min. El `curl` usa `--max-time 120` y `--retry 3`; reintentar es seguro porque `RecurringReminderLog` evita duplicados.
- Requiere `CRON_SECRET` en Render (variable de entorno) y en GitHub (secret), con el mismo valor; `PRODUCTION_URL` ya existía para `smoke.yml`.
- 7 tests nuevos (`apps/api/tests/test_notifications.py`): secreto correcto, incorrecto, ausente, sin configurar, JWT de usuario no alcanza, GET no permitido e integración sin dispositivos.

### Fase C3a — Resolución técnica (historial y preferencia, backend)
- **Modelo `Notification` propio** en vez de reconstruir el historial desde `RecurringReminderLog`: el log es por gasto fijo (sirve para no duplicar) y el historial es por aviso enviado, con el texto exacto que recibió el usuario y su estado de lectura (`read_at`). Así el historial no depende de que el gasto fijo siga existiendo, y queda listo para otros tipos de aviso (`NotificationType`).
- **Se guarda solo si el push se entregó**, en el mismo punto que el log: si no llegó, se reintenta en otra ejecución y no queda una entrada duplicada.
- **Preferencia `User.recurring_reminders_enabled`** (activada por defecto, así nadie deja de recibir avisos con el deploy). Se edita con el `PUT /auth/me/` existente en vez de un endpoint nuevo. Con la preferencia apagada el usuario queda fuera de la selección: no recibe push ni entrada en el historial. Es independiente del canal de Android: el canal silencia el sonido en ese dispositivo; la preferencia deja de enviar en todos.
- **Endpoints**: `GET /notifications/` (historial paginado, más recientes primero), `GET /notifications/unread-count/` (liviano, para el punto de la campanita sin bajar el historial en cada carga del dashboard) y `POST /notifications/mark-read/` (marca todo como leído al abrir la pantalla; no pisa la fecha de los ya leídos). Leído por aviso individual no se implementó: con un aviso diario como máximo, "abrir la pantalla = leído" alcanza.
- 15 tests nuevos: 4 en `test_reminders.py` (preferencia apagada, historial guardado, no guardado sin entrega, sin duplicado) y 11 en `apps/api/tests/test_notifications.py` (autenticación, aislamiento entre usuarios, orden, queries, conteo, marcado y preferencia por `/auth/me/`).

### Fase C3b — Resolución técnica (campanita en mobile)
- **Campanita entre el ojo y el engranaje** del dashboard, con un `Badge` de punto (sin número) si hay avisos sin leer. El contador (`unreadNotificationsProvider`) depende del id del usuario logueado, así que se recalcula solo al cambiar de cuenta y nunca muestra el punto de la sesión anterior. También se recalcula al recibir un push (en primer plano o al tocarlo) y en el pull-to-refresh del dashboard.
- **Pantalla `/notifications`**: arriba el interruptor "Recordatorios de gastos fijos" (guarda con el `updateProfile` existente; si falla, avisa y el interruptor vuelve a su estado), abajo el historial. Se agrupó por fecha en cada fila ("Hoy 09:00", "Ayer", "07/11/2026") en vez de con encabezados por día: llega como máximo un aviso por día, así que los encabezados repetirían la fecha de cada fila.
- **Leído al abrir**: el historial se trae primero y recién después se marca todo como leído, para que en esa visita los nuevos sigan en negrita y con punto. El provider es `autoDispose`, así cada visita trae el historial actualizado. Si el marcado falla, el historial se muestra igual.
- **Tocar un aviso** reutiliza `routeForPushData`, así el historial navega igual que la notificación del sistema.
- 14 tests nuevos: `test/unit/notifications_provider_test.dart` (contador con y sin sesión, marcado al abrir, recálculo del punto, sin marcado si ya estaban leídos, falla de red, formato de fecha) y `test/widget/notifications_screen_test.dart` (vacío, historial, interruptor reflejando y guardando la preferencia, error al guardar).
- Verificado en emulador: punto en la campanita, aviso nuevo resaltado, punto que desaparece al volver, interruptor persistido en el backend y navegación a Gastos fijos.


### Lanzamiento de la Mobile 1.26.0+34 (hecho, 2026-11-09)
Se siguió este orden; queda como referencia para futuras versiones que dependan de endpoints nuevos.
1. Merge de `develop` a `main`: despliega las migraciones (`notifications` 0002-0003, `users` 0005), los endpoints nuevos y el workflow `reminders.yml`. `FIREBASE_CREDENTIALS_PATH` y `CRON_SECRET` ya están cargados en Render y en GitHub.
2. Disparar a mano el workflow "Recordatorios push" desde Actions y comprobar que responde `{"sent": N}`.
3. Recién después, compilar el AAB 1.26.0+34 y subirlo a Play Console. Si se publica antes del deploy, la app pide endpoints que todavía no existen en producción.

### Fase E — Próximas notificaciones (E1 a E5 completas)
Relevadas al cerrar la Mobile 1.26.0, ordenadas por valor y costo. Cada tipo nuevo necesita su propio interruptor en la pantalla Notificaciones (un `BooleanField` por tipo en `User`, como `recurring_reminders_enabled`), su propio `NotificationType`, su ruta en `routeForPushData` y, si conviene silenciarlo por separado, su canal de Android. Por eso se agrupan en un mismo build mobile.

| Id | Aviso | Disparador | Por defecto | Estado |
|---|---|---|---|---|
| E1 | **Gasto fijo vencido sin pagar**: al día siguiente del vencimiento, si no se registró el pago | Cron diario existente (`reminders.py`, mismo log por vencimiento con otro tipo) | Activado (mismo interruptor que los recordatorios) | ✅ Mobile 1.27.0+35 |
| E2 | **Umbral de gastos superado**, dos variantes (decisión del usuario: ambas): gastos del período que cruzan `alert_threshold` (80% por defecto) de los ingresos, y una subcategoría que supera su `monthly_alert_threshold` en pesos. Cada aviso una sola vez por período | Al crear o editar un gasto (evento, no cron) | Activado (interruptor propio "Alertas de gastos") | ✅ Mobile 1.27.0+35 |
| E3 | **Recordatorio de carga** a las 22:00, solo si no se cargó ningún gasto ese día | Cron diario nuevo (01:00 UTC) | **Desactivado** (opt-in): es el que más rápido cansa | ✅ Web 1.40.0 / Mobile 1.36.0+47 |
| E4 | **Inicio del mes financiero**: el día `financial_month_start_day`, con el sobrante del mes anterior y la sugerencia de usarlo | Cron diario existente | Activado (interruptor del resumen semanal, ahora "Resúmenes") | ✅ Mobile 1.31.0+42 |
| E5 | **Ingreso recurrente esperado**: "¿ya cobraste? registralo" | Cron diario existente | Activado (interruptor de recordatorios, ahora "Gastos e ingresos fijos") | ✅ Mobile 1.31.0+42 |

Descartado: avisos de gastos compartidos. Los miembros del hogar no tienen cuenta (D-018), así que no hay a quién enviarles el push.

**Orden de despliegue de la Fase E**: el backend de E1/E2 no se pasa a `main` hasta tener lista la Mobile 1.27.0. La 1.26.0 mostraría estos avisos, pero tocarlos no navegaría a ningún lado (`routeForPushData` no conoce los tipos nuevos).

### Fase E1 — Resolución técnica (gasto fijo vencido sin pagar)
- **Mismo cron y mismo interruptor**: `send_recurring_reminders` envía en una sola ejecución los "por vencer" (vencen en 3 días) y los "vencidos" (vencieron ayer sin pago). Para el usuario los dos son recordatorios de gastos fijos, así que `recurring_reminders_enabled` controla ambos en vez de sumar otro interruptor.
- **Débitos automáticos excluidos**: igual que `RecurringExpense.status_for`, un débito automático nunca queda "vencido" porque se paga solo.
- **Avisos separados**: si el mismo día hay gastos por vencer y vencidos, llegan dos pushes (tipos `recurring_reminder` y `recurring_overdue`), porque el tono y la urgencia son distintos.
- **Log por tipo**: `RecurringReminderLog` suma el campo `kind` (`due_soon`/`overdue`) y la unicidad pasa a ser (gasto fijo, vencimiento, tipo). Sin esto, el aviso de "vence en 3 días" bloqueaba el de "venció ayer" del mismo vencimiento. Los registros existentes quedan como `due_soon`.
- **Exclusión con subconsulta**: `exclude(reminder_logs__due_date=..., reminder_logs__kind=...)` sobre una relación de muchos no exige que ambas condiciones se cumplan en el mismo registro, y excluía gastos por logs de otra fecha y otro tipo. Se reemplazó por `exclude(pk__in=<logs de esa fecha y ese tipo>)`.
- 10 tests nuevos en `test_reminders.py`: aviso, pagado, débito automático, preferencia apagada, doble ejecución, independencia entre tipos, logs cruzados, avisos separados, cambio de mes y mensaje en plural.

### Fase E2 — Resolución técnica (alertas de gastos)
- **Dos alertas, cada una con el período que el usuario ya ve** (decisiones del usuario: ambas variantes, canal propio, sin montos):
  - **Global** (`spending_threshold`): gastos del **período financiero** que cruzan `User.alert_threshold` % de los ingresos, igual que la advertencia del dashboard web. El período es el que contiene hoy (`current_financial_period`): si todavía no llegó el `financial_month_start_day`, es el que empezó el mes anterior. Sin ingresos en el período no se avisa (no hay porcentaje).
  - **Subcategoría** (`category_threshold`): el gasto del **mes calendario** supera `Category.monthly_alert_threshold`, igual que la etiqueta roja de Categorías (`is_over_alert_threshold`).
- **Disparador**: señal `post_save` de `Expense` (`apps/notifications/signals.py`), en vez de llamar desde cada vista: cubre la web, la API mobile y "marcar pagado" de gastos fijos. Corre en `transaction.on_commit` y dentro de un `try`: el gasto ya quedó guardado, y un error de Firebase no puede convertir esa carga en un error 500. Solo evalúa gastos cuya fecha cae en el período actual: cargar un gasto viejo no avisa. La importación masiva usa `bulk_create`, que no dispara señales: importar historial no genera alertas, a propósito.
- **Costo**: sin dispositivo activo o con la preferencia apagada no hace consultas de montos. En el caso normal son 2-3 consultas por gasto guardado; Firebase solo se llama al cruzar el umbral.
- **Una vez por período**: `SpendingAlertLog` (usuario, tipo, subcategoría, inicio del período) con dos restricciones únicas condicionales, una por tipo: en una sola restricción con `category` nula, la alerta global podría registrarse dos veces porque NULL no se considera repetido. Igual que los recordatorios, se registra solo si el push se entregó; si no, se reintenta con el próximo gasto.
- **Textos sin montos**: la notificación se ve en la pantalla bloqueada y la app permite ocultar montos, así que el texto dice el porcentaje configurado o el nombre de la subcategoría, nunca cifras.
- **Canal propio** `spending_alerts`: `send_push_to_user` acepta `channel_id` y lo manda en `AndroidConfig`. Sin canal, se usa el del manifest (recordatorios). La Mobile 1.27.0 crea el canal "Alertas de gastos"; si un push llega con un canal que la app todavía no creó, Android usa el canal por defecto.
- **Preferencia propia** `User.spending_alerts_enabled` (activada por defecto), editable por `PUT /auth/me/`.
### Fase E — Resolución técnica en mobile (1.27.0+35)
- **Canal "Alertas de gastos"** (`spending_alerts`) creado en `MainActivity` junto al de recordatorios, con un helper común. La descripción del canal de recordatorios se actualizó para incluir los vencidos: Android actualiza nombre y descripción de un canal existente, pero nunca la configuración que eligió el usuario.
- **Rutas por tipo** en `routeForPushData`: `recurring_overdue` → `/recurring`, `spending_threshold` → `/expenses`, `category_threshold` → `/categories`. Las usan tanto el toque en la notificación del sistema como el historial.
- **Pantalla Notificaciones**: el interruptor se generalizó (`_PreferenceToggle`, un campo booleano del perfil) para sumar "Alertas de gastos" sin duplicar código. Ícono y color por tipo en el historial (`iconForNotificationType`).
- 7 tests nuevos: 3 de rutas, 2 de íconos y 2 del interruptor de alertas (refleja y guarda solo su propia preferencia).
- Verificado en emulador con el backend local: los dos canales creados; vencido por `recurring_reminders` y las dos alertas por `spending_alerts` (disparadas por la señal real al guardar un gasto); tocar cada aviso abre su pantalla; el interruptor de alertas persiste en el backend sin tocar el de recordatorios.

- 25 tests nuevos: 23 en `test_spending_alerts.py` (umbral global y por subcategoría, límites exactos, umbral del usuario, sin ingresos, una vez por período, reintento sin entrega, gastos de otro período, aislamiento entre usuarios, ambas alertas en un gasto, preferencia, sin dispositivo, señal al crear y al editar, error que no rompe el guardado, cálculo del período financiero), 1 del canal en `test_services.py` y 1 de la preferencia en la API.

### Fase E4/E5 — Resolución técnica (inicio del período e ingreso fijo sin registrar)
- **Sin interruptores nuevos** (decisión del usuario): E5 va con `recurring_reminders_enabled` y E4 con `summaries_enabled`. Un interruptor por aviso dejaba cinco en la pantalla; agrupados por parecido ("Gastos e ingresos fijos", "Resúmenes") alcanza. Esto se aparta de la regla de la Fase E ("cada tipo nuevo necesita su propio interruptor"), igual que E1. Consecuencia: la baja desde el link del email del resumen semanal también apaga E4; la página de baja lo dice.
- **E5 al día siguiente** (decisión del usuario), como E1: da tiempo a registrar el cobro el mismo día. Se compara contra `RecurringIncome.is_collected_in` (algún ingreso vinculado ese mes, aunque sea antes del día esperado). Un ingreso fijo creado después de la fecha esperada no avisa ese mes (`created_at__date`, en la zona horaria local). `IncomeReminderLog` (ingreso fijo, fecha esperada) en vez de sumar un tipo a `RecurringReminderLog`, que apunta a `RecurringExpense`.
- **E4 sin monto** (decisión del usuario), como las alertas de gastos: el aviso se ve en la pantalla bloqueada y la app permite ocultar montos. Solo avisa si hay sobrante y la sugerencia sigue pendiente: si el período cerró en cero o en negativo, o el usuario ya la descartó o depositó, no hay nada que decir. Reutiliza `get_or_create_rollover_suggestion`, así el banner del dashboard ya está listo cuando el usuario toca el aviso. Se registra en `SummaryLog` (tipo `period_start`, `emailed=False`, así no cuenta contra el tope diario de emails) en vez de una tabla nueva.
- **Mismo endpoint de cron**: `cron/recurring-reminders/` corre los tres envíos y devuelve `income_sent` y `period_start_sent` junto a `sent`. Sin cambios en `reminders.yml`.
- **Mobile**: `period_start` abre `/dashboard` con `go` en vez de `push`, porque el dashboard es la raíz y `push` apilaba uno sobre otro (al tocar el push, el "Ver" del aviso en primer plano y el historial).
- 26 tests nuevos: `test_income_reminders.py` (15: selección, cobro en el mes y en otro mes, día 31, inactivo, creado después, zona horaria, preferencia, sin dispositivo, agrupado, aislamiento, doble ejecución, reintento, mes siguiente) y `test_period_start.py` (11: día de inicio 1 y 10, otro día, sin sobrante, sugerencia decidida, preferencia, sin dispositivo, aislamiento, doble ejecución, reintento, cambio de año). En mobile, rutas e íconos de los dos tipos.

### Fase E3 — Resolución técnica (recordatorio diario de carga)
- **Solo el día actual** (decisión del usuario): se descartó esperar 2 días sin carga. Al ser opcional, quien lo activa lo quiere diario y el comportamiento es predecible.
- **"Cargó" se mide por `created_at`** en hora local (`created_at__date`, que Django convierte a `TIME_ZONE` en SQLite y PostgreSQL), no por la fecha del gasto: cargar hoy un gasto de la semana pasada cuenta como haber cargado; un gasto con fecha de hoy cargado ayer no.
- **Preferencia propia** `User.daily_reminder_enabled`, desactivada por defecto. Es el único aviso opt-in, por eso no se agrupó con otro interruptor como E1 y E5. El `_PreferenceToggle` de mobile gana `defaultValue` porque asumía `true` si el perfil no traía el campo. No se agregó al perfil web: como las otras preferencias que son solo push, se maneja desde la app.
- **Workflow propio** `daily-reminder.yml` a las 01:00 UTC (22:00 AR) contra `cron/daily-reminder/`, con el mismo esquema de `X-Cron-Secret` y reintentos. Separado de `reminders.yml` porque corre a otra hora.
- **Cron demorado**: GitHub puede demorar las ejecuciones programadas. `send_daily_reminders` solo envía si en Argentina son las 20:00 o más; pasada la medianoche no manda un "no cargaste nada hoy" referido al día equivocado.
- **Sin tabla nueva**: reutiliza `SummaryLog` con `SummaryKind.DAILY_REMINDER` y `period_start` = el día, cuya unicidad (usuario, tipo, fecha) evita duplicados. Se registra solo si el push se entregó.
- **Mobile**: canal "Recordatorio diario" (`daily_reminder`), ruta a `/expenses` e ícono `edit_note` en el historial.
- 22 tests backend (16 en `test_daily_reminder.py`: selección, fecha de carga contra fecha del gasto, zona horaria, preferencia, dispositivo, aislamiento, doble ejecución, reintento, ventana horaria; 5 del endpoint; 1 de la preferencia por `/auth/me/`) y 3 en mobile (ruta, interruptor apagado por defecto y guardado), más el ícono en el test existente de íconos.

---

## D-020 — Dominio propio (controldegastos.ar) y cuentas de terceros del proyecto

**Fecha:** 2026-11-01 / Actualizado 2026-11-10
**Estado:** ✅ Conectado (v1.29.5): web en `https://controldegastos.ar`, mails desde `noreply@controldegastos.ar` y `contacto@controldegastos.ar` activo

### Contexto
El proyecto hoy se sirve desde la URL por defecto de Render (`control-gastos-fr8z.onrender.com`). Se registró un dominio propio, `controldegastos.ar`, vía Trámites a Distancia (ARCA) / NIC Argentina. Vencimiento: 29/9/2027. La delegación de DNS todavía no se configuró — el dominio no está conectado a ningún servicio.

### Cuentas usadas en el proyecto
- **`kachuknm@gmail.com`** (personal): email de recuperación/admin. `FEEDBACK_EMAIL` y `SERVER_EMAIL` en Django.
- **`controldegastos.dev@gmail.com`**: cuenta de Google dedicada a servicios de terceros del proyecto (TestersCommunity, TestFi), para no vincular la cuenta personal — ver sección "Cuenta de Google separada para servicios de terceros" en `docs/GOOGLE_PLAY_CONSOLE.md`.
- **Gestión del dominio en NIC Argentina/ARCA**: cuenta no documentada aún.
- **Cloudflare (DNS + R2)**: cuenta asociada a `kachuknm@gmail.com`, no a `controldegastos.dev@gmail.com`. La cuenta de Cloudflare para R2 ya existía desde antes de crear la cuenta separada de servicios de terceros — se decidió no migrarla para evitar tocar infraestructura de backups ya funcionando sin necesidad real.

### Para qué sirve el dominio
- **URL propia de la app web**: reemplazar la URL de Render por `controldegastos.ar` (o un subdominio como `app.controldegastos.ar`).
- **Verificación de dominio para Brevo**: email transaccional con remitente propio (`noreply@controldegastos.ar`) y registros SPF/DKIM, en vez de depender del dominio por defecto del proveedor — mejora entregabilidad.
- **Ficha de Google Play Console**: sitio web de contacto/soporte.
- No es necesario para Firebase Cloud Messaging (FCM no depende del dominio). Solo sería relevante si en el futuro se implementan Android App Links / deep links reales desde email (descartado por complejidad, ver nota sobre verificación de dominio en la entrada de recuperación de contraseña).

### Decisiones tomadas para la conexión (2026-11-01)
- **Forma del dominio**: `controldegastos.ar` directo (sin `www`, sin subdominio) como URL principal.
- **URL de Render**: se mantiene activa en paralelo (`control-gastos-fr8z.onrender.com` sigue funcionando como fallback). Ambos hosts quedan en `ALLOWED_HOSTS`/`CSRF_TRUSTED_ORIGINS`.
- **Proveedor DNS intermedio**: Cloudflare, reusando la cuenta ya existente del proyecto (la misma usada para Cloudflare R2 — ver DT-abajo). NIC Argentina no permite crear registros A/CNAME propios, solo delega a nameservers externos; Render tampoco ofrece nameservers propios — por eso hace falta un DNS intermedio. Cloudflare resuelve además el problema de apex domain (dominio raíz) sin depender de que NIC Argentina soporte ALIAS/ANAME.

### Plan de conexión (ejecutado el 2026-11-10)
1. Cloudflare: agregar `controldegastos.ar` a la cuenta existente (plan Free), obtener los 2 nameservers asignados.
2. NIC Argentina: delegar el dominio a esos nameservers de Cloudflare (vía Trámites a Distancia/ARCA).
3. Render: Web Service → Settings → Custom Domains → agregar `controldegastos.ar`. Render indica el registro DNS exacto a crear (normalmente `A` → `216.24.57.1` para dominio raíz).
4. Cloudflare: crear ese registro DNS con el proxy desactivado ("DNS only"), para que el certificado SSL lo emita Render sin conflicto.
5. Una vez verificado en Render: agregar `controldegastos.ar` a la variable de entorno `ALLOWED_HOSTS` en Render (sin quitar el host de Render existente). No requiere cambios de código — `config/settings/prod.py:62-75` ya construye `ALLOWED_HOSTS` y `CSRF_TRUSTED_ORIGINS` dinámicamente desde esa env var.
6. (Opcional, aparte) verificar el dominio en Brevo para remitente propio (`noreply@controldegastos.ar`).

### Resultado (2026-11-10)
- **DNS:** delegado en NIC Argentina a `amy.ns.cloudflare.com` y `brad.ns.cloudflare.com`. La raíz y `www` son CNAME a `control-gastos-fr8z.onrender.com` en **DNS only** (Cloudflare aplana el CNAME de la raíz, así no depende de la IP de Render). `www` redirige a la raíz desde Render. `ALLOWED_HOSTS` en Render suma `controldegastos.ar,www.controldegastos.ar`.
- **Email saliente:** dominio autenticado en Brevo (código de verificación, DKIM `brevo1`/`brevo2` y DMARC `p=none`). `send_brevo_email` envía desde `BREVO_SENDER_EMAIL` (`noreply@controldegastos.ar`) con Reply-To a `CONTACT_EMAIL`. Antes salía como `kachuknm@gmail.com`, que Brevo reescribía a `@brevosend.com` porque no puede autenticar un remitente de Gmail.
- **Email entrante:** Email Routing de Cloudflare reenvía `contacto@controldegastos.ar` a `controldegastos.dev@gmail.com`. No hay casilla propia ni hosting de mail. El catch-all está desactivado.
- **Código:** settings `SITE_URL`, `BREVO_SENDER_EMAIL` y `CONTACT_EMAIL` (con defaults del dominio, configurables por variable de entorno). El link del reset desde mobile, robots.txt, el sitemap, la URL canónica y Open Graph de la landing, y el sitio y contacto del perfil pasan al dominio propio. El reset de la web ya usaba el host del pedido.
- **Mobile:** los links al sitio, términos, privacidad y el email de contacto pasan al dominio propio (salen en la próxima versión). **La API sigue en `control-gastos-fr8z.onrender.com`**, a propósito: la app no depende del DNS ni de la renovación del dominio para funcionar.
- El detalle operativo (paneles, opciones elegidas, vencimientos) está en `docs/INFRAESTRUCTURA_DOMINIO_EMAIL.md`, local y fuera del repo.

### Riesgo aceptado
Si el dominio no se renueva antes del vencimiento (29/9/2027), deja de funcionar la web en el dominio propio y los mails pierden su remitente autenticado. La app mobile no se cae porque su API sigue en la URL de Render, que también sigue sirviendo la web como respaldo.

---

## D-021 — Feedback de testers de la prueba cerrada de Google Play (14 días, 14 reportes)

**Fecha:** 2026-11-03
**Estado:** 🚧 DT-096 a DT-103 y DT-107 resueltos; DT-104 descartado (DTD-004); DT-105 y DT-106 pendientes o por confirmar

### Contexto
Se recibieron 8 reportes de los testers de la prueba cerrada (TestFi, 16 testers, 14 días). Se revisó el código actual para confirmar cuáles de los bugs reportados siguen vigentes antes de registrarlos como deuda técnica.

### DT-096 — Categorías: ícono de ojo y botón "+" se superponen con el nombre

**Estado:** ✅ Resuelto (2026-11-03)

Reportado por 2 testers independientes (#1 y #7: "eye icon, + icon is overlapping text" / "categories - eye icon, + icon overlapping text"). Confirmado en código: en `mobile/lib/features/categories/screens/categories_screen.dart`, el `title` del `ExpansionTile` era un `Row` con el `Text` del nombre sin `Expanded`, mientras que el `trailing` tiene hasta 3 elementos de ancho fijo (ícono de ojo, botón `+`, flecha de expandir). Con nombres largos o pantallas angostas, el texto no se truncaba y empujaba contra el `trailing`, causando superposición. Mismo patrón en `_SubcatTile`. Fix: `Text` del nombre del grupo envuelto en `Expanded` + `overflow: TextOverflow.ellipsis`; `Text` del nombre de la subcategoría con `overflow: TextOverflow.ellipsis` (el `ListTile` ya maneja el espacio con `trailing` por sí mismo, solo faltaba el truncado).

### DT-097 — Configuración: campos de "Preferencias" poco legibles en modo claro

**Estado:** ✅ Resuelto (2026-11-03)

Reportado por tester #7 ("settings - preferences fields are text not visible in light mode"). Confirmado en código: en `mobile/lib/features/settings/screens/settings_screen.dart`, los `DropdownMenuItem` de "Moneda por defecto" y "Inicio del mes financiero" usaban `Text(...)` sin `style` propio, y el `style` del `DropdownButtonFormField` tampoco definía `color` — solo `fontSize`. El popup del dropdown no tenía garantizado el contraste contra su fondo en modo claro al no haber un `DropdownMenuTheme` definido en el tema de la app. Fix: agregar `color: Theme.of(context).colorScheme.onSurface` tanto al `style` del `DropdownButtonFormField` (texto del campo cerrado) como al `style` de cada `Text` dentro de los `DropdownMenuItem` (texto del popup abierto).

### DT-098 — Crash general al crear/editar: `'_dependents.isEmpty': is not true`

**Estado:** ✅ Resuelto (2026-11-03)

Encontrado durante la verificación manual de DT-096/097 con el usuario de prueba QA (`qatest2026b`). Al crear una subcategoría nueva desde el bottom sheet de Categorías, la app crasheaba con `'package:flutter/src/widgets/framework.dart': Failed assertion: line 6268 pos 12: '_dependents.isEmpty': is not true`. Al repetir la prueba en el flujo de **gastos compartidos**, el mismo crash apareció ahí también — lo que reclasifica el reporte original del tester #1 ("categoría en blanco al crear gasto compartido", ver más abajo): no era un problema transitorio de backend, era este bug.

**Causa:** patrón repetido en los providers de listas (`*_provider.dart` de categories, expenses, income, savings, recurring, shared_expenses): los métodos `create`/`edit*` invalidaban providers y hacían `await reload()` **antes** de que la pantalla llamante hiciera `Navigator.pop()`/`context.pop()`. Esto reconstruía el árbol de la pantalla padre mientras el formulario/bottom sheet todavía estaba montado encima (agravado si el teclado estaba abierto, como se ve en la captura del bug original), dejando un `Element` en estado inconsistente.

**Fix aplicado en todos los módulos con el mismo patrón:**
- `categories_screen.dart` (`_CreateCategorySheetState._submit`): invertido el orden — primero `Navigator.pop(context)`, recién después `widget.onCreated()`.
- `expense_provider.dart`, `income_provider.dart`, `recurring_provider.dart`, `shared_expense_provider.dart`: `create`/`edit*` ahora llaman a un `reload()`+`invalidate()` diferido un microtask (`Future<void>.delayed(Duration.zero)`) en vez de esperarlo antes de retornar — así la pantalla llamante ya alcanzó a hacer su `context.pop()` cuando el provider dispara el rebuild.
- `savings_provider.dart`: mismo fix en `create`, `editSaving` y `depositRollover` (los únicos que navegan/popean después del await; `deposit`, `withdraw`, `dismissRollover` ya cerraban su diálogo antes de llamar al notifier, no se tocaron).
- No se tocaron los métodos que solo muestran un `SnackBar` sin navegar (`markPaid`, `unmarkPaid`, `delete` en todos los módulos) — esos ya cerraban su diálogo de confirmación antes de llamar al notifier, o no navegan a otra pantalla, así que no tenían el mismo riesgo.
- Test ajustado: `expense_provider_test.dart` — el test de `create` esperaba el `reload()` de forma síncrona; se agregó `await Future<void>.delayed(Duration.zero)` antes del `verify()` para reflejar el nuevo timing diferido.

**Riesgo residual:** este patrón pudo existir en otros lugares no cubiertos por la revisión manual (p. ej. flujos sin confirmar por el usuario). Si reaparece un crash similar, buscar primero un `reload()`/`invalidate()` await-eado antes de un `pop()`/`context.pop()` en el mismo flujo.

### Bug reclasificado: categorías en blanco al crear gasto compartido → era DT-098

Reportado por tester #1 (TestFi): durante los días 1–13, al crear un gasto en la sección "Compartidos", el selector de categoría mostraba una página en blanco y no dejaba crear el gasto; para el día 14, sin cambios de la app, ya funcionaba. En la primera investigación (antes de reproducir DT-098) no se encontró causa en el código y se atribuyó a un problema transitorio de backend. Al reproducir manualmente el crash de DT-098 en el mismo flujo de "Compartidos", se confirma que es la causa real: el crash probablemente dejaba la UI en un estado roto que el tester percibió como "página en blanco", no un fallo del endpoint de categorías. Resuelto junto con DT-098.

### DT-099 — Crear categoría/subcategoría sin nombre falla en silencio

**Estado:** ✅ Resuelto (2026-11-03)

Encontrado durante la verificación manual (coincide en espíritu con "dificultad para crear categorías" del tester #8, día 7). En el bottom sheet de "Nueva categoría"/"Nueva subcategoría", si se toca "Crear" sin completar el campo Nombre, no pasaba nada — ni mensaje de error, ni indicación visual, el botón simplemente no hacía nada.

**Causa:** `_CreateCategorySheetState._submit()` (`categories_screen.dart`) hacía `if (_nameCtrl.text.trim().isEmpty) return;` sin ningún feedback al usuario.

**Fix:** agregado estado `_nameError` que se setea al intentar enviar vacío y se muestra como `errorText` del `TextField` del nombre (se limpia al tipear). Patrón acotado a este campo — no se convirtió la sheet completa a `Form`/`TextFormField` porque es el único campo obligatorio del formulario.

### DT-100 — Gastos compartidos: overflow de 44px en nombre de categoría largo

**Estado:** ✅ Resuelto (2026-11-03)

Encontrado durante la verificación manual de DT-098, al crear un gasto compartido con una categoría de nombre largo ("Soyunacategoriadeprueba"): la fila mostraba la etiqueta de overflow de Flutter (`RIGHT OVERFLOWED BY 44 PIXELS`).

**Causa:** mismo patrón estructural que DT-096 pero en otro archivo. En `SharedExpenseTile` (`mobile/lib/features/shared_expenses/widgets/shared_expense_tile.dart`), el `subtitle` es un `Row` con `Text('$categoryName · $date', ...)` sin `Expanded`, seguido de un `Container` de ancho fijo (badge de quién pagó) — con nombre de categoría largo, el texto no cede espacio y desborda.

**Fix:** `Text` de categoría/fecha envuelto en `Expanded` + `overflow: TextOverflow.ellipsis`. De paso, se revisaron `ExpenseTile` e `IncomeTile` (mismo patrón de tile): usan `subtitle: Text(...)` directo sin `Row` manual, así que `ListTile` ya gestiona el espacio con `trailing` — no tenían el mismo riesgo de overflow duro, pero se les agregó `overflow: TextOverflow.ellipsis` por consistencia preventiva (evita wrap a 2 líneas con nombres largos).

### DT-101 — Gastos compartidos: formulario bloqueado al elegir un grupo sin subcategorías

**Estado:** ✅ Resuelto (2026-11-03)

Reportado por el usuario, recordando el mismo bug ya resuelto para Gastos e Ingresos (DT-080, DT-085): si el grupo de categoría elegido no tiene subcategorías, el formulario queda bloqueado porque exige elegir una subcategoría que no existe.

**Investigación:** el backend está bien — `SharedExpenseSerializer.validate_category` (`apps/api/v1/serializers/shared_expenses.py`) usa `Category.get_user_categories(user)`, el mismo método que `ExpenseSerializer` y que ya excluye grupos (`parent__isnull=False`) devolviendo solo subcategorías. No hay bug de backend ni inconsistencia con el resto de la app ahí. El bug estaba en el frontend: `shared_expense_form_screen.dart` mostraba el selector de "Categoría" obligatorio (`FormField` con `validator: _categoryId == null`) con la condición `if (_groupId != null)`, sin considerar si ese grupo tenía subcategorías. A diferencia de `expense_form_screen.dart`, que desde DT-080/DT-085 ya distingue `subcats.isEmpty` (muestra un aviso en vez del selector bloqueado) de `subcats.isNotEmpty` (muestra el selector normal) — ese fix nunca se replicó en el formulario de gastos compartidos cuando se creó esa pantalla después.

**Fix:** mismo patrón que `expense_form_screen.dart` — `if (_groupId != null && subcats.isEmpty)` muestra el texto "Este grupo todavía no tiene subcategorías. Creá una desde Categorías para poder usarla acá."; `if (_groupId != null && subcats.isNotEmpty)` muestra el selector de categoría.

**Nota sobre el comportamiento resultante (comportamiento esperado, no bug):** con el grupo sin subcategorías, el formulario sigue sin dejar guardar — el aviso informa, no desbloquea. Esto es intencional y consistente con `expense_form_screen.dart`: `_submit()` tiene `if (_categoryId == null) return;` en ambos formularios, y el backend (`SharedExpenseSerializer`/`ExpenseSerializer`) solo acepta subcategorías reales para tipo EXPENSE — nunca el grupo. Confirmado con el usuario (2026-11-03): se mantiene este criterio en vez de replicar el comportamiento de Ingresos (que sí permite guardar contra el grupo cuando no tiene subcategorías). La solución real para destrabar la carga es crear subcategorías reales en el grupo desde Categorías, tal como indica el aviso.

**Labels "Grupo de categoría" / "Categoría" (consultado, sin cambios):** el usuario notó que los dos selectores usan nombres distintos y preguntó si era inconsistente con el resto de la app. Se confirmó que es el mismo label exacto en los 4 formularios que usan esta jerarquía (Gastos, Ingresos, Recurrentes, Compartidos) — no era una inconsistencia de este formulario. Se decidió no renombrar por ahora (quedaría como mejora de UX aparte, fuera del alcance de esta tanda de bugs).

### DT-102 — Dashboard: transacciones de "Últimos movimientos" no navegables

**Estado:** ✅ Resuelto (2026-11-03)

Reportado por Geri Rampersad (tester TestFi): las transacciones en "Últimos movimientos" del dashboard estaban "completamente congeladas" — tocar o hacer swipe no hacía nada, sin forma de editar o eliminar desde ahí.

**Investigación:** no era una regresión — `RecentTransactionsList`/`_TransactionTile` (`mobile/lib/features/dashboard/widgets/recent_transactions_list.dart`) nunca tuvo `onTap` ni ningún gesture handler, a diferencia de `ExpenseTile`/`IncomeTile` (listas completas en Gastos/Ingresos), que sí navegan a editar. El endpoint de dashboard (`apps/api/v1/views/dashboard.py`, `recent_expenses`/`recent_income`) ya incluía `id` en los datos devueltos, así que la info necesaria para navegar siempre estuvo disponible — solo faltaba conectarla.

**Fix:** agregados `onTapExpense`/`onTapIncome` (`ValueChanged<int>?`) a `RecentTransactionsList`, conectados en `dashboard_screen.dart` para navegar a `/expenses/edit/:id` o `/income/edit/:id` (mismo patrón que las listas completas), buscando el mapa completo de la transacción por `id` en `recentExpenses`/`recentIncome` para pasarlo como `extra`. `_TransactionTile` envuelto en `InkWell`. No se agregó swipe-to-delete — es una vista resumen, no la lista completa; eliminar sigue siendo una acción de la lista completa de Gastos/Ingresos.

### Revisión final de los 14 reportes (2026-11-09)

Al aprobar los pagos en TestFi se volvieron a cruzar los 14 reportes con lo relevado. Todo lo anterior seguía cubierto, salvo un reporte que se había pasado por alto (DT-103) y otro que no estaba registrado (DT-104). Los pedidos de producto que se repiten y los reportes dudosos se registran también como deuda (DT-105, DT-106) para que no queden solo como lista de sugerencias.

### DT-103 — Dashboard: el texto "Compartidos" no entra en su botón en pantallas angostas

**Estado:** ✅ Resuelto (Mobile 1.27.1+36)

Reportado por Achbavlo ("homepage - compartidos text does not fit"), junto con DT-096 y DT-097; se pasó por alto en la primera revisión. Confirmado en código: en `dashboard_screen.dart` los tres accesos directos (Compartidos, Ahorros, Categorías) son `OutlinedButton.icon` dentro de `Expanded` con `padding` solo vertical. En un Pixel 8 (411 dp) el texto entra justo; en un ancho de 360 dp (gama baja, el más común) cada botón tiene ~104 dp y "Compartidos" con su ícono necesita ~110 dp, así que el texto se corta o pasa a dos líneas. Con tamaño de fuente del sistema agrandado empeora.

**Why:** es la primera pantalla de la app y el problema se ve en los celulares más comunes del público objetivo, justo antes del lanzamiento oficial.

**Resolución:** reproducido en el emulador a 360 dp (720 px, densidad 320): "Compartidos" se partía en "Compartido / s" y su botón quedaba más alto que los otros. Se probaron las dos opciones:
- **`FittedBox` con el ícono al costado**: evitaba el corte, pero con el ícono al lado quedaban ~64 dp para el texto y cada botón achicaba su texto por separado, así que los tres se veían de tamaños distintos. Descartado.
- **Ícono arriba y texto abajo** (elegida): el texto tiene casi todo el ancho del botón (~96 dp). A 360 dp con fuente normal los tres textos entran sin achicarse y se ven iguales. El `FittedBox(scaleDown)` queda solo como resguardo para casos extremos: con la fuente del sistema al 130% únicamente "Compartidos" se achica un poco.

Los tres botones pasaron a un widget común, `DashboardShortcutButton` (`dashboard/widgets/dashboard_shortcut_button.dart`), en vez de tres bloques de `OutlinedButton` copiados. La fila usa `IntrinsicHeight` + `CrossAxisAlignment.stretch` para que los tres tengan siempre la misma altura, aunque alguno achique su texto. Test nuevo, `dashboard_shortcut_button_test.dart`, a 360 dp (fuente normal y al 130%) y a 411 dp: ningún texto se corta (`didExceedMaxLines`) ni hay overflow. Se verificó que el test falla con el código anterior. Verificado en el emulador a 360 dp con fuente normal y al 130%.

---

### DT-104 — Gastos fijos: "el selector de fecha se traba" (por confirmar)

**Estado:** 🚫 Descartado: no se reproduce (ver DTD-004). Se mejoró igual el desplegable.

Reportado por Tukur Bukar: "when adding recurring expense, date picker sometimes freezes". El formulario de gastos fijos (`recurring_form_screen.dart`) no tiene selector de fecha: el día de vencimiento es un `DropdownButtonFormField` con 31 opciones. El reporte puede referirse a ese desplegable (una lista larga sin `menuMaxHeight` que ocupa toda la pantalla y puede parecer trabada) o ser poco preciso: el mismo texto dice "Works in Spanish, easy to understand", al revés de casi todos los demás testers.

**Why:** si se confirma, bloquea la carga de un gasto fijo, que es la base de los recordatorios push (D-019).

**Camino de resolución:** probarlo en el emulador abriendo y cerrando el desplegable varias veces, incluso con el teclado abierto en el campo de monto. Si no se reproduce, pasarlo a `DTD-XXX` (descartado). Si se reproduce, limitar la altura del menú (`menuMaxHeight`) o reemplazarlo por una grilla de días en un bottom sheet.

---

### DT-107 — Dashboard: el banner "Proyección al cierre" se desborda con la fuente agrandada

**Estado:** ✅ Resuelto (Mobile 1.27.1+36)

Encontrado al verificar DT-103 en el emulador: a 360 dp con la fuente del sistema al 130%, el banner del dashboard se desbordaba 17 px (franja amarilla y negra de overflow de Flutter) y el monto de gastos proyectados desaparecía ("Proyección al cierre: en gastos"). Con la fuente normal se veía bien. Ya pasaba antes de DT-103.

**Why:** usar la fuente agrandada es común en personas mayores o con baja visión, y el banner es una de las cifras clave del dashboard.

**Resolución:** el banner tenía tres textos en fila ("Proyección al cierre: ", el monto y " en gastos") y solo el monto podía achicarse; con la fuente agrandada los dos textos fijos ya no entraban, el monto quedaba en 0 px y aun así sobraban 17 px. Ahora es un solo `Text` dentro de un `Expanded`, que pasa a dos líneas cuando no entra; el saldo proyectado sigue a la derecha. El monto usa espacio no separable para que el corte no deje el "$" solo al final de la línea. Con los montos ocultos se muestra `••••••`, igual que antes. El banner salió de `dashboard_screen.dart` a `widgets/projection_banner.dart` (`ProjectionBanner`) para poder testearlo: `test/widget/projection_banner_test.dart` cubre 360 dp con fuente ×1.0 y ×1.3 (falla con el layout anterior) y los montos ocultos. Verificado en el emulador a 360 dp con fuente ×1.3 y ×1.0.

**Riesgo aceptado:** a 360 dp con la fuente normal el texto también ocupa dos líneas ("…en / gastos"); en pantallas más anchas entra en una. Se prefiere eso a achicar la letra.

---

### DT-105 — Internacionalización: interfaz en inglés

**Estado:** ⏳ Pendiente (decisión de producto)

Es el pedido más repetido de la prueba cerrada: 8 de 14 testers (Tijani, Rhoda, Oderhohwo, Eddie, Nicolas, Slimruth, Geri y Tukur) mencionan que la interfaz está solo en español. Hoy no hay i18n: todos los textos están escritos directamente en los widgets de Flutter y en los templates y mensajes de Django.

**Why:** los testers de TestFi no son el público objetivo (la app está pensada para Argentina: pesos, dólar, formato de montos local), así que el pedido pesa menos de lo que sugiere el número. Pero si se apunta a usuarios fuera de Argentina, es la barrera principal.

**Camino de resolución:** decidir primero si el público objetivo incluye usuarios de habla no hispana. Si sí: en mobile, `flutter_localizations` + `intl` con archivos ARB, extrayendo los textos por pantalla. En la web, `gettext` de Django. Lo mismo para los textos de los push (D-019), que se generan en el backend y necesitarían el idioma del usuario. Es un trabajo grande y transversal: conviene hacerlo por fases (mobile primero) y solo si se decide ampliar el público.

---

### DT-106 — Carga lenta de "reportes" o del gráfico (por confirmar)

**Estado:** ⏳ Pendiente (causa confirmada: arranque en frío de Render free; se deja así por ahora)

Mencionado por Shenouda ("monthly reports chart loaded a bit faster when switching between categories") y Oderhohwo ("occasional slow loading on reports"). La app mobile no tiene una pantalla de reportes: lo más parecido es el gráfico "Gastos por categoría" del dashboard. Su alternancia entre porcentaje y monto es estado local (`expense_chart_view_provider.dart`) y no vuelve a pedir datos, así que no puede ser lenta por red. Lo que sí pide datos es cambiar de mes en el dashboard.

**Why:** la causa más probable no está en la app sino en el hosting. El plan free de Render apaga el servicio sin tráfico y el primer pedido tarda ~1 minuto en despertarlo. Para un usuario real eso se ve como "la app tarda en cargar".

**Camino de resolución:** medir en producción el tiempo de `GET /dashboard/` en caliente y en frío. Si el problema es el arranque en frío, las opciones son pasar a un plan pago de Render o mantener el servicio despierto con un ping periódico (por ejemplo, el mismo patrón de GitHub Actions de `reminders.yml`), teniendo en cuenta las horas mensuales del plan free. Si en caliente también es lento, revisar las consultas de `DashboardView` con `django_assert_max_num_queries`.

**Análisis (2026-11-10):** el código no es la causa.

- **Producción en caliente:** `/healthz/`, la landing y `/api/v1/` responden en 0,23 a 0,52 s, casi todo latencia de red hasta Render.
- **API del dashboard mobile (local):** 15 consultas fijas y ~10 ms, igual con 5 que con 200 gastos.
- **Producción en frío:** no se pudo medir. El intento a los 21 minutos respondió en 0,31 s porque hubo tráfico en el medio y el servicio seguía despierto. Para medirlo, repetir después de una noche sin uso: `curl -s -o /dev/null -w "%{time_total}s\n" https://controldegastos.ar/healthz/`.
- **Planes en Render:** el servicio web está en **Free** (0,1 CPU, 512 MB), que se apaga tras 15 minutos sin tráfico. La base `control-gastos-db` está en **Basic** (US$ 6/mes, 0,1 CPU, 256 MB), que no se apaga ni vence. `render.yaml` decía `plan: free` para la base; se corrigió a `basic-256mb` para que coincida con el panel.

**Opciones evaluadas:**

| Opción | Costo | A favor | En contra |
|---|---|---|---|
| A. Monitor externo (UptimeRobot o similar) que visite `/healthz/` cada 5 minutos | $0, sin código | Mantiene el servicio despierto y avisa si la web se cae | Usa casi todas las horas gratis del mes (~744 de 750); no alcanza si se agrega otro servicio free |
| B. Cron de GitHub Actions cada 10 minutos | $0, un workflow | Queda versionado en el repo | GitHub atrasa o saltea los cron programados: quedarían huecos de más de 15 minutos |
| C. Render Starter para el servicio web | US$ 7/mes | Elimina el arranque en frío y suma recursos | Gasto fijo |

**Decisión:** por ahora se deja como está, con pocos usuarios y en prueba cerrada. La opción A es la primera a aplicar si la lentitud molesta; la C, cuando la app tenga usuarios reales en producción. La B se descarta por los huecos.

---

### DT-109 — Web: el selector de fecha muestra el formato en inglés (MM/DD/YYYY)

**Estado:** ✅ Resuelto (v1.29.6)

Al cargar un gasto desde la web, el campo Fecha se ve como `11/10/2026` (mes/día/año) y el calendario tiene los días en inglés (Su, Mo, Tu...) y los botones "Clear" y "Today". Los campos usan `<input type="date">` nativo (`forms.DateInput(attrs={"type": "date"})` en gastos, ingresos, gastos fijos, ahorro y gastos compartidos). El navegador dibuja ese control con el idioma de su propia configuración, no con el `lang="es"` de la página, así que con Chrome o Windows en inglés se ve en formato estadounidense. El valor que viaja al servidor siempre es `YYYY-MM-DD`, por lo que los datos guardados son correctos: es un problema de presentación.

**Why:** en Argentina `11/10/2026` se lee como 11 de octubre. Es fácil cargar un gasto en el mes equivocado sin darse cuenta, y afecta todos los reportes mensuales.

**Camino de resolución:** el formato del control nativo no se puede cambiar desde la página. Opciones: (a) un datepicker JS liviano con idioma español (por ejemplo flatpickr desde CDN con versión fija, mostrando `d/m/Y` y enviando `Y-m-d`), aplicado a todos los `type="date"` desde un único script en `base.html`; (b) un campo de texto con máscara `DD/MM/AAAA` y parseo en el form de Django. La (a) mantiene el calendario y no toca el backend. En mobile no aplica: la app usa el selector de Flutter en español.

**Resolución:** se eligió la (a). `templates/base.html` carga flatpickr 4.6.13 y su idioma español desde jsDelivr (versión fija y SRI; la CSP ya permitía ese CDN), y `static/js/date_picker.js` convierte todos los `input[type="date"]`: muestra `d/m/Y` en un campo visible y deja el original oculto con `Y-m-d`, que es lo que llega al servidor. Conserva las clases y el `required` del campo. Se usa el calendario de flatpickr también en celulares (`disableMobile`), para que el formato no dependa del idioma del teléfono; escribir la fecha a mano solo se habilita con mouse, para que en el celular no se abra el teclado. Al revisar los campos apareció otro problema: `start_date` de gastos fijos se renderizaba con el formato local (`01/04/2026`), que un campo de fecha no entiende, así que al editar un gasto en cuotas la fecha aparecía vacía y el form pedía cargarla de nuevo. Se le agregó `format="%Y-%m-%d"`, como ya tenía gastos compartidos. Tests en `apps/core/tests/test_date_picker.py`.

**Riesgo aceptado:** el calendario depende de jsDelivr, igual que Bootstrap. Si el CDN no carga, el script no hace nada y queda el campo nativo, que sigue funcionando con el formato del navegador.

---

### DT-110 — Web: handlers inline bloqueados por la CSP (selector de año y confirmación de borrado)

**Estado:** ✅ Resuelto (v1.29.7)

Encontrado al revisar los gráficos con Playwright en producción (2026-11-13). La consola muestra `Executing inline event handler violates the following Content Security Policy directive 'script-src ...'`. La CSP de producción no permite `unsafe-inline` en scripts (D-009), así que los atributos `on...=""` escritos en los templates no se ejecutan:

- `templates/reports/annual_report.html:16` — `onchange="this.form.submit()"` del selector de año: elegir otro año no hace nada.
- `templates/reports/dashboard.html:582` — mismo caso en el selector de año de "Evolución mensual".
- `templates/shared_expenses/members.html:28` — `onclick="return confirm('¿Eliminar a ...?')"`: el confirm no corre y el formulario se envía igual, así que el miembro se borra **sin pedir confirmación**.

**Why:** son fallas silenciosas: el navegador solo lo avisa en la consola y los tests de Django no ejecutan JS, así que pasaron desapercibidas (la CSP de desarrollo tampoco permite `unsafe-inline`, así que fallaban también en local). El borrado sin confirmación es el más delicado.

**Resolución:** los tres comportamientos pasan a `static/js/main.js`, sin agregar `unsafe-inline` ni `unsafe-hashes` a la CSP. `initAutoSubmit()` envía el formulario de cualquier `select[data-autosubmit]`, e `initConfirmForms()` pide `confirm()` en el `submit` de cualquier `form[data-confirm]`.

- Se engancha al `submit` del formulario y no al click del botón, para cubrir también el Enter.
- Se registra antes de `initLoadingButtons()`, que ya respeta `defaultPrevented`: al cancelar, el botón no queda en "Procesando...".
- El nombre del miembro va ahora en un atributo HTML escapado por Django, así que un nombre con apóstrofo ya no rompe el JS.
- `apps/core/tests/test_templates_csp.py` falla si un template de `templates/` o `apps/` vuelve a tener un atributo `on[a-z]+=`. También verifica que los tres templates rendericen los atributos `data-*`.

**Regla:** el comportamiento JS nuevo va en un archivo estático, con `data-*` y un listener, nunca en un atributo `on...=` del template.

---

### DT-111 — Dashboard: la proyección al cierre extrapola los gastos fijos

**Estado:** ✅ Resuelto (v1.30.0; la app mobile recibe el cálculo nuevo por la API sin actualizarse)

La proyección era una regla de tres sobre el total gastado: `gastado / día_del_período × días_del_período` (`apps/reports/views.py`, bloque "Proyección de cierre de mes", y lo mismo en `apps/api/v1/views/dashboard.py`). Los gastos fijos (alquiler, expensas, cuotas) se pagan en los primeros días, así que el cálculo los multiplica como si se repitieran todo el mes. Caso real del 13/11/2026: $ 3.024.537 gastados el día 13 proyectaban **$ 6.979.700** de gasto y un cierre de **−$ 2.619.992**, cuando ningún mes del año superó $ 4,93 M.

**Why:** es la cifra que más alarma del dashboard y está sistemáticamente inflada en la primera mitad del mes, justo cuando más se mira.

**Resolución:** `get_expense_projection(user, month, year)` en `apps/core/utils.py`, que usan la web (`apps/reports/views.py`) y la API (`apps/api/v1/views/dashboard.py`):

```text
proyección = gastado en el período
           + (gasto variable del período / días transcurridos) × días restantes
           + gastos fijos activos sin pago en el período
```

- **Qué es fijo:** un gasto con `recurring`. El monto de un fijo pendiente es su último pago o, si nunca se pagó, `estimated_amount`, con el mismo criterio que `display_amount`. No se suman los fijos sin ningún monto ni las cuotas con `start_date` posterior al período.
- **Qué cuenta como pagado:** un pago dentro del período financiero, no del mes calendario de `status_for()`. Con un período que empieza el 10, el alquiler pagado el 5 corresponde al período anterior y sigue pendiente en el actual. Con día de inicio 1 da lo mismo.
- **Queries:** los montos de los fijos se resuelven en una sola query (`Subquery` del último pago y `Exists` del pago en el período); `display_amount` haría una query por cada fijo. La proyección suma 3 queries fijas al dashboard, y el límite de los tests de queries pasó de 24 a 27.
- **Misma base en web y API:** antes, la API sumaba los gastos por mes calendario y contaba los días por período financiero. Ahora la función calcula los gastos y los ingresos del período financiero para ambas. Los demás totales de la API (balance, categorías) siguen por mes calendario y quedan fuera de este DT.
- **Lo que no cambió:** solo se muestra en el período actual, desde el día 3 y con algún gasto registrado.
- **Explicación en la web:** un ícono `?` con tooltip junto a "Proyección al cierre" explica el cálculo sin mostrar montos, para no filtrarlos cuando están ocultos. Tiene `tabindex="0"`, así que también se abre al tocarlo y con el teclado.
- **Tests:** `apps/core/tests/test_expense_projection.py` cubre:
  - fijo pagado al inicio;
  - fijo pendiente con último pago;
  - último pago antes que el estimado;
  - fijo sin monto;
  - fijos inactivos;
  - cuotas sin empezar;
  - ingresos fuera del período;
  - día de inicio 10;
  - casos sin proyección;
  - web y API devolviendo lo mismo.

**Pendiente para la próxima versión mobile:** el mismo `?` con la explicación en `projection_banner.dart`.

**Nota de datos (no es código):** en la cuenta revisada, "Inversiones" ($ 464.740 en noviembre) está cargado como gasto, lo que también infla el total y la proyección y deja "Ahorro acumulado" en $ 0. Si es ahorro, corresponde registrarlo como movimiento de una meta.

---

### DT-112 — Dashboard: "Evolución mensual" dibuja como cero los meses sin datos y no se lee

**Estado:** ✅ Resuelto (fase 2 en v1.30.1, fase 3 en v1.31.0)

Gráfico de líneas de `static/js/dashboard.js` (`evolutionChart`):

- Los meses sin movimientos llegan como `0` (febrero, marzo y agosto de 2026 en la cuenta revisada; el reporte anual los muestra como "—"), y las líneas caen a cero como si ese mes no se hubiera gastado nada.
- Mide 150 px de alto para 11 meses y 4 series, así que se ve aplastado.
- `tension: 0.4` curva las líneas, que inventan valores entre meses y pasan por debajo de cero aunque ningún mes fue negativo salvo abril.
- La serie "Ahorro" está en cero todo el año cuando no hay metas, y solo agrega ruido.

**Why:** es el único gráfico que muestra la tendencia del año, y hoy sugiere una tendencia que no existe.

**Fase 2 (v1.30.1):** `_get_monthly_evolution()` envía `None` en las 4 series para un mes sin ingresos, gastos ni depósitos de ahorro. Si el mes tiene datos en alguna serie, las demás siguen en `0`, porque es un valor real. El tooltip de `dashboard.js` filtra los `null`.

**Fase 3 (v1.31.0):** el gráfico vive en `static/js/evolution_chart.js`, compartido por el dashboard y el reporte anual. Ingresos y gastos van como barras agrupadas, el balance como línea recta (`tension: 0`) y "Ahorro" solo aparece si tiene algún valor. La leyenda va abajo y los meses abreviados (Ene, Feb...) sin rotar. Lo arma `_evolution_context()` (`apps/reports/views.py`), que también decide los huecos.

- **Dashboard:** últimos 6 meses hasta el mes seleccionado, aunque crucen de año (en ese caso los meses llevan el año: "Dic 25"). Mide 260 px de alto, también en celular. El selector de año se reemplazó por un link "Ver año completo" al reporte anual: con 6 meses móviles el selector ya no tenía sentido, y de paso se ahorran las 2 queries que buscaban el primer año con datos.
- **Reporte anual:** el año completo, 300 px de alto, arriba de la tabla. No se muestra si el año no tiene movimientos.

**Segunda revisión (2026-11-13, v1.30.0):**

- **Celular:** a 390 px de ancho el gráfico es ilegible. La leyenda en dos líneas y los meses rotados a 45° ocupan casi todos los 150 px, y las 4 series quedan como una línea plana. Fase 3: más altura en mobile, leyenda abajo o compacta, meses abreviados (Ene, Feb...) sin rotar.
- **Dónde va:** el gráfico anual completo pasa al reporte anual, que hoy es solo una tabla y tiene lugar para leerlo. En el dashboard queda una versión corta de los últimos 6 meses.

---

### DT-113 — Gastos: "Acumulado del mes" se extiende al futuro y "Gastos por día" esconde el gasto variable

**Estado:** ✅ Resuelto (fase 2 en v1.30.1, fase 3 en v1.31.0)

En el resumen del listado de gastos (`static/js/expense_list.js`, `expenseDailyChart` y `expenseDailyBarChart`):

- **Acumulado del mes:** la línea sigue hasta el último día del mes con el valor de hoy (el 13/11 quedaba plana en $ 3.024.537 del 14 al 30), como si ya se supiera que no habrá más gastos. El eje Y arranca en $ 500.000 y no en cero, lo que exagera las subidas, y la curva (`tension: 0.3`) suaviza saltos que en realidad son pagos puntuales.
- **Gastos por día:** dos o tres pagos grandes (≈ $ 1 M los días 3 y 10, alquiler y cuotas) aplastan la escala y los gastos chicos del día a día no se ven, que son los que uno quiere controlar.

**Why:** son los gráficos para seguir el ritmo de gasto dentro del mes, y hoy muestran sobre todo cuándo se pagaron los fijos.

**Fase 2 (v1.30.1):** en el mes actual, el acumulado envía `None` para los días posteriores a hoy y la línea se corta. Las barras de "Gastos por día" no cambian. El eje Y del acumulado tiene `beginAtZero: true`.

**Fase 3 (v1.31.0):** "Gastos por día" son barras apiladas: variables en rojo y fijos (gastos con `recurring`) en gris, con leyenda. El acumulado pasa a `tension: 0`. Los dos gráficos miden 160 px. Los pagos fijos grandes siguen marcando la escala, pero ahora se distinguen de un vistazo del gasto variable.

---

### DT-114 — Distribución de gastos: los dos donuts agrupan "Otros" con criterios distintos

**Estado:** ✅ Resuelto (v1.31.0)

Con los mismos datos de noviembre, el donut del dashboard muestra los 5 grupos principales más "Otros" ($ 631.895, `apps/reports/views.py`, "top 5 grupos + Otros"), y el del listado de gastos muestra 7 grupos más "Otros" ($ 199.266, `apps/expenses/views.py`, agrupa los segmentos menores al 3 %). En el dashboard, "Otros" termina siendo la segunda porción más grande.

**Why:** dos gráficos de lo mismo que no coinciden generan desconfianza en los números, aunque los totales estén bien.

**Resolución:** `split_donut_segments()` en `apps/core/utils.py`, usada por los dos donuts: va a "Otros" lo que esté por debajo del 3 % del total (`DONUT_MIN_PCT`), con un máximo de 7 segmentos propios (`DONUT_MAX_SEGMENTS`). "Otros" usa siempre `#adb5bd` (`DONUT_OTHERS_COLOR`). Antes el dashboard usaba `#6c757d`, el mismo gris que una categoría de la paleta. `apps/core/tests/test_donut_segments.py` verifica que el dashboard y el listado den las mismas porciones para los mismos datos.

---

### DT-115 — Proyección: los pagos únicos grandes que no son gastos fijos se extrapolan como gasto diario

**Estado:** ✅ Resuelto (v1.31.0, opción A)

Encontrado en la segunda revisión de gráficos (2026-11-13, v1.30.0). Con DT-111 la proyección bajó de $ 6,98 M a $ 4,90 M, pero sigue cerrando en −$ 535.446. El cálculo hace lo que se definió: el problema es que trata como gasto variable a pagos únicos que no están cargados como gasto fijo. "Tarjetas de Crédito" ($ 454.263) e "Inversiones" ($ 464.740) suman cerca de dos tercios del gasto variable del mes, y se multiplican por los 17 días que faltan.

**Why:** el usuario no tiene por qué cargar el pago de la tarjeta como gasto fijo para que la proyección sea razonable, y un cierre negativo que no va a ocurrir hace que se deje de mirar el número.

**Opciones:**

- **A (recomendada):** calcular el ritmo diario sin los gastos individuales excepcionalmente grandes del período, y sumarlos una sola vez, como los fijos. Hay que definir el umbral (por ejemplo, un gasto que supere un porcentaje del gasto variable del período o un múltiplo de la mediana) y explicarlo en el tooltip. Se aplica en `get_expense_projection()`, así que llega también a la app mobile.
- **B:** no tocar el cálculo y cargar la tarjeta como gasto fijo. Depende de que cada usuario lo haga.

**Resolución (opción A):** en `get_expense_projection()`, un gasto variable individual que supere el 20 % del gasto variable del período (`ONE_OFF_EXPENSE_SHARE`) se suma una sola vez y no entra en el ritmo diario. Se calcula con una query más, así que el límite de queries del dashboard no cambia: la eliminación del selector de año (DT-112) ahorró 2. El tooltip de la proyección explica la regla y llega a la app mobile por la API.

- **Por qué un porcentaje del variable y no un monto fijo:** escala con el nivel de gasto de cada usuario. En la cuenta revisada, el gasto variable de noviembre ronda $ 1,4 M (lo gastado menos unos $ 1,6 M de fijos pagados), así que el umbral queda cerca de $ 283.000. La tarjeta ($ 454.263) y la inversión ($ 464.740) quedan fuera del promedio si cada una se cargó como un solo gasto; los gastos del día a día siguen dentro. Verificar en producción después del deploy.
- **Caso borde aceptado:** si en el período hay un solo gasto variable, siempre supera el 20 % y no se extrapola: la proyección es lo gastado más los fijos pendientes. Con un solo dato no hay ritmo que proyectar, así que es preferible a multiplicarlo por los días que faltan.
- **Tests:** pago puntual contado una sola vez, gasto bajo el umbral que sigue en el ritmo, y un único gasto variable. Los tests de DT-111 pasaron a usar gastos diarios chicos, para seguir probando la extrapolación.

**Nota de datos:** "Inversiones" es tema de carga, no de código: si es ahorro, corresponde registrarlo como movimiento de una meta (hoy deja "Ahorro acumulado" en $ 0).

---

### DT-116 — Gráficos: ajustes menores de la segunda revisión

**Estado:** ✅ Resuelto (v1.31.0; el punto del botón flotante se descartó)

- **Botón flotante sobre el eje:** en desktop, el botón rojo flotante (FAB) tapa la etiqueta "Noviembre" del eje X de "Evolución mensual". Basta con un margen inferior en el contenedor o el gráfico.
- **Lista "Por grupo" con scroll interno:** en el resumen de gastos muestra 5 de 8 grupos y el resto queda escondido detrás de una barra de scroll, aunque hay espacio para mostrarlos.
- **Donut "Por método de pago":** 3 valores en un donut de 120 px no agregan nada que la lista con porcentajes no diga. Quitar el donut y dejar solo la lista.

**Why:** son detalles que hacen que los gráficos se vean descuidados o escondan información sin necesidad.

**Resolución:**

- **Botón flotante: descartado.** El FAB es fijo y se muestra a propósito en todas las pantallas (lo usa el tour). Mientras se hace scroll tapa cualquier contenido que pase por la esquina, no solo este gráfico, y al final de la página siempre queda espacio libre. No es un problema del gráfico.
- **Lista "Por grupo":** sin `max-height` ni scroll interno, muestra todos los grupos. Se quitaron el degradado inferior y su función `initLegendFade()`.
- **Método de pago:** se quitaron el donut (`expenseMethodDonut`, `initSmallDonut()` y su contexto `method_donut_*`). La lista ahora muestra también el monto de cada método.

---

### DT-117 — Gráficos nuevos: ritmo contra el mes anterior y gráfico en el reporte anual

**Estado:** ✅ Resuelto (v1.31.0)

- **Ritmo del mes contra el mes anterior:** en "Acumulado del mes", sumar en gris la línea completa del mes anterior. Responde de un vistazo si se va gastando más o menos que el mes pasado al mismo día, que es la pregunta que el acumulado solo no contesta.
- **Gráfico en el reporte anual:** barras de ingresos y gastos por mes con el balance como línea, sobre la tabla existente. Es el gráfico rehecho de DT-112, movido a donde hay lugar para leerlo.

**Why:** son las dos preguntas que hoy ningún gráfico responde bien: "¿voy bien este mes?" y "¿cómo vengo en el año?".

**Resolución:**

- **Mes anterior:** `ExpenseListView._previous_month_cumulative()` arma el acumulado diario del mes anterior (cruza de año en enero) y lo recorta a los días del mes que se está viendo. Se dibuja en gris punteado detrás del acumulado, con la aclaración "en gris, el mes anterior" en el título. Solo se calcula si no hay otros filtros además de mes y año: con un filtro de categoría o de método, comparar contra el total del mes anterior sería engañoso. Usa el mes calendario, igual que el listado.
- **Reporte anual:** ver DT-112, fase 3.
- No se agregaron más gráficos que estos.

---

### DT-118 — Gráficos: detalles de la revisión en producción de v1.31.0

**Estado:** ✅ Resuelto (v1.35.4)

Encontrados al revisar la v1.31.0 en producción con Playwright (2026-11-13), después de cerrar DT-112 a DT-117:

- **Ranking de categorías del dashboard con scroll interno:** el contenedor tiene `height: 320px; overflow-y: auto` (`templates/reports/dashboard.html`), así que muestra 8 de 11 grupos y el resto queda escondido. Es el mismo problema que se corrigió en la lista "Por grupo" de Gastos (DT-116).
- **Eje Y del reporte anual con mucho espacio negativo:** un solo mes con balance apenas negativo (abril, −$ 25.690) hace que Chart.js extienda el eje hasta −$ 2 M, el siguiente paso de la escala. El gráfico se lee igual, pero un quinto del alto queda vacío.

**Why:** ninguno muestra datos incorrectos, pero el primero esconde información sin necesidad y el segundo desperdicia espacio en el gráfico principal del reporte anual.

**Camino de resolución:**

- **Ranking:** quitar el alto fijo y el scroll, o mostrar los primeros grupos con un "Ver todos" que expanda la lista. Hay que cuidar que la tarjeta no quede mucho más alta que la del donut de al lado.
- **Eje Y:** en `static/js/evolution_chart.js`, fijar `suggestedMin` en un margen proporcional al mínimo real, por ejemplo el 10 % del máximo, para que un negativo chico no obligue a un paso entero de la escala. Verificar con un mes negativo grande, que debe seguir viéndose completo.

**Resolución (2026-11-19, v1.35.4):**

- **Ranking:** sin alto fijo ni scroll. Se ven los primeros 8 grupos y, si hay más, el resto lleva `collapse ranking-extra` y un botón "Ver N más" / "Ver menos" (collapse de Bootstrap con `data-bs-target=".ranking-extra"`, el texto se alterna por CSS según `aria-expanded`, sin JS propio). Con 8 o menos no aparece el botón. Tests en `TestRankingVerMas`.
- **Eje Y:** `suggestedMin` no alcanza, porque Chart.js igual redondea el mínimo al paso siguiente de la escala; se usa `min` fijo en −10 % del máximo solo cuando el mínimo es negativo y menor a ese 10 %. Ese tick no es redondo (por ejemplo −$ 800k) y quedaba pegado al $ 0, así que su etiqueta se oculta. Verificado con Playwright: −$ 25.690 frente a $ 8 M deja el eje en −$ 800k (antes −$ 2 M); −$ 3 M sigue con la escala automática (−$ 5 M) y se ve completo; sin negativos el eje arranca en $ 0.

---

### DT-119 — Endurecimiento de seguridad: lockout por (IP, usuario) y docs de la API solo para staff

**Estado:** ✅ Resuelto (v1.35.1; la IP real de axes, en v1.35.2)

Hallazgos de una revisión de seguridad en producción (2026-11-16, Playwright + sondeos no destructivos):

- **Lockout de axes solo por `username`:** con `AXES_LOCKOUT_PARAMETERS = ["username"]`, un tercero que supiera tu email podía fallar el login 5 veces desde cualquier IP y dejarte fuera 1 hora (DoS dirigido de cuenta).
- **Schema y Swagger de la API públicos:** `/api/v1/schema/` y `/api/v1/docs/` respondían 200 sin autenticación y exponían toda la superficie de la API (endpoints, campos, parámetros).

**Why:** ambos bajan la barra para un atacante. El lockout por usuario, pensado para frenar el brute-force, habilitaba el bloqueo dirigido de la cuenta del dueño; los docs públicos entregaban el mapa completo de la API.

**Resolución:**

- `AXES_LOCKOUT_PARAMETERS = [["ip_address", "username"]]`: el bloqueo pasa a ser por el par (IP, usuario). Se elimina el DoS dirigido y el brute-force de una cuenta desde una sola IP sigue cortado a los `AXES_FAILURE_LIMIT` intentos. Como SimpleJWT pasa el `request` a `authenticate()`, axes también cubre `/api/v1/auth/token/`.
- `SpectacularAPIView` y `SpectacularSwaggerView` con `permission_classes=[IsAdminUser]` y `authentication_classes=[SessionAuthentication]` (en `apps/api/v1/urls.py`): el dueño los ve con su sesión de staff; un anónimo recibe 401/403.
- Se quitó `SILENCED_SYSTEM_CHECKS = ["axes.W006"]` de `prod.py`: W006 avisaba del lockout solo-por-username y ya no se dispara, porque la combinación incluye `ip_address`. El comentario que afirmaba que Render hacía llegar todas las IPs como `127.0.0.1` estaba desactualizado: los logs de producción (2026-11-16) muestran IPs públicas reales vía `X-Forwarded-For`.

**Verificado en producción (2026-11-16):** `/api/v1/schema/` y `/api/v1/docs/` → 403 sin sesión de staff.

**Corrección (2026-11-18, v1.35.2) — axes veía `127.0.0.1` para todos.** La verificación del 16/11 de que axes registraba la IP real fue errónea: la IP pública que se vio salía del log de seguridad propio (`get_client_ip`, que leía `X-Forwarded-For`), no de axes. Al probar la falsificación de `X-Forwarded-For` se encontró:

- `ipware` no está instalado, así que axes ignoraba `AXES_IPWARE_PROXY_COUNT` y `AXES_IPWARE_META_PRECEDENCE_ORDER` y usaba `REMOTE_ADDR`. En Render, `REMOTE_ADDR` es `127.0.0.1` para todas las requests (confirmado en el admin de axes con un login fallido de `xff-test@example.invalid`). El bloqueo por (IP, usuario) quedaba, en la práctica, solo por usuario: el DoS dirigido seguía abierto.
- Headers medidos con un endpoint temporal solo para staff, por `controldegastos.ar` y por `control-gastos-fr8z.onrender.com` (los dos pasan por Cloudflare, que Render pone delante de todos sus servicios):
  - `X-Forwarded-For`: `[lo que mande el cliente], IP real, IP de Cloudflare, IP interna de Render`. Falsificable al inicio.
  - `CF-Connecting-IP`: la IP real. Si el cliente lo manda, Cloudflare responde 403.
  - `True-Client-IP`: Cloudflare lo reescribe con la IP real. `X-Real-IP`: Cloudflare lo descarta.

Resolución: `get_client_ip` en `apps/core/logging.py` devuelve `CF-Connecting-IP` o, si no viene (desarrollo, tests), `REMOTE_ADDR`, y nunca lee `X-Forwarded-For`. Axes la usa vía `AXES_CLIENT_IP_CALLABLE`, y también el log de seguridad y el límite de `/healthz/`, que antes tomaban el primer valor de `X-Forwarded-For` (falsificable). Se borraron los `AXES_IPWARE_*` y el endpoint de diagnóstico. Tests de spoofing en `apps/users/tests/test_auth_logging.py` (`TestAxesClientIp`), `apps/core/tests/test_logging.py` y `apps/core/tests/test_healthz.py`.

**Riesgo aceptado (v1.35.2):** depende de que Cloudflare siga delante de Render. Si dejara de estarlo, `CF-Connecting-IP` no llegaría y se volvería a `REMOTE_ADDR` (`127.0.0.1`), es decir, al estado anterior al fix, nunca a uno peor; pero en ese escenario sin Cloudflare un cliente podría mandar `CF-Connecting-IP` falso. Si Render cambia de proxy, revisar con un endpoint de diagnóstico como el de esta corrección.

**Riesgo aceptado:** el lockout por combinación permite el brute-force distribuido (muchas IPs) contra una cuenta, 5 intentos por IP. Para esta app, con contraseñas validadas por Django, el DoS dirigido era la amenaza más realista. No se agregó un throttle por IP en el login: detrás de Cloudflare + Render, DRF tomaría la IP del proxy (salvo configurar `NUM_PROXIES`) y, con el CGNAT de las redes móviles, agruparía usuarios no relacionados en un mismo cubo, con riesgo de disponibilidad desproporcionado.

---

### No reproducido: selector de ícono en "Apariencia" de Ahorro no responde al tap

Reportado por Geri Rampersad: en la pantalla de crear meta de ahorro, los color dots del picker de color funcionan, pero los íconos de categoría (auto, casa, avión) arriba de ellos no responden al tocarlos.

**Investigación:** revisado `mobile/lib/features/savings/screens/saving_form_screen.dart` — el `InkWell` con `onTap: () => setState(() => _icon = choice.$1)` (línea ~236) envuelve correctamente el `Container` con el ícono, mismo patrón usado en el resto de la app. No se encontró una causa concreta en la revisión estática del código.

**Verificado manualmente (2026-11-03):** probado en emulador con el usuario de prueba QA (`qatest2026b`) — el selector de ícono funciona correctamente, se puede tocar cualquier ícono y queda seleccionado con el resaltado de color esperado. No se reproduce el bug reportado. Se cierra como probable confusión del tester o versión vieja de la app durante TestFi (14 días de prueba) — consistente con el reporte de otro tester sobre "tracking de un viaje", que tampoco corresponde a ninguna funcionalidad de esta app, sugiriendo que al menos algunos reportes de esta tanda tienen baja señal. No se abre DT activa; si se repite con un paso a paso reproducible, reabrir investigación.

### Sugerencias de producto relevadas (no son bugs)

- **Internacionalización / idioma inglés**: registrado como DT-105 (8 de 14 testers).
- **Dashboard "muy simple"** (Joshua): pedido genérico de mejorar el dashboard, sin detalle concreto de qué agregar.
- **Performance de reportes mensuales** (Shenouda, Oderhohwo): registrado como DT-106, por confirmar.
- **Creación de categorías/subcategorías confusa** (Chedi blessings, día 7): coincide con DT-098/DT-099 ya resueltos.
- **Editar gastos "podría ser más fácil"** (Oderhohwo, segunda nota): comentario genérico sin detalle accionable.
- **Setear metas de ahorro "poco claro"** (Oderhohwo, segunda nota): posiblemente relacionado al bug del selector de ícono reportado por Geri Rampersad — sin confirmar.
- Feedback positivo sin acción: Shenouda, Abdullahi, "Slimruth" (parcial, con reserva de idioma) calificaron la app como sólida, fácil de navegar y sin errores/crashes encontrados.
- **"Tracking de viaje" (Slimruth)**: mención de rastreo de un viaje que no se mueve — no corresponde a ninguna funcionalidad de Control de Gastos (la app no tiene tracking de ubicación/viajes). Posible confusión del tester con otra app que estaba probando en paralelo. No se investiga.

### Riesgo aceptado
Los comentarios genéricos sin detalle accionable ("dashboard muy simple", "editar gastos podría ser más fácil", "metas de ahorro poco claras") no se registran como deuda: no hay forma de saber qué cambiar. Si se repiten con usuarios reales después del lanzamiento, se vuelven a evaluar con más contexto.

---

### DT-120 — Límite mensual en subcategorías del sistema

**Estado:** ✅ Resuelto (v1.39.0 web · Mobile 1.35.0+46)

El límite mensual (`monthly_alert_threshold`, DT-088) se guarda en `Category`, así que solo se puede definir en subcategorías propias: las del sistema (Transporte, Supermercado…) son compartidas por todos los usuarios y no se editan, ni en la web ni en la app.

**Why:** reportado por el propio usuario al querer ponerle límite a Transporte desde la app (2026-11-21). Casi todos los usuarios cargan sus gastos en categorías del sistema, así que hoy el límite queda fuera del alcance de la mayoría.

**Camino de resolución:** guardar el límite por usuario en `CategoryOverride` (donde ya vive el "oculta para mí") y resolverlo con una función que priorice el override sobre el valor de la categoría. Adaptar `is_over_alert_threshold`, `spending_alerts.py`, el listado web, el serializer y la app, con un formulario de límite propio para las categorías del sistema. Necesita versión web minor y build mobile.

**Resolución:** `CategoryOverride.monthly_alert_threshold` + `Category.alert_threshold_for(user)`: en las propias devuelve el campo de la categoría y en las del sistema el del override del usuario. Decisiones:
- **Solo el límite, no el resto de la categoría.** Nombre, color e ícono siguen siendo compartidos; el formulario del sistema tiene un único campo (web: `categories:limit`; API: acción `limit`; app: diálogo) en vez de reutilizar el de edición.
- **"Mostrar" ya no borra el override**, lo actualiza (`is_hidden=False`): la fila ahora puede guardar el límite. Puede quedar una fila sin nada personalizado; no molesta y evita lógica de limpieza.
- **El listado web y el serializer leen los overrides una vez por pedido** (mapa por `category_id`); el serializer los cachea en su `context`, compartido por todo el listado. De paso se eliminó la consulta por categoría que hacía `is_hidden`.
- **La exportación** incluye las categorías del sistema ocultas o con límite propio.
- La validación (solo subcategorías de gasto del sistema, monto ≥ 0) vive en `CategoryOverride.clean` y `CategoryLimitForm`, que la API reutiliza.

---

### DT-121 — Pedido de calificación en Google Play

**Estado:** ✅ Resuelto (v1.40.1 web · Mobile 1.36.1+48)

La app nunca pedía una calificación, y la cantidad de reseñas y las estrellas pesan en la posición de Play y en la decisión de instalar.

**Why:** era la palanca más barata para que la app llegue a más personas, junto con el link a Play en la landing (que tampoco existía).

**Resolución:**
- `ReviewPromptService` (`mobile/lib/data/services/review_prompt_service.dart`) con el cuadro oficial de `in_app_review`: la persona califica sin salir de la app. Se llama desde `create()` y `quickCreate()` de `ExpenseListNotifier` solo si el guardado salió bien, sin `await`, y cualquier error queda en `debugPrint`.
- **Umbrales**: 10 gastos cargados desde el dispositivo, 7 días desde el primer uso, 90 días entre pedidos y 3 pedidos como máximo, guardados en `SharedPreferences`. Son conservadores porque la API no informa si la persona calificó ni si el cuadro llegó a mostrarse (Google aplica su propia cuota): sin ese dato, insistir solo molesta a quien ya calificó.
- Se cuenta como pedido solo si `isAvailable()` da verdadero, para no gastar intentos en dispositivos sin Play.
- Momento: después de guardar un gasto, que es una acción completada, y no al abrir la app.
- "Calificar la app" en Acerca de abre la ficha con `url_launcher`, igual que los otros links de esa pantalla, en vez de `openStoreListing`: no hace falta pasar la pantalla a Riverpod.
- 9 tests mobile: 7 del servicio (umbrales de gastos y días, una vez, 90 días, máximo 3, sin Play, error sin propagar), 1 de Acerca de y aserciones nuevas en `expense_provider_test.dart` (se llama al guardar y no si falla).

**Riesgo aceptado:** los umbrales se cuentan por dispositivo: reinstalar la app los reinicia. Para un pedido que Google igual limita, no justifica guardarlos en el backend.

**Ampliación (v1.41.0 web · Mobile 1.37.0+49):**
- **Aviso en la web móvil**: solo con sesión iniciada (quien ya usa la web es quien más chances tiene de instalar) y solo en Android, porque no hay app para iOS. La detección es en el navegador y no en el servidor, para que la misma respuesta HTML sirva a cualquier dispositivo. No hay forma de saber si la app ya está instalada, por eso se puede cerrar para siempre (`localStorage`, por navegador).
- **"Recomendar la app"**: `share_plus` y no un link directo a WhatsApp, para que la persona elija dónde compartir.
- Cada origen lleva su `utm_source`/`utm_campaign` (tabla en `docs/FICHA_PLAY_STORE.md`) para medir en Play Console qué canal trae instalaciones.

---

### DT-122 — Grupos de gastos compartidos con amigos (estilo Splitwise)

**Estado:** ⏳ Pendiente (falta diseño)

Hoy los gastos compartidos son solo del hogar del usuario (`HouseholdMember`, DT-059 para balances). No hay forma de armar un grupo puntual con amigos (un viaje, una salida, un regalo), cargar lo que pagó cada uno y saber cuánto le tiene que devolver cada persona a quien pagó.

**Why:** es un caso de uso muy común y una razón para que otras personas se sumen a la app: quien organiza un viaje invita a los demás. Pedido del usuario el 2026-12-06.

**Camino de resolución (a definir en el diseño):**
- Grupos con nombre y miembros; uno o varios grupos por usuario.
- Cada gasto del grupo indica quién pagó y entre quiénes se divide: partes iguales para empezar; montos o porcentajes distintos más adelante.
- Balance por grupo y liquidación simplificada: la menor cantidad de transferencias para saldar ("Ana le paga $12.300 a Juan").
- Registrar pagos de liquidación para dejar el grupo en cero.
- Preguntas abiertas:
  - ¿Los miembros son contactos sin cuenta (como `HouseholdMember`) o usuarios de la app con invitación?
  - ¿Los gastos del grupo cuentan en los gastos personales de cada uno, y en qué parte (lo que pagó o lo que le toca)?
  - ¿Pesos y dólares mezclados en un mismo grupo?
  - ¿Reemplaza al hogar actual o convive con él?

**Relación con DT-059:** DT-059 plantea balances y liquidación dentro del hogar. Conviene diseñar las dos juntas: el hogar podría ser un grupo más, con la misma lógica de balances.


---

### DT-123 — Categorías como tarjetas en Nuevo gasto compartido

**Estado:** ✅ Resuelto (v1.41.8)

En Nuevo gasto la categoría se elige con tarjetas agrupadas por categoría padre, con buscador y link para crear una nueva (`templates/expenses/expense_form.html` + `static/js/transaction_form.js`). En Nuevo gasto compartido sigue siendo un `<select>` (`{{ form.category }}` en `templates/shared_expenses/shared_expense_form.html`).

**Why:** hallazgo 14 de la revisión de UX con Lucas y Caro (`docs/ux_reviews/2026-12-06-web-lucas-caro.md`): quien usa los dos formularios encuentra dos formas distintas de hacer lo mismo. En v1.41.3 se resolvió la otra mitad (moneda ARS/USD, categorías sin "(Gasto)", monto grande) y esta quedó afuera porque necesita más cambios que un ajuste visual.

**Camino de resolución:** que la vista de compartidos pase al contexto las categorías agrupadas igual que la de gastos y que el template use el mismo bloque de tarjetas, sacándolo a un parcial compartido por los formularios de gasto, ingreso y gasto compartido. Revisar que `transaction_form.js` no dependa de otros campos del formulario de gasto antes de cargarlo en compartidos. Cubrir con tests que el formulario compartido muestre las tarjetas y que guarde la categoría elegida.

**Resolución:** el bloque de tarjetas sale a `templates/components/category_picker.html`, con el link de vuelta y los textos como parámetros (`next_url`, `noun`, `kind`). Lo usan los formularios de gasto, ingreso y gasto compartido. Las vistas de compartidos pasan `categories_by_group` igual que la de gastos (mismo conjunto que el queryset del formulario: subcategorías de gasto, sin las ocultas). El formulario de compartidos toma el id `sharedExpenseForm`, que `main.js` inicializa con `initTransactionForm`, y la tarjeta elegida se marca en azul, el color de la sección. Se sacó la configuración del `<select>` de categoría de `SharedExpenseForm`, que ya no se dibuja.

**Bug encontrado al conectar el script:** el campo de cotización del formulario de compartidos (`exchange-rate-row`) estaba oculto desde la v1.6.0 y ningún script lo mostraba. Con USD se enviaba el valor inicial 1 y el gasto quedaba valuado a $1 por dólar. Ahora usa el mismo bloque que Nuevo gasto (`exchangeRateField`): aparece con USD, trae la cotización oficial y se valida antes de enviar. Además, el alta ya no arranca con `exchange_rate` en 1: si falla la consulta del dólar oficial, el campo queda vacío y la validación exige escribirlo, en vez de volver a mandar 1 (en pesos, `clean_exchange_rate` sigue forzando 1). Verificado en el navegador guardando un gasto de USD 100. Los gastos compartidos en dólares cargados antes desde la web pueden tener cotización 1.

**Tests:** tarjetas y buscador en el alta, categoría guardada, categorías ajenas ocultas, categoría actual marcada al editar, cotización oculta en pesos y visible en dólares, cotización guardada y USD sin cotización rechazado (`apps/shared_expenses/tests.py`, `apps/core/tests/test_ux_review_web.py`).

---

### DT-124 — Toques navideños en la app y en el ícono

**Estado:** 🟡 En progreso (web y ficha de Play en v1.41.5 a v1.41.7; app pendiente)

Agregar elementos navideños en temporada: como mínimo un gorro de Papá Noel en el ícono de la app y, si suma, detalles dentro de la app y la web.

**Alcance decidido para 2026 (2026-12-14):**
- **Web:** favicons navideños (32 y 192 px) del 15/12 al 6/1, con la fecha en hora de Argentina (`is_christmas_season` en `apps/core/context_processors.py`, variable `CHRISTMAS_SEASON` en `templates/base.html`). Se repite sola cada año. Los archivos tienen otro nombre (`favicon-*-navidad.png`), así el navegador no se queda con el favicon de siempre en caché. El de 32 px se usa aunque los adornos no se distingan a ese tamaño: decisión del usuario.
- **Nieve en la web (v1.41.6, 2026-12-16):** copos, arbolitos y destellos que caen sobre la página, con la misma ventana de fechas (`static/js/navidad.js` y `static/css/navidad.css`, que se cargan solo si `CHRISTMAS_SEASON` es verdadero, así que se activa sola cada año). Partió de un snippet del usuario, con estos ajustes:
  - JS y CSS en archivos estáticos y no inline: la CSP de producción no permite scripts inline (`CSP_SCRIPT_SRC` sin `unsafe-inline`).
  - Cae sin parar en todas las pantallas (v1.41.7). En la v1.41.6, dentro de la app caía una sola vez por sesión del navegador para no distraer mientras se cargan gastos, pero así pasaba desapercibida: el usuario prefirió que se vea siempre, aun con el costo de batería en el celular.
  - `aria-hidden` en cada partícula, para que los lectores de pantalla no lean 40 copos; no se muestra con `prefers-reduced-motion`; 20 partículas en pantallas angostas en vez de 40.
  - `z-index: 1035`: sobre el navbar, debajo del offcanvas, los modales y los toasts. `pointer-events: none`, así no bloquea clics.
  - Los símbolos se escriben con escapes Unicode, no como emojis literales (regla de estilo del proyecto).
  - Para cambiar las fechas se toca solo `is_christmas_season`; para desactivarla un año, se saca el bloque `{% if CHRISTMAS_SEASON %}` del script en `templates/base.html`.
- **Ficha de Play:** ícono navideño cargado a mano en Play Console; el de siempre queda en `docs/play_store/icono_512.png` para volver a subirlo el 7/1 (ver `docs/FICHA_PLAY_STORE.md`).
- **App:** no cambia este año. El logo solo aparece en el login, que casi nadie ve, y una versión nueva llegaba tarde por la revisión de Play. El ícono instalado tampoco cambia.
- **Diseño:** hecho por el usuario en Canva, sin gorro (no encontró uno): estrella, arbolito, regalo, muñeco de jengibre, acebo y copos sobre el ícono de siempre. Los maestros de 1024 px están en `docs/brand/navidad/`. Los adornos salieron de SVG Repo (svgrepo.com, colección "christmas" multicolor). En SVG Repo cada ícono tiene su propia licencia (CC0, MIT, CC BY y otras), así que hay que confirmar la de cada adorno usado y dar atribución si alguno es CC BY.
- **Zona segura:** el arbolito, el acebo y la estrella quedan fuera del círculo central de 66dp del ícono adaptativo de Android. Si algún día se usa como ícono instalado, hay que achicar o reubicar los adornos.

**Why:** pedido del usuario el 2026-12-06. Un detalle de temporada hace que la app se sienta cuidada y viva, justo cuando se está difundiendo.

**Camino de resolución (cada opción tiene un costo distinto):**
- **Ícono de la ficha de Google Play:** se cambia en Play Console (Presencia en la tienda → Ficha principal) sin publicar una versión nueva. Es lo más barato, pero solo se ve en la tienda, no en el teléfono de quien ya la tiene instalada. Hay que acordarse de volverlo atrás en enero y registrarlo en `docs/FICHA_PLAY_STORE.md`.
- **Ícono instalado (launcher):** Android no permite cambiar el ícono sin una versión nueva. Hay dos caminos:
  - publicar una versión con el ícono navideño y otra en enero para sacarlo, o sea dos revisiones de Play con fecha justa;
  - tener los dos íconos en el APK con `activity-alias` y alternar por fecha con `setComponentEnabledSetting`. Contra: al cambiar, algunos launchers cierran la app o borran el acceso directo de la pantalla de inicio. Hay que probarlo antes de decidir.
- **Dentro de la app y la web, por fecha** (por ejemplo, del 15/12 al 6/1): gorrito sobre el saludo "Hola, …" del inicio o el logo del sidebar, y favicon navideño en la web. Si se decide por fecha en el código, sale en una sola versión y se repite sola cada año. Respetar el modo oscuro y "Ocultar montos", y no tapar números.
- **Fechas:** una versión mobile tarda unos días entre la prueba interna y la revisión de Play, así que para esta temporada hay que decidir antes de mediados de diciembre. Si no, queda para el año siguiente.

---

## D-022 — Reglas de categorización

**Fecha:** 2026-11-14
**Estado:** ✅ Implementado (v1.33.0 web; administración desde mobile pendiente)

### Contexto
La carga rápida (v1.32.0) y el importador de resúmenes sugieren una categoría, pero no recordaban las correcciones: si el usuario cambiaba la sugerencia, la próxima vez se volvía a sugerir la misma. Es la entrega 2 de la tanda 1 del roadmap de producto.

### Decisión
- **Modelo `CategoryRule`** (`apps/categories`): usuario, texto y categoría, con el texto único por usuario. El texto se guarda normalizado (minúsculas, sin acentos, solo letras y números) y coincide por **palabras completas y consecutivas**: `super` aplica a "Super Coto" pero no a "superpancho". Si coinciden varias, gana la de más palabras. La lógica vive en `apps/categories/rules.py`.
- **Prioridad**: regla > historial > nombre de la categoría, tanto en la carga rápida como en el importador.
- **Aprendizaje automático, con criterios distintos según el origen**:
  - Carga rápida: se aprende cuando la categoría guardada difiere de la sugerida, también cuando no había sugerencia. La regla usa la descripción completa.
  - Importador: solo cuando el usuario cambia una categoría que venía sugerida, y con la descripción original del resumen (no la editada). Las filas sin sugerencia no crean reglas porque suelen ser comercios de una sola vez ("MERPAGO*KIOSCO 4821") que llenarían la lista de ruido; el historial por descripción exacta ya las cubre.
- **Administración** en Categorías › Reglas: listar, crear, editar (para acortar una regla aprendida a la palabra clave) y borrar.
- Las reglas cuya categoría está oculta se ignoran; si se borra la categoría, se borran sus reglas (`CASCADE`).

### Alternativas descartadas
- **Solo reglas explícitas**: casi nadie las crearía a mano; el valor está en que se aprendan solas.
- **Coincidencia por subcadena**: reglas cortas como `super` capturarían palabras que no tienen nada que ver.

### Riesgo aceptado
Las reglas aprendidas usan la descripción completa, así que pueden ser más largas de lo ideal ("super coto palermo"). Se acepta porque se pueden editar en la pantalla de reglas. La app mobile ya recibe la sugerencia por regla a través de `quick-parse`, pero no aprende ni administra reglas hasta la próxima versión mobile.

---

## D-023 — Resumen semanal por push y email

**Fecha:** 2026-11-16
**Estado:** ✅ Implementado (v1.35.0 web; el switch en mobile llega con la próxima versión mobile). El cierre de período queda para la fase 4b.

### Contexto
Hasta ahora, para saber cómo venía la semana o el mes había que entrar a la app; solo se avisaban vencimientos y umbrales. Es la entrega 4 de la tanda 1 del roadmap de producto, que se divide en el resumen semanal (4a) y el de cierre de período (4b).

### Decisión
- **Qué y cuándo**: los lunes, el resumen de la semana anterior (lunes a domingo). Incluye cuánto se gastó y en cuántos gastos, la categoría que más pesó, la comparación con la semana previa y cuánto se lleva del período financiero frente a los ingresos. La lógica vive en `apps/notifications/summaries.py`.
- **Si no hubo gastos en la semana, no se manda nada**: un resumen vacío enseña a ignorar el siguiente.
- **Canales**: push a quien tenga un dispositivo activo y email solo a quien tenga el **email verificado**, para no rebotar contra direcciones sin confirmar y cuidar la reputación del dominio en Brevo. Una entrada en la campanita, igual que los demás avisos.
- **Preferencia `summaries_enabled`, activada por defecto**, que cubre push y email. Se cambia desde Mi cuenta y la API. Cada email trae un link de baja firmado (`django.core.signing`) que funciona sin iniciar sesión; el GET solo pide confirmación, porque los escáneres de links de los clientes de correo abren los links y darían de baja sin que el usuario lo pidiera.
- **Por tandas**: el endpoint `/api/v1/notifications/cron/summaries/` entrega hasta 25 usuarios por request (Render corta a los 60 s) y devuelve `{"sent", "remaining"}`. El workflow `reminders.yml` lo llama en bucle hasta `remaining: 0`, o hasta que una tanda no entregue nada.
- **Tope de 200 emails por día**, contados con `SummaryLog.emailed`: el plan gratuito de Brevo da unos 300 y el resto queda para verificación de cuenta y cambio de contraseña. Si el tope corta, los usuarios sin push quedan para el día siguiente.
- **Idempotencia y reintento**: `SummaryLog` (usuario, tipo, inicio del período, único) se crea solo si algún canal entregó. Lo que no salió se reintenta en las ejecuciones siguientes hasta el miércoles; después se descarta, porque un resumen semanal del jueves ya no sirve.

### Alternativas descartadas
- **Activación opcional (opt-in)**: casi nadie lo encontraría ni lo activaría; con baja de un clic, el costo de recibirlo sin pedirlo es bajo.
- **Enviar todo en un solo request**: con cientos de usuarios supera los 60 s del request de Render.
- **Email HTML**: `send_brevo_email` manda texto plano; un HTML prolijo se puede sumar después sin cambiar la lógica.

### Riesgo aceptado
Si un usuario tiene push pero el tope de emails ya se alcanzó, recibe solo el push y no se le reenvía el email al día siguiente. El email no lleva el encabezado `List-Unsubscribe`, porque `send_brevo_email` no permite encabezados; la baja es por el link del pie.

---

## D-024 — Tu año: resumen anual en historias (estilo wrapped)

**Fecha:** 2026-12-26
**Estado:** ✅ Implementado (v1.42.0 web). En la app, tocar la notificación abre el resumen desde Mobile 1.37.3+52 (DT-125).

### Contexto
Pedido del usuario a fin de año: un balance anual parecido a los resúmenes de fin de año de las apps de música. Hasta ahora solo existía el Reporte Anual, una tabla mes a mes que hay que ir a buscar. Tiene que estar publicado antes del 1/1 para que el envío salga ese día.

### Decisión
- **Página web, no pantalla de la app**: una versión nueva de la app no pasaba la revisión de Play antes del 1/1. La página (`templates/reports/wrapped.html`) no usa `base.html`: va a pantalla completa, sin menú, con fondo distinto por pantalla, barra de progreso, avance automático cada 7 s, toques a los costados, flechas del teclado y pausa. Con `prefers-reduced-motion` no hay animaciones ni avance automático. Sin JS se ve como una página larga.
- **Qué muestra**: cálculo en `apps/reports/wrapped.py` (`build_year_wrapped`), año calendario por la fecha del gasto, montos en pesos con `amount_ars` y ahorro con `deposits_in_ars`, igual que el Reporte Anual. Agrupa en Python sobre una sola consulta de gastos, así que no depende de diferencias de fechas entre SQLite y PostgreSQL. Racha más larga: días seguidos con al menos un gasto.
- **Perfil del año**, la primera regla que se cumple: Ahorrista (ahorro de 15% de los ingresos o más), Constante (14 días seguidos o 150 días con carga), Explorador (12 categorías o más), "Fiel a <categoría>" (una categoría con 40% o más) y En marcha para el resto. Da algo para compartir que no es un monto.
- **Mínimo de 5 gastos** en el año (`MIN_EXPENSES`) para ofrecerlo y enviarlo. Con menos, la página muestra un aviso y un botón para cargar un gasto.
- **Compartir sin montos**: el texto lleva cantidad de gastos, días y perfil, y el link a la landing. Los montos se ven en pantalla con `sensitive-amount`, así el botón de ojo los tapa antes de una captura; usa la misma preferencia guardada que el dashboard.
- **Entradas**: tarjeta en el dashboard del 20/12 al 31/1 (`season_year`), solo con datos suficientes. Es 1 consulta más, y solo en esas fechas. Además, el botón "Tu <año>" en el Reporte Anual. `/dashboard/tu-ano/` redirige al año en curso en diciembre y al anterior el resto del año.
- **Envío**: `send_annual_summaries` en `summaries.py`, del 1 al 7 de enero, por el endpoint del resumen semanal, que ahora suma los dos resultados. Reutiliza las tandas de 25, el tope de 200 emails por día, `SummaryLog` (tipo `annual`, inicio de período el 1/1 del año resumido) para no repetir y la preferencia `summaries_enabled` con su link de baja. El email lleva el link al resumen; el push no lleva montos y dice si el resumen llegó por email o hay que entrar a la web.

### Alternativas descartadas
- **Imagen para compartir generada en el servidor**: suma una dependencia de dibujo y expone montos si alguien la comparte sin mirar. La tarjeta final está pensada para capturarla.
- **Comparar con el año anterior**: con la inflación, una comparación nominal en pesos confunde más de lo que informa.
- **Año financiero** (con `financial_month_start_day`): el resumen de fin de año se entiende de enero a diciembre.

### DT-125 — Tu año en la app

**Estado:** ✅ Resuelto (v1.42.2 / Mobile 1.37.3+52)

La notificación `annual_summary` llega a la app instalada, pero `routeForPushData` no conoce el tipo: al tocarla se abre la app sin ir al resumen, y el historial le pone el ícono genérico. Se acepta porque la versión de la app no llegaba al 1/1, y el email lleva el link.

**Camino de resolución:** en la próxima versión de la app, que el tipo `annual_summary` abra la página de la web con `url_launcher`, usando el `year` que ya manda el push, y sumarle un ícono en `iconForNotificationType`. Más adelante, si el resumen se usa, evaluar una pantalla nativa con los mismos datos expuestos por la API.

**Resolución:** `webUrlForPushData` en `push_notification_service.dart` arma el link a `/dashboard/tu-ano/<año>/` con el `year` del push, y la app lo abre con `url_launcher` al tocar la notificación, el "Ver" del aviso con la app abierta o el ítem del historial. El historial no guarda el año y abre `/dashboard/tu-ano/`, que redirige al último resumen. El navegador no comparte la sesión de la app: si pide entrar, el login ahora respeta `next` y vuelve al resumen. Ícono `celebration_outlined` en el historial. La pantalla nativa queda para cuando haya datos de uso.
