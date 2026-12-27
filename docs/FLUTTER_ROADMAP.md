# Roadmap: App Móvil Flutter — Control de Gastos

Documento de trazabilidad para el desarrollo de la app mobile.  
Cada fase se tilda al completarse. Las subtareas se marcan con ✅ al cerrar.

---

## Estado Actual

- ✅ Backend Django completo (web app funcional en producción — v1.42.2, en https://controldegastos.ar)
- ✅ API REST completa (DRF + JWT, todos los endpoints)
- ✅ App Flutter publicada en Google Play — producción, Mobile 1.37.3+52 (la notificación de Tu año abre el resumen; incluye el recordatorio diario, el avance de límites en Categorías, el pago de gastos fijos con monto editable, las metas con "US$", recomendar y calificar, y los arreglos de UX de las 1.36 y 1.37), solo Argentina
- ✅ Prueba cerrada con testers completada y acceso a producción aprobado (ver Fase 8)
- ✅ Paridad con la web en reglas de categorías (Mobile 1.30.0+41)

---

## FASE 0 — Preparar el Backend para API
**Estado:** ✅ Completa (2026-06-04)

### 0.1 Instalar y configurar DRF + JWT
- [x] Instalar `djangorestframework`, `djangorestframework-simplejwt`, `django-cors-headers`
- [x] Configurar `REST_FRAMEWORK` con autenticación JWT en settings
- [x] Configurar `CORS_ALLOWED_ORIGINS` para Flutter en desarrollo
- [x] Agregar a `INSTALLED_APPS`: `rest_framework`, `corsheaders`

### 0.2 Endpoints de Auth
- [x] `POST /api/v1/auth/token/` — obtener access + refresh token
- [x] `POST /api/v1/auth/token/refresh/` — renovar access token
- [x] `POST /api/v1/auth/register/` — crear cuenta
- [x] `GET  /api/v1/auth/me/` — perfil del usuario autenticado
- [x] `PUT  /api/v1/auth/me/` — actualizar perfil

### 0.3 Endpoints base
- [x] `CategoryViewSet` — CRUD, solo propias + sistema
- [x] `ExpenseViewSet` — CRUD, filtros mes/año/categoría
- [x] `IncomeViewSet` — CRUD, filtros mes/año
- [x] `SavingViewSet` — CRUD + depósitos/retiros

### 0.4 Tests de Fase 0
- [x] `apps/api/tests/test_auth.py`
- [x] `apps/api/tests/test_categories.py`
- [x] `apps/api/tests/test_expenses.py`
- [x] `apps/api/tests/test_income.py`
- [x] `apps/api/tests/test_savings.py`

---

## FASE 1 — Completar API REST
**Estado:** ✅ Completa (2026-06-04)

### 1.1 Endpoints de Gastos Recurrentes
- [x] `RecurringExpenseSerializer` — nota: el modelo no tiene `amount`, se deriva de `last_expense`
- [x] `RecurringExpenseViewSet` — CRUD
- [x] Action `mark_paid` — crea un `Expense` vinculado
- [x] Action `pending` — lista pendientes del mes actual
- [x] Registrar en `urls.py`

### 1.2 Endpoints de Ingresos Recurrentes
- [x] `RecurringIncomeSerializer`
- [x] `RecurringIncomeViewSet` — CRUD
- [x] Action `mark_received` — crea un `Income` vinculado
- [x] Action `pending` — lista pendientes del mes actual
- [x] Registrar en `urls.py`

### 1.3 Endpoints de Gastos Compartidos
- [x] `SharedExpenseSerializer`
- [x] `HouseholdMemberSerializer`
- [x] `SharedExpenseViewSet` — CRUD
- [x] `HouseholdMemberViewSet` — CRUD
- [x] Registrar en `urls.py`

### 1.4 Endpoint de Dashboard
- [x] `DashboardView` (APIView) — `GET /api/v1/dashboard/?month=6&year=2026`
- [x] Response incluye: `total_expenses`, `total_income`, `balance`, `expenses_by_category`, `income_by_category`, `savings_progress`, `pending_recurring`, `recent_transactions`

### 1.5 Tests de Fase 1
- [x] `apps/api/tests/test_recurring.py`
- [x] `apps/api/tests/test_recurring_income.py`
- [x] `apps/api/tests/test_shared_expenses.py`
- [x] `apps/api/tests/test_dashboard.py`

### 1.6 Documentación API
- [x] Instalar `drf-spectacular`
- [x] Configurar `DEFAULT_SCHEMA_CLASS` en settings
- [x] Exponer `GET /api/schema/` y `GET /api/docs/` (Swagger UI)

---

## FASE 2 — Setup Proyecto Flutter
**Estado:** ✅ Completa (2026-06-04)

### 2.1 Crear proyecto
- [x] `flutter create --org com.tudominio control_gastos_app`

### 2.2 Dependencias (pubspec.yaml)
- [x] `flutter_riverpod`, `riverpod_annotation`
- [x] `dio`
- [x] `flutter_secure_storage`, `shared_preferences`
- [x] `go_router`
- [x] `intl`
- [x] `freezed_annotation`, `json_annotation`
- [x] Dev: `build_runner`, `freezed`, `json_serializable`, `riverpod_generator`

### 2.3 Estructura de carpetas
- [x] Crear estructura `lib/` con `core/`, `data/`, `features/`, `routing/`
- [x] Features: `auth`, `dashboard`, `expenses`, `income`, `shared_expenses`

---

## FASE 3 — Implementar Core Flutter
**Estado:** ✅ Completa (2026-06-04)

### 3.1 Configuración de API
- [x] `api_service.dart` con Dio + interceptors (Bearer token, refresh automático)

### 3.2 Repositorios
- [x] `auth_repository.dart`
- [x] `expense_repository.dart`
- [x] `income_repository.dart`
- [x] `shared_expense_repository.dart`
- [x] `dashboard_repository.dart`

### 3.3 Providers con Riverpod
- [x] `auth_provider.dart`
- [x] `expense_provider.dart`
- [x] `income_provider.dart`
- [x] `shared_expense_provider.dart`
- [x] `dashboard_provider.dart`

### 3.4 Router
- [x] `app_router.dart` con GoRouter
- [x] Redirect a `/login` si no autenticado
- [x] Rutas: `/splash`, `/login`, `/register`, `/dashboard`, `/expenses`, `/income`, `/shared-expenses`
- [x] Helper `formatters.dart` para montos ARS

---

## FASE 4 — Implementar Features Flutter
**Estado:** ✅ Completa (MVP — 2026-06-05)

### 4.1 Auth
- [x] `splash_screen.dart` (check token, redirect)
- [x] `login_screen.dart`
- [x] `register_screen.dart`

### 4.2 Dashboard
- [x] `dashboard_screen.dart`
- [x] Widget `balance_card.dart`
- [x] Widget `expense_chart.dart` (pie chart por categoría)
- [x] Widget `recent_transactions_list.dart`
- [x] Widget `pending_recurring_card.dart`

### 4.3 Expenses
- [x] `expense_list_screen.dart` (con filtros mes/año)
- [x] `expense_form_screen.dart` (crear/editar)
- [x] Widget `expense_tile.dart`
- [x] Widget `category_selector.dart` (reemplazado por bottom sheets anidados)

### 4.4 Income
- [x] `income_list_screen.dart`
- [x] `income_form_screen.dart`
- [x] Widget `income_tile.dart`

### 4.5 Shared Expenses
- [x] `shared_expense_list_screen.dart` (filtros mes/año, totales por persona)
- [x] `shared_expense_form_screen.dart` (crear/editar — quién pagó)
- [x] `household_members_screen.dart` (ver, agregar, eliminar miembros)
- [x] Widget `shared_expense_tile.dart`

### 4.6 Categories
- [x] `categories_screen.dart` (lista agrupada por tipo y grupo)
- [x] Crear grupo y subcategoría con selector de color
- [x] Eliminar subcategorías propias (protege las del sistema)

### 4.7 Savings
- [x] `savings_list_screen.dart` (cards con progreso, depósito/retiro/editar/eliminar)
- [x] `saving_detail_screen.dart` (resumen + historial de movimientos)
- [x] `saving_form_screen.dart` (crear/editar, selector de ícono y color)
- [x] Card de meta con progress bar (`_SavingCard`, inline en la lista)
- [x] Diálogos de depósito/retiro (`_showMovementDialog`, inline en la lista)

### 4.8 Recurring (Gastos Fijos)
- [x] `recurring_list_screen.dart` (con estados pagado/pendiente/vencido)
- [x] `recurring_form_screen.dart` (crear/editar)
- [x] Action "Marcar como pagado" desde la lista (menú contextual)

### 4.9 Settings
- [x] `settings_screen.dart`
- [x] Editar perfil, moneda default, día inicio mes, cerrar sesión

### 4.10 Acerca de
- [x] `about_screen.dart` — versión de la app, sitio web, desarrollador y contacto por email
- [x] Acceso desde Settings (`ListTile` en sección "Información")
- [x] Web: tarjeta "Acerca de" en `templates/users/profile.html` con la misma información

---

## FASE 5 — Polish y Release
**Estado:** ✅ Completada

### 5.1 UI/UX
- [x] Tema claro/oscuro con persistencia (SegmentedButton en Settings)
- [x] Animaciones de transición entre pantallas (fade + slide suave via GoRouter)
- [x] Pull to refresh en listas (RefreshIndicator en todas las pantallas)
- [x] Empty states con ícono, subtítulo y acción (widget EmptyState reutilizable)
- [x] Skeleton loaders en dashboard (DashboardSkeleton con animación pulse)
- [x] Dashboard optimizado: balance card con totales tocables, recurrentes compactos con progreso, accesos directos a Compartidos y Categorías

### 5.2 Offline Support
- [x] Cache local con shared_preferences (dashboard y gastos)
- [ ] Sincronización automática al reconectar (diferido)
- [x] Indicador visual de modo offline (OfflineBanner en dashboard)

### 5.3 Build & Release
- [x] `flutter build appbundle --release` — app-release.aab generado (54 MB)
- [x] Application ID: `app.controlgastos`, nombre: "Control de Gastos", versión: 1.12.0+1
- [x] Keystore de firma configurado
- [x] Android: Google Play Console — cuenta verificada, app publicada en prueba interna (ver "Estado Actual" para la versión vigente)

---

## FASE 6 — Testing
**Estado:** ✅ Completa (2026-06-07) — 51 tests pasando

### 6.1 Unit Tests
- [x] `auth_provider` — login exitoso, login fallido, logout
- [x] `dashboard_provider` — carga de datos, cambio de mes, reload
- [x] `expense_provider` — CRUD, filtros por mes
- [x] `recurring_provider` — marcar pagado, revertir pago, estados, delete

### 6.2 Widget Tests
- [x] `BalanceCard` — valores positivos y negativos, callbacks
- [x] `EmptyState` — con y sin acción, con y sin subtítulo
- [x] `PendingRecurringCard` — con pendientes, todos pagados, vencidos
- [x] `DashboardSkeleton` — renderiza sin errores
- [x] `LoginScreen` — validación de campos, toggle contraseña, contenido

### 6.3 Integration Tests
- [ ] Flujo auth: login → dashboard → logout (pendiente — requiere entorno de staging)

---

## FASE 7 — v2 Features
**Estado:** ✅ Completa (2026-06-21)

### 7.1 Mejoras pendientes (deuda técnica)
- [x] DT-048 — ícono representativo de la app
- [x] DT-049 — deshacer "marcar pagado" en gastos fijos
- [x] DT-054 (mobile) — proyección de cierre de período en dashboard
- [x] Fix — selector de ícono al crear categoría + caché de categorías no invalidada al crear gasto

---

## FASE 8 — Notificaciones y lanzamiento oficial
**Estado:** 🚧 En curso

### 8.1 Notificaciones push (D-019)
- [x] Registro del dispositivo, envío desde el backend y recordatorios de gastos fijos (Fases A-C2)
- [x] Envío diario en producción vía GitHub Actions (Fase D)
- [x] Campanita con historial y preferencia (Fase C3)
- [x] Bump a 1.26.0+34
- [x] Merge `develop` → `main`, ejecución manual del workflow "Recordatorios push" y verificación en producción (`{"sent": 0}`: sin dispositivos registrados hasta publicar la 1.26.0)
- [x] AAB 1.26.0+34 subido a Play Console (después del deploy del backend)
- [x] Fase E1 (gasto fijo vencido sin pagar) y E2 (alertas de gastos) — Mobile 1.27.0+35
- [x] Merge a `main` del backend de E1/E2 y AAB 1.27.0+35 subido a Play Console (en ese orden)
- [x] Mobile 1.27.1+36 con los arreglos del feedback de testers (DT-103, DT-104, DT-107), antes de publicar en producción
- [x] Fase E3-E5: recordatorio de carga, inicio del mes financiero, ingreso recurrente esperado (detalle en D-019)

### 8.2 Publicación oficial en Google Play
- [x] Prueba cerrada con testers por el período que exige Google Play
- [x] Política de Privacidad actualizada con Firebase Cloud Messaging (identificador del dispositivo y texto del aviso)
- [x] Formulario de seguridad de los datos en Play Console: agregar "Dispositivo u otros IDs" (funcionalidad de la app, no compartido, se puede borrar)
- [x] Solicitar acceso a producción en Play Console (cuestionario sobre la prueba cerrada) — enviada el 2026-11-10, en revisión
- [x] Mobile 1.27.1+36 promovida de prueba interna a prueba cerrada (en revisión)
- [x] Mobile 1.27.2+37 (sin BETA, links a controldegastos.ar) subida a prueba interna y promovida a prueba cerrada (en revisión)
- [x] Acceso a producción aprobado por Google (2026-11-12)
- [x] 1.27.2+37 promovida de prueba cerrada a producción, solo Argentina, lanzamiento al 100 % (enviada a revisión el 2026-11-13)
- [x] Aprobada y publicada en Google Play (2026-11-13)
- [x] Revisar la ficha de la tienda antes de publicar: capturas sin BETA, descripción ajustada, contacto y privacidad en `controldegastos.ar` (2026-11-13)
- [x] Publicar en producción (2026-11-13)

---

## Estimación de tiempo

| Fase | Descripción | Estimado |
|---|---|---|
| 0 | Preparar backend (DRF + JWT + endpoints base) | 4-6 hs |
| 1 | Completar API (recurring, dashboard, docs) | 3-4 hs |
| 2 | Setup Flutter | 1 hs |
| 3 | Core (API, models, routing) | 4-5 hs |
| 4 | Features (todas las pantallas) | 16-20 hs |
| 5 | Polish & release | 6-8 hs |
| **Total** | | **34-44 hs** |

---

## Registro de progreso

| Fecha | Fase | Tarea completada |
|---|---|---|
| 2026-06-04 | Fase 0 | DRF + JWT + CORS instalados y configurados |
| 2026-06-04 | Fase 0 | Endpoints auth: token, refresh, register, me |
| 2026-06-04 | Fase 0 | Endpoints base: categories, expenses, income, savings |
| 2026-06-04 | Fase 0 | 40 tests pasando (auth, categories, expenses, income, savings) |
| 2026-06-04 | Fase 1 | Endpoints recurring, recurring-income, shared-expenses, household-members, dashboard |
| 2026-06-04 | Fase 1 | drf-spectacular instalado — Swagger UI en /api/v1/docs/ |
| 2026-06-04 | Fase 1 | 68 tests pasando en total (28 nuevos) |
| 2026-06-04 | Fase 2 | Proyecto Flutter creado en mobile/, dependencias instaladas |
| 2026-06-04 | Fase 3 | API service, auth repository, router, splash/login/register/dashboard screens |
| 2026-06-04 | Fase 3 | Login screen funcionando en emulador Android (API 37) |
| 2026-06-04 | Fase 4 | Dashboard completo: balance, pie chart, recurrentes pendientes, últimos movimientos |
| 2026-06-04 | Fase 4 | Expenses: lista con filtros, formulario crear/editar/eliminar con bottom sheets de categoría |
| 2026-06-04 | Fase 4 | Income: lista con filtros, formulario crear/editar/eliminar |
| 2026-06-04 | Fase 4 | Dashboard invalida automáticamente al mutar gastos o ingresos |
| 2026-06-05 | Fase 4 | Shared Expenses: lista con totales por persona, form crear/editar, miembros del hogar |
| 2026-06-05 | Fase 4 | Colores alineados con web: danger=gastos, success=ingresos, primary=#0d6efd=compartidos |
| 2026-06-05 | Fase 4 | Settings: editar perfil, moneda, día de inicio, cerrar sesión |
| 2026-06-06 | Fase 4 | Categories: lista agrupada, crear grupos/subcategorías, eliminar propias |
| 2026-06-06 | Fase 5 | Empty states con widget reutilizable en todas las pantallas |
| 2026-06-06 | Fase 5 | Dashboard: balance tocable, recurrentes compactos con progreso, botones Compartidos y Categorías |
| 2026-06-06 | Fase 4 | Recurring (Gastos Fijos): lista con estados pagado/pendiente/vencido, form crear/editar, acción "Marcar como pagado" — verificado completo, roadmap actualizado |
| 2026-06-06 | Fix | AndroidManifest: permiso INTERNET agregado — APK release puede hacer requests de red |
| 2026-06-06 | Fase 4 | Recurring (Gastos Fijos): lista, formulario, marcar pagado, editar, eliminar |
| 2026-06-06 | Fase 4 | Savings: lista con cards de progreso, detalle con historial de movimientos, form con selector de ícono/color, depósito/retiro/editar/eliminar, acceso desde dashboard |
| 2026-06-06 | Fase 5 | Tema claro/oscuro con persistencia en SharedPreferences |
| 2026-06-06 | Fase 5 | Animaciones de transición: fade + slide en todas las rutas |
| 2026-06-06 | Fase 5 | Skeleton loaders en dashboard |
| 2026-06-06 | Fase 6 | Definida fase de testing: unit, widget e integration tests |
| 2026-06-06 | Fase 5 | Dashboard: indicador "Actualizado hace X minutos" + confirmación al refrescar |
| 2026-06-06 | Fase 5 | Formularios de gasto/ingreso rediseñados: monto destacado, íconos, secciones, color de categoría |
| 2026-06-06 | Fix | API categorías: page_size ignorado truncaba el listado a 50 — agregada paginación configurable |
| 2026-06-06 | Fase 4 | Acerca de: pantalla móvil propia (versión, sitio web, desarrollador, contacto) accesible desde Settings + tarjeta equivalente en "Mi perfil" en la web |
| 2026-06-07 | Fix | Dashboard: card de gastos fijos siempre visible — ícono verde cuando todos pagados, naranja cuando hay pendientes |
| 2026-06-07 | Fix | Gastos compartidos: chequeo de miembros del hogar antes de permitir nuevo gasto |
| 2026-06-07 | Fase 5 | Offline support: cache local en dashboard y gastos, banner visual cuando no hay conexión |
| 2026-06-07 | Fase 5 | Build & Release: application ID app.controlgastos, keystore configurado, appbundle generado |
| 2026-06-07 | Fase 6 | Testing completo: 51 tests pasando — 4 unit providers + 5 widget tests |
| 2026-06-07 | Fase 4 | Gastos compartidos: bloquea creación si no hay miembros del hogar cargados |
| 2026-06-07 | Fase 4 | Dashboard: acceso permanente a Gastos Fijos, card visible siempre (no solo con pendientes) |
| 2026-06-07 | Fix | Login: detección de errores 401 vía DioException en lugar de parsear strings; corrige pantalla negra con credenciales incorrectas |
| 2026-06-07 | Fix | CI: resueltos 18 warnings de drf_spectacular que rompían `check --deploy` |
| 2026-06-07 | Fase 4 | Botón de Cafecito (donaciones) agregado en web y mobile |
| 2026-06-08 | Fase 4 | Auth: aviso de intentos restantes antes del bloqueo (django-axes) en web y mobile |
| 2026-06-08 | Fix | Mobile: formato argentino en montos — separador de miles y decimales corregido |
| 2026-06-12 | Fix | Web: favicon optimizado, SEO en landing, páginas de error y correcciones ortográficas |
| 2026-06-14 | Fase 4 | Proyección de cierre de período en dashboard mobile — `_ProjectionBanner` + campos nuevos en `/api/v1/dashboard/` (DT-054 mobile) |
| 2026-06-14 | Fase 4 | Eliminado campo "Tipo de gasto" de web y mobile (modelo, forms, views, serializer, admin, templates, tests) |
| 2026-06-15 | Fase 5 | Bump versión mobile a 1.15.0+4 — release sin tipo de gasto subido a Google Play Console |
| 2026-06-15 | Fase 5 | Google Play Console: cuenta verificada, app publicada |
| 2026-06-21 | Fix | Mobile: agregado selector de ícono al crear categoría (faltaba la UI, se enviaba un valor fijo no perteneciente al catálogo) |
| 2026-06-21 | Fix | Mobile: categoría nueva no aparecía al crear un gasto — `categoriesProvider` no se invalidaba al crear, solo al borrar |
| 2026-06-21 | Fix | Mobile: mapeo de íconos de categoría corregido y centralizado en `core/utils/category_icons.dart` — comparaba sin el prefijo `bi-` que usa el backend |
| 2026-06-21 | Fase 5 | Bump versión mobile a 1.15.1+5 — fix de categorías subido a Google Play Console |
| 2026-06-25 | Fase 4 | Comprometido del mes que viene en dashboard mobile — `_NextMonthCommitmentCard` + campos nuevos en `/api/v1/dashboard/` (DT-057) |
| 2026-06-25 | Fase 5 | Bump versión mobile a 1.16.0+6 |
| 2026-07-02 | Fase 4 | Semáforo de urgencia en gastos fijos pendientes — `days_until_due` en API + `PendingRecurringCard` actualizado con colores y etiquetas de proximidad (DT-063) |
| 2026-09-29 | Fase 5 | Bump versión mobile a 1.16.0+7 — fix de versión desactualizada en "Acerca de" (mostraba 1.13.0) y validación de username con espacios en el registro |
| 2026-09-30 | Fase 4 | Mobile: corregido guardado de ingreso con grupo de categoría sin subcategorías — `incomeCategoriesProvider` no se invalidaba al crear categoría, y el form no permitía usar un grupo directo como categoría (sí lo permite el modelo en Ingresos) |
| 2026-09-30 | Fase 5 | Bump versión mobile a 1.16.0+8 |
| 2026-10-01 | Fase 5 | Bump versión mobile a 1.16.0+9 — el build +8 se había compilado antes del fix real, se recompiló con el fix incluido |
| 2026-10-01 | Fase 4 | Botón de ojo para ocultar montos en el dashboard — `amountsHiddenProvider` + widget `SensitiveText`, persistencia en `shared_preferences` (DT-065) |
| 2026-10-02 | Fase 4 | Aviso de novedades al entrar al dashboard — `AlertDialog` comparando versión contra `shared_preferences` (DT-068) |
| 2026-10-02 | Fix | Color del botón "Invitame un Cafecito" corregido — estaba en naranja (`#FF5C00`) en vez del violeta de marca `#7C64BF` (DT-069) |
| 2026-10-02 | Fase 5 | Bump versión mobile a 1.16.0+10 |
| 2026-10-03 | Fix | Colores semánticos centralizados en `ThemeExtension` (`AppSemanticColors`) — 21 archivos usaban literales hex repetidos para gastos/ingresos/ahorros/compartidos/vencimientos en vez de leer del tema (DT-071) |
| 2026-10-03 | Fase 5 | Bump versión mobile a 1.16.1+11 |
| 2026-10-03 | Fix | Errores de red mostrados sin mapear — nuevo widget `ErrorStateView` (modo completo y compacto) reusado en 13 pantallas, con mensaje amigable, reintento y detalle técnico solo en debug (DT-072) |
| 2026-10-03 | Fase 5 | Bump versión mobile a 1.16.2+12 |
| 2026-10-03 | Fase 5 | Skeletons generalizados a listas (gastos, ingresos, fijos, ahorros, compartidos, miembros) — `ListSkeleton` reusando los bloques de `DashboardSkeleton` (DT-073) |
| 2026-10-03 | Fase 5 | Bump versión mobile a 1.16.3+13 |
| 2026-10-04 | Fix | Área táctil ampliada a 44x44px en selectores de color/ícono de categorías y metas de ahorro (DT-074) |
| 2026-10-04 | Fase 5 | Bump versión mobile a 1.16.4+14 |
| 2026-10-04 | Fix | Nombre accesible (`Semantics`) agregado a selectores de color e ícono de categorías y metas de ahorro, para lectores de pantalla (DT-075) |
| 2026-10-04 | Fase 5 | Bump versión mobile a 1.16.5+15 |
| 2026-10-04 | Fix | Validación de categoría movida al campo correcto y snackbar redundante eliminado en los 4 formularios de transacciones (DT-076) |
| 2026-10-04 | Fase 5 | Bump versión mobile a 1.16.6+16 |
| 2026-10-04 | Fix | Versión en "Acerca de" leída con `package_info_plus` en vez de constante manual desincronizada (DT-078) |
| 2026-10-04 | Fase 5 | Bump versión mobile a 1.16.7+18 (build 17 descartado por Play Console, ya usado) |
| 2026-10-04 | Fase 4 | Términos y condiciones y Política de privacidad agregados en Acerca de (DT-079) |
| 2026-10-04 | Fase 5 | Bordes redondeados y fuente más chica en campos de Configuración (DT-079) |
| 2026-10-04 | Fase 4 | Toggle porcentaje/monto en el gráfico de Gastos por categoría del dashboard — `expenseChartViewProvider` (DT-079) |
| 2026-10-04 | Fase 5 | Bump versión mobile a 1.17.0+19 |
| 2026-10-05 | Fase 4 | Login rediseñado: logo real de la app, badge "BETA" y firma "Hecho con ❤️ by NK" (DT-081) |
| 2026-10-05 | Fase 5 | Bump versión mobile a 1.18.0+20 |
| 2026-10-05 | Fase 4 | Recupero de contraseña: endpoints de API (`auth/password/reset/` + `/confirm/`) y 2 pantallas nuevas en mobile (`forgot_password_screen`, `reset_password_screen`) (DT-083) |
| 2026-10-05 | Fase 5 | Bump versión mobile a 1.19.0+21 |
| 2026-10-06 | Fase 4 | Reportar un problema en mobile: endpoint `feedback/`, captura automática del último `DioException` via interceptor, pantalla nueva en Configuración (DT-084) |
| 2026-10-06 | Fase 5 | Bump versión mobile a 1.20.0+22 |
| 2026-10-06 | Fix | No se podía cargar un gasto sin crear antes una subcategoría propia — grupos de sistema "Sin clasificar"/"Sueldo" sin subcategorías tras una simplificación anterior, corregido con datos (migración 0012), sin cambios de código mobile (DT-085) |
| 2026-11-09 | Fase 4 | Notificaciones push, Fase B2 (D-019): `firebase_core` + `firebase_messaging`, permiso de notificaciones, registro del dispositivo por FID al iniciar sesión y desregistro en el logout. Verificado en emulador. |
| 2026-11-09 | Fase 4 | Notificaciones push, Fase C2 (D-019): ícono y canal propios, aviso dentro de la app en primer plano y navegación a Gastos fijos al tocar la notificación. Verificado en emulador con la app abierta, minimizada y cerrada. |
| 2026-11-09 | Fase 4 | Notificaciones push, Fase C3b (D-019): campanita en el dashboard con punto de no leídos, pantalla Notificaciones con historial y el interruptor de recordatorios de gastos fijos. Verificado en emulador. |
| 2026-11-09 | Fase 5 | Bump versión mobile a 1.26.0+34 (notificaciones push). Se documentan el lanzamiento pendiente, la solicitud de acceso a producción en Google Play y las próximas notificaciones (Fase E de D-019). |
| 2026-11-09 | Fase 4 | Notificaciones push, Fase E (D-019): avisos de gastos fijos vencidos y alertas de gastos (umbral del período y límite de subcategoría), canal propio "Alertas de gastos", interruptor nuevo y navegación por tipo. Bump a 1.27.0+35. Verificado en emulador. |
| 2026-11-09 | Fix | Feedback de testers (D-021): accesos directos del dashboard sin cortes en pantallas angostas (DT-103), desplegable del día de vencimiento con altura limitada (DT-104, el bug reportado se descartó en DTD-004) y banner de proyección sin desborde con la fuente agrandada (DT-107). Verificado en emulador a 360 dp. Sin bump: salen en la 1.27.1+36. |
| 2026-11-10 | Fase 5 | Bump versión mobile a 1.27.1+36 con los arreglos DT-103, DT-104 y DT-107, para subir antes de pedir el acceso a producción. |
| 2026-11-10 | Fase 5 | Solicitud de acceso a producción enviada en Play Console. La 1.27.1+36 se promovió de prueba interna a prueba cerrada para que la versión revisada incluya los arreglos del feedback. |
| 2026-11-10 | Fase 5 | Bump a 1.27.2+37 para el lanzamiento: se quita el cartel BETA del login y salen los links al dominio propio (D-020). Reemplaza a la 1.27.1+36 como versión a publicar en producción. |
| 2026-11-10 | Fase 5 | 1.27.2+37 subida a prueba interna y promovida a prueba cerrada, con notas de versión de lanzamiento. Esperando la aprobación del acceso a producción. |
| 2026-11-12 | Fase 5 | Google aprueba el acceso a producción. Siguiente paso: publicar la 1.27.2+37. |
| 2026-11-13 | Fase 5 | 1.27.2+37 promovida de prueba cerrada a producción (países: Argentina) y enviada a revisión. Se verificó la ficha: capturas sin BETA; se ajustó la descripción para no prometer en la app los reportes y la exportación, que son solo de la web, y se sumaron las alertas de gasto. |
| 2026-11-13 | Fase 5 | **App publicada en producción en Google Play** (1.27.2+37, Argentina). Los canales de prueba interna y cerrada se mantienen para probar las próximas versiones. |
| 2026-11-16 | Fase 8 | Resumen semanal en la app (D-023): interruptor en Notificaciones, ruteo a Gastos desde el push y la campanita, ícono propio y canal de Android "Resumen semanal" (el backend lo envía con `channel_id`). Bump a 1.28.0+38. |
| 2026-11-16 | Fase 8 | Carga rápida de gastos (paridad con la web 1.32.0): hoja con el rayo en el inicio y en Gastos, vista previa con `quick-parse`, guardado con el endpoint nuevo `quick-create` (aprende la regla si se corrige la categoría) y "Formulario completo" con los datos precargados. Bump a 1.29.0+39. |
| 2026-11-17 | Fix | Montos ×100 al editar: los formularios de gasto, ingreso, gasto compartido y meta de ahorro precargaban "8500.00" y lo guardaban como 850000. Se convierte al cargar con `apiAmountToInput`. Sale en la 1.29.0+39. |
| 2026-11-17 | Fix | Login trabado tras reinstalar: el backup automático de Android restauraba los tokens cifrados sin la clave del Keystore. Se desactiva `allowBackup`. Mobile 1.29.1+40. |
| 2026-11-19 | Fase 8 | Reglas de categorías (paridad con la web 1.33.0): pantalla "Reglas" desde la varita de Categorías para listar, crear, editar y borrar reglas, con el selector agrupado de la carga rápida (`pickExpenseCategory`). Backend: endpoint nuevo `/api/v1/category-rules/` con las validaciones de `CategoryRuleForm`. Bump a 1.30.0+41. |
| 2026-11-20 | Fase 8 | Avisos E4/E5 (D-019): "¿Ya cobraste?" abre Ingresos e "inicio del período" abre el dashboard con `go`; íconos en el historial; interruptores y canales renombrados a "Gastos e ingresos fijos" y "Resúmenes". Bump a 1.31.0+42. |
| 2026-11-21 | Fase 8 | Sugerencia de gasto fijo (DT-053, paridad con la web 1.37.0): banner en Gastos con "Crear gasto fijo" (formulario precargado; el backend vincula los pagos detectados) y "No, gracias". Endpoints `recurring/suggestions/` y `recurring/dismiss-suggestion/`. Bump a 1.32.0+43. |
| 2026-11-21 | Fix | Edición de categorías en la app (paridad con la web): lápiz en grupos y subcategorías propios, formulario de creación reutilizado y precargado, límite mensual editable y borrable. Las del sistema siguen solo con ocultar. Bump a 1.33.0+44. |
| 2026-11-22 | Fase 8 | Resumen del último período cerrado (DT-056, paridad con la web 1.38.0): tarjeta "Tu {mes} en resumen" en el inicio con las frases que arma el backend; campo `insights` en `/api/v1/dashboard/` con `text` y `masked_text` para el botón del ojo. Bump a 1.34.0+45. |
| 2026-11-22 | Fase 8 | Límite mensual en subcategorías del sistema (DT-120, paridad con la web 1.39.0): campanita junto al ojo que abre un diálogo con el monto precargado; vaciarlo lo quita. Endpoint `categories/{id}/limit/`. Bump a 1.35.0+46. |
| 2026-11-26 | Fase 5 | 1.35.0+46 promovida a producción en Google Play. Reemplaza a la 1.29.0+39 e incluye las versiones 1.30.0 a 1.34.0 que estaban en prueba interna. |
| 2026-11-26 | Fase 8 | Recordatorio diario de carga (D-019 E3): interruptor opcional "Recordatorio diario" en Notificaciones (apagado por defecto), canal de Android propio, el aviso abre Gastos e ícono en el historial. Bump a 1.36.0+47. |
| 2026-12-06 | Fase 8 | Pedido de calificación en Google Play (DT-121): cuadro oficial de `in_app_review` después de guardar un gasto, con umbrales de 10 gastos, 7 días, 90 días entre pedidos y 3 como máximo; "Calificar la app" en Acerca de. Bump a 1.36.1+48, que reemplaza a la 1.36.0+47 en prueba interna. |
| 2026-12-06 | Fase 8 | "Recomendar la app" en Acerca de con `share_plus` y link de Play con `utm_source=app` (DT-121). Bump a 1.37.0+49, que reemplaza a la 1.36.1+48 en prueba interna. |
| 2026-12-06 | Fix | Metas de ahorro en dólares: la lista, el detalle, los movimientos y los formularios mostraban "$" en vez de "US$" (`formatMoney` y `currencySymbol` en `formatters.dart`). La proyección del inicio deja de mostrar centavos (redondeo en el backend). Bump a 1.37.1+50. |
| 2026-12-06 | Fix | Revisiones de UX de Lucas y Sofía (`docs/ux_reviews/2026-12-06-mobile-iteracion-2.md`): balance que aclara lo descontado de metas, "Te quedaría/Te faltaría", avance de límites en Categorías, pago de gasto fijo con monto editable, crear categoría desde un grupo vacío, sin Novedades en instalación nueva, formatos como en la web, teclado que no se reabre y datos de la cuenta anterior descartados al cerrar sesión (`SessionScope`). Bump a 1.37.2+51, que reemplaza a la 1.37.1+50 en prueba interna. |
| 2026-12-06 | Fase 5 | 1.37.2+51 subida a prueba interna, con notas de versión que resumen lo nuevo desde la 1.35.0+46 de producción (recordatorio diario, límites, gastos fijos, categorías desde el gasto, metas, US$, recomendar y calificar). Siguiente paso: promoverla a producción. |
| 2026-12-27 | Fix | La notificación de Tu año (`annual_summary`) abre el resumen de la web con `url_launcher` desde el push, el aviso con la app abierta y el historial, con ícono propio (DT-125). Bump a 1.37.3+52, que reemplaza a la 1.37.2+51 en prueba interna. |
| 2026-12-27 | Fase 5 | 1.37.3+52 subida a prueba interna y promovida a producción en Google Play (Argentina). Reemplaza a la 1.35.0+46 e incluye las versiones 1.36.0 a 1.37.2, que estaban en prueba interna. Notas de versión: Tu año, recordatorio diario, límites en Categorías, monto editable al pagar un gasto fijo, metas con US$, recomendar y calificar. |
