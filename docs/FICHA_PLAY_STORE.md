# Ficha de Google Play — textos y experimentos

Textos para la ficha principal (es-419) de `app.controlgastos`. Se cargan a mano en
Play Console → Crecimiento → Presencia en la tienda → Ficha principal. Si cambian en
Play Console, actualizar este archivo.

Límites de Play: nombre 30 caracteres, descripción breve 80, descripción completa 4000.
Play no permite en ningún campo: precios o promociones ("gratis por tiempo limitado"),
rankings ("la mejor app", "#1"), emojis en el nombre ni pedidos de calificación.

---

## Nombre de la app (30)

```
Control de Gastos: Presupuesto
```

Alternativa: `Control de Gastos y Ahorro`. Los experimentos de ficha no prueban el
nombre: para compararlos hay que cambiarlo a mano y mirar las instalaciones antes y
después.

El nombre pesa mucho en la búsqueda de Play: "presupuesto" y "ahorro" son de las
palabras que más se buscan en finanzas personales, junto con "gastos".

## Descripción breve (80)

```
Anotá tus gastos en segundos, controlá tu presupuesto y ahorrá más cada mes.
```

Alternativa para experimento:

```
Tus gastos, ingresos y ahorros en un solo lugar. Simple, en pesos y en dólares.
```

## Descripción completa (4000)

```
Control de Gastos te ayuda a saber en qué se va tu plata, sin planillas ni cuentas a mano. Cargás un gasto en segundos y la app te muestra cómo venís en el mes.

TODO TU MES DE UN VISTAZO
• Un inicio con lo que gastaste, lo que ingresó y lo que te queda
• Gráficos por categoría para ver en qué gastás más
• Un resumen del mes que cerró, comparado con tus meses anteriores
• Tu mes empieza el día que cobrás: configurás el día de inicio de tu período

GASTOS E INGRESOS
• Carga rápida: monto, categoría y listo
• Pesos y dólares, con la cotización del día
• Categorías y subcategorías con íconos y colores a tu gusto
• Reglas para que la app sugiera la categoría según la descripción

PRESUPUESTO Y ALERTAS
• Poné un límite mensual por categoría
• Te avisamos cuando te acercás o lo superás

AHORRO
• Metas de ahorro con el progreso a la vista
• Registrá cada aporte y mirá cuánto te falta

GASTOS FIJOS
• Alquiler, servicios, suscripciones: cargalos una vez como recurrentes
• Nunca más te olvidás de un vencimiento

GASTOS COMPARTIDOS
• Registrá gastos con tu pareja, familia o compañeros de casa
• Sabé quién pagó qué y cómo quedan las cuentas

RECORDATORIOS
• Recordatorio diario opcional: si a la noche todavía no cargaste nada, te avisamos
• Resumen semanal y al empezar cada mes

EN EL CELULAR Y EN LA WEB
• Tus datos se sincronizan con controldegastos.ar
• Desde la web podés exportar tus gastos e ingresos a Excel
• Modo oscuro

TUS DATOS SON TUYOS
• Sin publicidad
• Podés descargar todos tus datos o eliminar tu cuenta cuando quieras, desde controldegastos.ar

Control de Gastos es un proyecto independiente hecho en Argentina. Si tenés una idea o encontrás un problema, escribinos desde la app, en "Reportar un problema".
```

Verificada contra el código el 2026-12-06. Si se quita o cambia una función de la
lista, actualizar el texto acá y en Play Console.

---

## Capturas de pantalla

Play muestra las primeras 3 sin que la persona toque nada: tienen que contar lo
principal. Formato vertical, con el lado largo como máximo el doble del corto, entre 4 y 8 capturas, con una frase
corta arriba de cada una (se arma con cualquier editor de imágenes o con un generador
de mockups).

| # | Archivo | Pantalla | Frase arriba |
|---|---|---|---|
| 1 | `01_inicio.png` | Inicio con balance del mes | Sabé en qué se va tu plata |
| 2 | `02_carga_rapida.png` | Carga rápida con categoría sugerida | Cargá un gasto en segundos |
| 3 | `03_grafico.png` | Comprometido y gráfico por categoría | Mirá en qué gastás más |
| 4 | `04_gastos.png` | Lista de gastos del mes | Todos tus gastos, ordenados |
| 5 | `05_metas.png` | Metas de ahorro | Ahorrá con metas claras |
| 6 | `06_gastos_fijos.png` | Gastos fijos con su estado | Tus gastos fijos, siempre al día |
| 7 | `07_notificaciones.png` | Notificaciones: recordatorio y alerta de límite | Te avisamos antes de que se te pase |
| 8 | `08_compartidos.png` | Gastos compartidos | Cuentas claras con quien vivís |

Las capturas actuales están en `docs/play_store/capturas/` (1080x2160, 2:1, el máximo
que acepta Play). Se sacaron el 2026-12-06 en el emulador Pixel 8 contra un servidor
local con una base SQLite aparte y datos inventados: nunca usar datos reales de
usuarios. El límite mensual por categoría no tiene pantalla propia en mobile; se
muestra con la alerta de la captura 7.

---

## Ícono de la ficha

Play Console → Presencia en la tienda → Ficha principal → Ícono de la app (512×512,
PNG de 32 bits, hasta 1 MB). Cambiarlo no requiere publicar una versión, pero pasa
por revisión.

- `docs/play_store/icono_512.png`: el de siempre, generado desde `mobile/assets/icons/app_icon.png`.
- `docs/play_store/icono_navidad_512.png`: el navideño (DT-124). Se sube antes del 15/12
  y se vuelve al de siempre el 7/1. El ícono instalado en el teléfono no cambia.

---

## Experimentos de ficha

Play Console → Crecimiento → Experimentos de ficha de Play Store. Prueban una
variante contra la ficha actual con una parte del tráfico y reportan qué versión
consigue más instalaciones.

Orden sugerido, de a un experimento por vez (si se cambian varias cosas juntas no se
sabe cuál funcionó):

1. **Descripción breve:** la actual contra la alternativa. Es el cambio más barato.
2. **Primeras 3 capturas:** las de siempre contra las nuevas con frase arriba.
3. **Ícono:** solo si hay una alternativa clara.

Configuración recomendada:
- Público: 50% de las visitas a la variante (con poco tráfico, un porcentaje menor
  tarda demasiado en dar resultado).
- Métrica: instalaciones de usuarios retenidos (primer día).
- Duración: dejarlo correr hasta que Play marque un resultado, mínimo 7 días para
  cubrir una semana completa. Con pocas visitas puede tardar varias semanas o
  terminar "sin diferencia clara"; en ese caso conservar la versión que más guste y
  pasar al siguiente experimento.

---

## Seguimiento de instalaciones

Los links a Play llevan `utm_source` y `utm_campaign`. Se ven en Play Console →
Adquisición de usuarios → informes de adquisición.

| Origen | `utm_source` | `utm_campaign` |
|---|---|---|
| Landing de la web | `landing` | `web` |
| Aviso en la web móvil (Android) | `web` | `banner` |
| "Recomendar la app" (mobile) | `app` | `recomendar` |
