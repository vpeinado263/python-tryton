# python-tryton
Prácticas y desarrollo de módulos Tryton con Python.

> Sitio publicado: [historia-clinica-gnu-health.vercel.app](https://historia-clinica-gnu-health.vercel.app) · [Código del sitio](sitio/index.html) · [Informe completo en PDF](sitio/pdf/historia-clinica-gnu-health.pdf)

![Diagrama de flujo: antes cada dato estaba en otra pantalla; ahora se busca al paciente, tres piezas nuevas arman una ficha única con alerta de alergia y pestañas, y el resultado es menos clics y menos pantallas.](herramientas/assets/img/diagrama-flujo.png)

## Documentación

- [Resumen del proyecto para reclutadores](RESUMEN_PROYECTO.txt): qué se construyó, herramientas utilizadas, decisiones técnicas, métricas y preguntas frecuentes de entrevistas.

## Python, PostgreSQL y GNU Health

Repositorio de prácticas del curso Desarrollo de Software Aplicado a Sistemas de Gestión Hospitalaria y Tecnologías Biomédicas. Reúne ejercicios de programación con Python y Tryton, consultas SQL e investigación de la estructura de un sistema de información hospitalaria real.

Prácticas 1 y 2 — PostgreSQL con una base simulada

Se trabajó con PostgreSQL 16 en Docker y DBeaver, utilizando la base ficticia hospital_practice.

Actividad 1 — Primeras consultas: consultas SELECT, selección de columnas, filtros, ordenamiento y limitación de resultados.

Actividad 2 — Indicadores hospitalarios: consultas con relaciones entre tablas (JOIN), funciones de agregación (COUNT), agrupamientos (GROUP BY) y filtros de grupos (HAVING) para obtener indicadores.

Ambas actividades incluyen archivos SQL y sus respectivos informes PDF en evidencia_entrega.

Prácticas 3 y 4 — Exploración y aplicación en GNU Health

Se utiliza una máquina virtual con GNU Health y PostgreSQL para estudiar el esquema real de la base de datos y las relaciones entre sus entidades.

Actividad 3 — Exploración del esquema real: identificación del entorno, inspección de tablas y columnas, análisis de claves primarias y foráneas y exploración de relaciones entre pacientes, citas, profesionales y evaluaciones. Incluye consultas de solo lectura, evidencias e informe PDF.

Actividad 4 — Trabajo final GNU Health: espacio destinado a integrar los conocimientos de SQL y aplicarlos a un caso concreto sobre la base real de GNU Health, documentando las consultas, su propósito y sus resultados.

Prácticas de Python y Tryton

Las carpetas dia-1, dia-2 y dia-3 reúnen ejercicios progresivos de Python, clases y métodos, y la construcción de un módulo de práctica para Tryton, incluyendo modelos, vistas XML y configuración del módulo.

Objetivo general: desarrollar habilidades de programación, consultas SQL y análisis de estructuras de datos aplicadas a sistemas de gestión hospitalaria, avanzando desde una base simulada hacia el entorno real de GNU Health.

## Historia Clínica orientada a problemas sobre GNU Health

Proyecto del Nivel 2 - Equipo 3 - Hospital Universitario. Extiende GNU Health con una historia clínica única, sin modificar el código oficial.

### El problema y la solución

En GNU Health la información clínica de un paciente está repartida en muchos módulos: consultas, diagnósticos, recetas, estudios, vacunas. Para entender un caso, el profesional recorre varias pantallas.

Se desarrolló, sin tocar el código oficial, una Historia Clínica orientada a problemas: se busca al paciente por DNI o número de historia clínica y se ve todo en una sola ficha, con los problemas relevantes marcados y una alerta de alergia crítica. Está instalada en el servidor de la institución, con pacientes de prueba.

El resultado esperado es menos pantallas y menos clics, la información clave en un solo lugar, el problema clínico como eje de la historia y la alergia siempre visible.

### Módulos

| Módulo | Ruta | Función |
| --- | --- | --- |
| `z_health_hcop` | `gnu-health/historia-clinica/z_health_hcop` | Agrega la casilla HCOP a las condiciones del paciente para marcar los problemas clínicos relevantes. |
| `z_health_patient_id` | `gnu-health/historia-clinica/z_health_patient_id` | Agrega la pestaña Identificación en la ficha del paciente. |
| `z_health_historia_clinica` | `gnu-health/historia-clinica/z_health_historia_clinica` | Buscador, lista de resultados y ficha única de solo lectura con alerta de alergia, identidad y pestañas de antecedentes, consultas, recetas, laboratorio, imágenes y vacunación. |

### Instalación de los módulos

1. Copiar las tres carpetas `z_health_*` a `local/modules` del servidor GNU Health.
2. Enlazarlas dentro de `trytond/modules`.
3. Actualizar cada módulo con: `trytond-admin -c <archivo de configuración> -d <base> --update=<módulo>`.
4. Reiniciar el servidor.

Probado en GNU Health 5.0 (Tryton 7.0.33, PostgreSQL 15). No se debe modificar el código oficial.

### Límites

- No es una demostración en vivo: las pantallas son capturas de una imagen de laboratorio de GNU Health 5.0 (Tryton 7.0.33, PostgreSQL 15).
- Todos los pacientes y datos son ficticios.
- Los módulos se agregan sin modificar el código oficial y se pueden quitar.
- Proyecto de investigación y aprendizaje, no validado para uso clínico.

## Sitio web estático

El sitio presenta el proyecto, los módulos, las capturas y el trabajo futuro. Está construido con HTML y CSS propios: no usa JavaScript, CDN, fuentes externas ni dependencias de terceros.

### Generar el sitio

Desde la raíz del repositorio:

```bash
python3 herramientas/generar_sitio.py
```

El generador usa solamente la biblioteca estándar de Python 3. Lee `herramientas/contenido.json`, copia las imágenes de `herramientas/assets/`, copia el PDF y escribe el sitio en `sitio/`:

```text
sitio/
├── index.html
├── estilos.css
├── favicon.svg
├── favicon.png
├── apple-touch-icon.png
├── vercel.json
├── img/
│   ├── diagrama-flujo.png
│   ├── mapa-mental.png
│   └── capturas/
└── pdf/
    └── historia-clinica-gnu-health.pdf
```

Para abrirlo localmente alcanza con abrir `sitio/index.html` en el navegador. También se puede publicar la carpeta `sitio/` en cualquier servidor estático.

`sitio/` es salida generada: para cambiar textos, pies de foto o rutas de imágenes, editar `herramientas/contenido.json` y volver a ejecutar el generador.

### Despliegue en Vercel

El sitio está publicado en **<https://historia-clinica-gnu-health.vercel.app>**.

Configuración del proyecto en Vercel:

- **Root Directory:** `sitio`
- **Framework Preset:** Other
- **Build Command:** sin build (`null` en `sitio/vercel.json`)
- **Output Directory:** `.`
- **Production Branch:** `main`

El archivo `sitio/vercel.json` mantiene la configuración estática. El proyecto está conectado al repositorio de GitHub, por lo que cada push a `main` genera una nueva publicación.

Para volver a publicar, alcanza con hacer push a `main` o usar **Redeploy** desde el dashboard de Vercel. La CLI no es necesaria para compilar ni para servir el sitio.

### Contenido y recursos

- `herramientas/contenido.json` es la fuente de verdad de los textos, pies de foto y rutas de imágenes.
- `herramientas/assets/` contiene las imágenes que el generador copia al sitio.
- El PDF se toma de `gnu-health/historia-clinica/docs/historia-clinica-gnu-health.pdf.pdf` y se publica como `sitio/pdf/historia-clinica-gnu-health.pdf`.
- Las capturas y el mapa mental se obtuvieron del informe PDF. El diagrama de flujo y la maqueta de la barra reducida son ilustraciones preparadas para el sitio a partir de los textos del JSON.
- El favicon (`favicon.svg`, `favicon.png` y `apple-touch-icon.png`) lo dibuja el generador con la biblioteca estándar: un cuadrado redondeado con los colores del sitio y una cruz blanca.

Opciones del generador:

```bash
python3 herramientas/generar_sitio.py --help
python3 herramientas/generar_sitio.py --salida docs
```

Las opciones disponibles son `--contenido`, `--assets`, `--pdf-origen` y `--salida`. Por defecto, la salida es `sitio/`. Si falta una imagen o el PDF, el generador se detiene e indica la ruta faltante.

### Estructura del sitio

- **Resumen:** problema, mejora y beneficio del proyecto.
- **Diagramas:** diagrama de flujo y mapa mental de preguntas frecuentes.
- **Módulos:** los tres módulos propios con su ruta en el repositorio.
- **Capturas:** recorrido visual por la búsqueda, la ficha, los antecedentes, las consultas, las recetas, el laboratorio, las imágenes y la vacunación.
- **Trabajo futuro:** maqueta de la barra reducida y mejoras propuestas.
- **Instalación y límites:** pasos de instalación y alcance del proyecto.

### Licencia y datos

Los módulos extienden GNU Health, que se distribuye bajo GPL-3. El archivo `LICENSE` se agrega aparte en el repositorio. Todos los pacientes y datos que se muestran son ficticios.
