# Revisión de UX — web, Lucas y Caro — 2026-12-06

**Plataformas:** web en celular, 360 px (Android, Chromium con emulación táctil) y 390 px (iPhone, user agent de Safari). Landing también a 320.
**Personas:** P1 Lucas (recién llegado, cuenta `nuevo`) y P5 Caro (iPhone, cuenta `demo`).
**Versión revisada:** web 1.41.2 · base local `ux_settings` con `seed_demo.py`.

## Resumen

Las dos personas terminan todas sus tareas. Lucas carga su primer gasto y encuentra el total del mes. Caro carga un gasto compartido con Martín y ve su resumen. Los problemas más serios están en los números del inicio:

- El ahorro acumulado suma una meta en dólares como si fueran pesos.
- El balance y la proyección se contradicen: uno da negativo y el otro positivo.
- En la lista de gastos, a 360–390 px, la columna Monto queda cortada y "$ 38.900" se lee "$ 38".

El primer ingreso de una cuenta nueva también tiene problemas: se encima mucho de entrada y la cuenta solo trae la categoría "Varios", sin ninguna pista de cómo crear otras. Ninguna pantalla tiene scroll horizontal de página (R3 se cumple), pero casi todas quedan pegadas a los bordes del celular.

## Hallazgos

| # | Gravedad | Categoría | Dónde | Problema | Criterio |
|---|---|---|---|---|---|
| 1 | Alta | bug visual | Web · Inicio | "Ahorro acumulado" y el balance suman los dólares de una meta en USD como pesos | R1, H4 |
| 2 | Alta | usabilidad | Web · Inicio | El balance da negativo y la proyección positiva; "Te quedan -$ 148.450" sin explicar que se descontó lo ahorrado | H1, H4, R1 |
| 3 | Alta | bug visual | Web · Gastos, Ingresos, Gastos e Ingresos fijos (360–390) | La columna Monto queda cortada: "$ 38.900" se ve "$ 38" | R1, H8 |
| 4 | Media | usabilidad | Web · Primer ingreso | Tour, novedades, banner de Play y toast aparecen a la vez; las novedades hablan de la app de Android, también en iPhone | H8, H10 |
| 5 | Media | usabilidad | Web · Nuevo gasto (cuenta nueva) | Solo se puede elegir "Varios"; al buscar otra categoría no aparece nada ni se ofrece crearla | H10, H9 |
| 6 | Media | bug visual | Web · 8 pantallas a 360–390 | El contenido queda pegado a los bordes del celular, sin margen lateral | H8, A2 |
| 7 | Media | usabilidad | Web · Barra superior (celular) | Hay dos botones de menú; el segundo solo abre "Nuevo" y un ícono de usuario sin texto | H4, H6, A4 |
| 8 | Media | accesibilidad | Web · Inicio y listas | Poco contraste: balance negativo en amarillo (1,63:1), ahorro en celeste y etiquetas blancas sobre cian, naranja y verde | A1, R6 |
| 9 | Media | textos | Web · Inicio | "vs Noviembre" compara 6 días de diciembre contra noviembre completo (-71,3 %) | H1 |
| 10 | Media | usabilidad | Web · Gastos (celular) | Los filtros ocupan toda la primera pantalla; el gasto recién cargado no se ve sin scrollear | H1, H8 |
| 11 | Baja | textos | Web · Login | En el primer ingreso dice "¡Bienvenido de vuelta, nuevo!", con el usuario en vez del nombre | H2 |
| 12 | Baja | bug visual | Web · Landing (320–390) | "Iniciar sesión" y "Crear cuenta" se parten en dos líneas en el encabezado | H8 |
| 13 | Baja | bug visual | Web · Gastos compartidos (390) | Montos partidos en dos líneas ("$" arriba, número abajo), lápiz cortado y el botón flotante tapa un monto | R1, H8 |
| 14 | Baja | consistencia | Web · Nuevo gasto compartido | Moneda y categoría se eligen distinto que en Nuevo gasto ("Peso Argentino" vs "ARS"; lista con "(Gasto)" vs tarjetas) | H4 |
| 15 | Baja | textos | Web · Landing | Arriba de todo solo se ve el botón de Google Play; que se puede usar desde el navegador recién aparece al final | H10 |

### 1. El ahorro en dólares se suma como pesos

- **Persona y tarea:** P5, tarea 3 (ver el resumen del mes).
- **Pasos:**
  1. Entrar como `demo`. Tiene la meta "Notebook nueva": US$ 650 de US$ 1.800.
  2. Mirar "Ahorro acumulado" en el inicio.
- **Qué pasa:** muestra "$ 1.520.650,00 · 47,5 % de $ 3.201.800,00". Esos US$ 650 y US$ 1.800 están sumados como $ 650 y $ 1.800. Además, el depósito en dólares del mes entra en el balance como 650 pesos.
- **Qué se esperaba:** convertir los dólares a pesos antes de sumarlos, o mostrarlos aparte con US$.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/01-inicio-ahorro-y-balance.png)
- **Dónde está en el código:**
  - Ahorro acumulado: `apps/reports/views.py`, alrededor de la línea 265, en el agregado de `current_amount`/`target_amount` sin tener en cuenta la moneda.
  - Balance: `apps/reports/views.py:196-206`, donde `SavingMovement.amount` se suma sin convertir.

### 2. El balance y la proyección se contradicen

- **Persona y tarea:** P5, tarea 3.
- **Pasos:**
  1. Entrar como `demo`. Este mes tiene ingresos, gastos y depósitos a metas.
  2. Leer la tarjeta Balance.
- **Qué pasa:**
  - Balance: "-$ 148.450,00". Al lado dice "Gastaste el 19,1 % de tus ingresos" (en verde) y "Te quedan -$ 148.450,00". Justo abajo, la proyección al cierre da "$ 325.067,00", en positivo.
  - El balance resta los depósitos a ahorro; la proyección no los resta. Ninguna de las dos lo aclara.
  - La proyección además muestra ",00", aunque es una estimación en pesos enteros (R1).
- **Qué se esperaba:** que ambos números partan de la misma base, o que la tarjeta diga que el balance descuenta lo que se mandó a metas.
- **Evidencia:** la misma captura que el hallazgo 1.
- **Dónde está en el código:**
  - `apps/reports/views.py:206`: el balance resta `savings_deposits_total`.
  - `apps/core/utils.py` (`get_expense_projection`): la proyección no lo resta.
  - `templates/reports/dashboard.html`, alrededor de las líneas 150–200.
- **Nota:** en la base de ejemplo, todos los depósitos quedan con la fecha de hoy (`SavingMovement.date` es `auto_now_add`), así que la diferencia se ve exagerada. Igual pasa con cualquier depósito del mes.

### 3. En la lista de gastos, el monto queda cortado

- **Persona y tarea:** P5 recorriendo Gastos; también P1 después de cargar.
- **Pasos:**
  1. Celular a 390 px, entrar como `demo`, ir a Gastos.
  2. Bajar hasta la tabla.
- **Qué pasa:** la tabla mide 562 px dentro de 390 px de pantalla. Se ven Fecha, Categoría y Descripción, pero Monto queda cortado ("$ 38", "$ 6") y Acciones queda fuera. Hay que deslizar la tabla de costado, y nada indica que se puede.
- **Qué se esperaba:** ver el monto completo sin deslizar. En una app de gastos, es la columna principal.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/03-gastos-monto-cortado.png)
- **Dónde está en el código:** las tablas `.table-responsive` de `templates/expenses/`, `templates/income/`, `templates/recurring/` y `templates/recurring_income/`. Pasa lo mismo en las cuatro listas.

### 4. En el primer ingreso se encima todo

- **Persona y tarea:** P1, tarea 2; P5 al entrar.
- **Pasos:** entrar por primera vez como `nuevo` en un celular Android.
- **Qué pasa:** aparecen a la vez:
  - el tour ("Dashboard… Saltar tour / Siguiente"), encima del modal;
  - el modal de novedades "Llevá la app en tu celular v1.41.0";
  - el banner de Google Play;
  - el toast de bienvenida.
  Hay que cerrar tres cosas antes de ver la cuenta. A Caro, en iPhone, le aparece el mismo modal de novedades: habla del aviso para Android y de una opción de la app, nada que ella pueda usar.
- **Qué se esperaba:** que una cuenta recién creada no vea novedades de versiones anteriores, que el tour no se superponga con otro modal y que las novedades exclusivas de la app no se muestren en iPhone.
- **Evidencia:**
  - El tour encima de las novedades, con el toast abajo: ![Captura](2026-12-06-web-lucas-caro/04b-tour-sobre-novedades.png)
  - Novedades, banner y toast juntos: ![Captura](2026-12-06-web-lucas-caro/04-primer-ingreso-encimado.png)
- **Dónde está en el código:**
  - `templates/base.html:85`: el modal de novedades.
  - `static/js/main.js:392`: lo muestra según `localStorage`, sin mirar si la cuenta es nueva.
  - `templates/reports/dashboard.html:697`: el tour.

### 5. Una cuenta nueva solo tiene "Varios" y nada le dice cómo crear otra categoría

- **Persona y tarea:** P1, tarea 3.
- **Pasos:**
  1. Entrar como `nuevo` e ir a Registrar Gasto.
  2. En Categoría, escribir "super".
- **Qué pasa:** la única opción es "Sin clasificar → Varios". Al buscar, la lista queda vacía: no dice "sin resultados" ni ofrece crear la categoría, y el formulario no tiene ningún link a Categorías. Lucas carga su supermercado en "Varios", así que en el inicio todo su gasto aparece como "Sin clasificar".
- **Qué se esperaba:** un mensaje cuando no hay resultados y una forma visible de crear una categoría desde ahí.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/05-categoria-sin-resultados.png)
- **Dónde está en el código:** el selector de categorías de `templates/expenses/expense_form.html` (buscador "Buscar categoría…"). Contexto: DT-085, que dejó "Varios" como única categoría de sistema.

### 6. En el celular, el contenido queda pegado a los bordes

- **Persona y tarea:** P1 y P5, todas las tareas.
- **Pasos:** abrir Inicio, Gastos, Ingresos, Ahorro, Gastos fijos, Ingresos fijos, Categorías o Compartidos a 360 o 390 px.
- **Qué pasa:** el título y los botones arrancan en x = 0 y el botón "Ingreso" toca el borde derecho. Las tarjetas también van de borde a borde. Perfil y Novedades sí tienen margen (12 px).
- **Qué se esperaba:** el mismo margen lateral en todas las pantallas.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/06-sin-margen-y-contraste.png)
- **Dónde está en el código:** `templates/base.html:43`. `<main>` tiene padding horizontal solo desde `md` (`px-md-4`).

### 7. Dos botones de menú en la barra superior

- **Persona y tarea:** P1, tarea 4 (buscar dónde ver lo gastado).
- **Pasos:** en el celular, mirar la barra azul.
- **Qué pasa:** hay dos íconos de hamburguesa. El primero abre el menú completo. El segundo, casi invisible (borde claro sobre azul), despliega solo "+ Nuevo" y un ícono de usuario sin texto ni `aria-label`. Lucas tocó primero el segundo y no encontró las secciones.
- **Qué se esperaba:** un solo menú en el celular.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/07-dos-menus.png)
- **Dónde está en el código:** `templates/base.html`. Conviven el botón "Abrir menú" (`#mobileSidebar`) y el `navbar-toggler` "Abrir navegación" (`#navbarNav`).

### 8. Textos con poco contraste

- **Persona y tarea:** P1, tarea 4; P5, tarea 3.
- **Qué pasa (medido con `getComputedStyle`):**
  - Balance negativo: `text-warning` (#ffc107) sobre blanco, 1,63:1.
  - Ahorro acumulado: `text-info` (#0dcaf0) sobre blanco.
  - Etiquetas de categoría con texto blanco: sobre #0dcaf0, 1,96:1; sobre #fd7e14, 2,57:1; sobre #28a745, 3,13:1. Las etiquetas miden 12 px, así que el mínimo es 4,5:1.
- **Evidencia:** las capturas 01, 03 y 06.
- **Dónde está en el código:**
  - `templates/reports/dashboard.html:152` y `:293`.
  - El color del texto de las etiquetas de categoría en las tablas de gastos.

### 9. "vs Noviembre" compara meses de distinto largo

- **Persona y tarea:** P5, tarea 3.
- **Qué pasa:** el 6 de diciembre, la tarjeta Gastos muestra "↓ -71,3 % vs Noviembre". Compara 6 días contra noviembre entero: parece que se gastó mucho menos, pero el mes recién empieza.
- **Qué se esperaba:** comparar contra los mismos días del mes anterior, o aclarar que noviembre está completo.
- **Evidencia:** captura 01.
- **Dónde está en el código:** `apps/reports/views.py:152-218`. `prev_start/prev_end` toman el período anterior completo.

### 10. En Gastos, los filtros tapan lo recién cargado

- **Persona y tarea:** P1, tarea 3, después de guardar.
- **Qué pasa:** al guardar, se vuelve a Gastos. La carga rápida y los cinco filtros (Buscar, Mes, Año, Grupo, Método) ocupan toda la pantalla, y la fila del gasto recién cargado arranca en y = 1013, con una pantalla de 780 de alto. Solo el toast confirma que se guardó.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/10-gastos-filtros-primera-pantalla.png)
- **Dónde está en el código:** los filtros de `templates/expenses/expense_list.html`, siempre desplegados en el celular.

### 11. "¡Bienvenido de vuelta, nuevo!" en el primer ingreso

- **Persona y tarea:** P1, tarea 2.
- **Qué pasa:** el toast dice "de vuelta" a alguien que entra por primera vez y lo llama por su usuario ("nuevo"), no por su nombre (Lucas).
- **Dónde está en el código:** `apps/users/views.py:80`.

### 12. El encabezado de la landing se parte

- **Persona y tarea:** P1, tarea 1.
- **Qué pasa:** a 320, 360 y 390 px, "Iniciar sesión" y "Crear cuenta" ocupan dos líneas cada uno (52 px de alto) y el logo también se parte.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/12-landing-encabezado.png)
- **Dónde está en el código:** la barra de `templates/core/landing.html`.

### 13. La tabla de compartidos a 390 px

- **Persona y tarea:** P5, tarea 2.
- **Qué pasa:**
  - Los montos se parten en dos líneas ("$" arriba, "52.300,00" abajo), tanto en la tarjeta de totales como en la tabla.
  - El lápiz de editar queda cortado contra el borde.
  - El botón flotante "+" tapa el monto de "Delivery viernes" y el link "Reportar / Sugerir" del pie.
- **Evidencia:** ![Captura](2026-12-06-web-lucas-caro/13-compartidos-tabla.png)
- **Dónde está en el código:** `templates/shared_expenses/`. A los montos les falta `text-nowrap`.

### 14. El formulario de compartidos se completa distinto que el de gastos

- **Persona y tarea:** P5, tarea 2.
- **Qué pasa:**
  - En Nuevo gasto, la moneda se elige a la derecha del monto ("ARS") y la categoría con tarjetas y un buscador.
  - En Nuevo gasto compartido, la moneda va a la izquierda ("Peso Argentino") y la categoría es una lista con "(Gasto)" al final de cada opción.
- **Dónde está en el código:** `apps/shared_expenses/forms.py` frente al formulario de `apps/expenses/`.

### 15. La landing no le dice a Caro que puede usar la web

- **Persona y tarea:** P5, tarea 1.
- **Qué pasa:** en la primera pantalla de la landing, el único dispositivo que se menciona es el botón "Descargar en Google Play". Que también funciona desde el navegador recién aparece casi al final ("En la web y en Android"), y en ningún lado dice iPhone.
- **Dónde está en el código:** el hero de `templates/core/landing.html`.

## Lo que funciona bien

- No hay scroll horizontal de página en ninguna pantalla (R3) a 320, 360 ni 390.
- El banner de Google Play no aparece en iPhone y sí en Android.
- Cargar un gasto (formulario) y un gasto compartido es directo. Los toasts confirman con descripción y monto en formato argentino.
- El estado vacío del inicio explica qué hacer y tiene botones claros ("Registrar Gasto / Registrar Ingreso").
- Las imágenes de la landing cargan bien con carga diferida.
- Los campos del formulario tienen 16 px o más, así que Safari no hace zoom al tocarlos.

## Recomendación de orden

1. **Hallazgos 1 y 2 (montos del inicio).** Muestran números equivocados o contradictorios en la pantalla principal, y afectan a cualquiera que tenga una meta en USD o deposite en metas. Son cambios de backend acotados y se pueden testear.
2. **Hallazgo 3 (monto cortado en las listas).** Afecta a todos los que usan la web en el celular, en las cuatro listas.
3. **Hallazgos 6 y 7 (margen y doble menú).** Un cambio en `base.html` arregla todas las pantallas a la vez.
4. **Hallazgos 4, 5 y 11 (primer ingreso).** Es lo primero que ve quien llega desde la difusión en comunidades. Conviene arreglarlo antes de publicar.
5. **Hallazgos 8, 9 y 10.**
6. **Hallazgos 12 a 15:** detalles, se pueden agrupar en un PATCH.

## Fuera de alcance

- En Compartidos no se ve quién le debe a quién (ya está registrado como DT-122).
- La base de ejemplo no puede fechar depósitos de ahorro en meses anteriores (`auto_now_add`). Para que el inicio se vea realista, el seed debería ajustar esas fechas con `update()`.
