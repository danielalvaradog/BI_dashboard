# Viajes de UBER en New York - Dashboard ECCI

Dashboard interactivo construido con Python y Dash que visualiza datos de viajes de Uber en la ciudad de Nueva York durante julio de 2014.

---

## Tabla de contenidos

1. [Requisitos e instalacion](#requisitos-e-instalacion)
2. [Como ejecutar](#como-ejecutar)
3. [Estructura del proyecto](#estructura-del-proyecto)
4. [Conjunto de datos](#conjunto-de-datos)
5. [Explicacion detallada del codigo](#explicacion-detallada-del-codigo)
   - [Importaciones y constantes](#1-importaciones-y-constantes)
   - [Carga y transformacion de datos](#2-carga-y-transformacion-de-datos)
   - [Variables globales y paleta de colores](#3-variables-globales-y-paleta-de-colores)
   - [Inicializacion de la aplicacion](#4-inicializacion-de-la-aplicacion)
   - [Barra de titulo](#5-barra-de-titulo)
   - [Panel de filtros](#6-panel-de-filtros)
   - [Tarjetas de indicadores (Scorecards)](#7-tarjetas-de-indicadores-scorecards)
   - [Graficos](#8-graficos)
   - [Layout principal](#9-layout-principal)
   - [Callback principal](#10-callback-principal)
   - [Punto de entrada](#11-punto-de-entrada)

---

## Requisitos e instalacion

El proyecto requiere **Python 3.10 o superior** y las siguientes dependencias:

| Paquete                      | Version  | Descripcion                                      |
|------------------------------|----------|--------------------------------------------------|
| `dash`                       | 2.18.2   | Framework principal para construir el dashboard   |
| `dash-bootstrap-components`  | 1.6.0    | Componentes de Bootstrap para Dash                |
| `pandas`                     | 2.2.3    | Manipulacion y analisis de datos tabulares         |
| `plotly`                     | 5.24.1   | Libreria de graficos interactivos                  |

Para instalar todas las dependencias:

```bash
pip install -r requirements.txt
```

## Como ejecutar

Desde la carpeta del proyecto:

```bash
python3 app.py
```

El servidor arrancara en [http://127.0.0.1:8050](http://127.0.0.1:8050). Abrir esa URL en el navegador para visualizar el dashboard. Para detener el servidor, presionar `Ctrl + C` en la terminal.

---

## Estructura del proyecto

```
BI/
├── app.py                      # Aplicacion principal del dashboard
├── requirements.txt            # Dependencias de Python con versiones fijadas
├── uber-raw-data-jul14.csv     # Conjunto de datos de viajes de Uber (julio 2014)
├── assets/
│   ├── logo1.png               # Logo izquierdo (placeholder - reemplazar con imagen real)
│   └── logo2.png               # Logo derecho (placeholder - reemplazar con imagen real)
└── README.md                   # Este archivo
```

La carpeta `assets/` es una convencion de Dash: cualquier archivo colocado ahi se sirve automaticamente como recurso estatico y es accesible desde la ruta `/assets/`.

---

## Conjunto de datos

El archivo `uber-raw-data-jul14.csv` contiene aproximadamente **796,121 registros** de viajes de Uber realizados durante julio de 2014 en Nueva York. Cada fila representa un viaje individual.

| Columna     | Tipo     | Descripcion                                                       |
|-------------|----------|-------------------------------------------------------------------|
| `Date/Time` | string   | Fecha y hora del viaje en formato `M/D/YYYY H:MM:SS`             |
| `Lat`       | float    | Latitud del punto de recogida del pasajero                        |
| `Lon`       | float    | Longitud del punto de recogida del pasajero                       |
| `Base`      | string   | Codigo de la base de Uber que despacho el viaje (ej. `B02512`)    |

Existen 5 bases unicas en el dataset: `B02512`, `B02598`, `B02617`, `B02682` y `B02764`.

---

## Explicacion detallada del codigo

A continuacion se explica cada seccion del archivo `app.py` en orden.

### 1. Importaciones y constantes

```python
from __future__ import annotations

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html
import dash_bootstrap_components as dbc
```

- `pandas`: se utiliza para leer el CSV, transformar columnas y filtrar datos en tiempo real.
- `plotly.express`: proporciona funciones de alto nivel para crear graficos interactivos (mapas de densidad, barras, areas).
- `dash`: framework web que conecta los componentes HTML con los graficos de Plotly mediante callbacks reactivos.
- `dash_bootstrap_components` (dbc): extiende Dash con componentes visuales de Bootstrap (barras de navegacion, filas, columnas, tarjetas) para lograr un layout responsivo.

```python
DAY_ORDER = ["Lunes", "Martes", "Miercoles", "Jueves", "Viernes", "Sabado", "Domingo"]
DAY_MAP = {0: "Lunes", 1: "Martes", ..., 6: "Domingo"}
```

- `DAY_ORDER`: lista que define el orden correcto de los dias de la semana (lunes a domingo). Se usa para ordenar el eje X del grafico de barras y para las opciones del filtro.
- `DAY_MAP`: diccionario que traduce el numero de dia de la semana de Python (`0` = lunes, `6` = domingo) a su nombre en espanol.

### 2. Carga y transformacion de datos

```python
def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA_PATH)
    fecha_hora = pd.to_datetime(df["Date/Time"], format="%m/%d/%Y %H:%M:%S", errors="coerce")
    df = df.assign(
        **{
            "Date/Time": fecha_hora,
            "Fecha": fecha_hora.dt.date,
            "Dia": fecha_hora.dt.weekday.map(DAY_MAP),
            "Hora": fecha_hora.dt.hour,
        }
    )
    return df.dropna(subset=["Date/Time", "Lat", "Lon", "Base"])
```

Esta funcion realiza los siguientes pasos:

1. **Lectura del CSV**: carga el archivo completo en un DataFrame de pandas.
2. **Conversion de fecha/hora**: convierte la columna `Date/Time` de texto a tipo `datetime` de pandas, usando el formato especifico del dataset. El parametro `errors="coerce"` convierte valores invalidos en `NaT` en vez de lanzar un error.
3. **Creacion de columnas derivadas** mediante `df.assign()`:
   - `Fecha`: solo la parte de la fecha (sin hora), utilizada por el filtro de rango de fechas.
   - `Dia`: nombre del dia de la semana en espanol (ej. "Lunes"), obtenido mapeando el numero de dia con `DAY_MAP`.
   - `Hora`: numero entero de 0 a 23 representando la hora del viaje.
4. **Limpieza**: elimina filas que tengan valores nulos en cualquiera de las columnas esenciales.

Se usa `df.assign()` en lugar de asignacion directa (`df["col"] = ...`) para evitar advertencias de "chained assignment" en versiones recientes de pandas.

### 3. Variables globales y paleta de colores

```python
df = load_data()
min_date = pd.to_datetime(df["Fecha"].min())
max_date = pd.to_datetime(df["Fecha"].max())
base_options = sorted(df["Base"].unique().tolist())

ACCENT = "#2F6FD6"
BG_FILTERS = "#F3F4F6"
BG_GRAPHS = "#eeeeee"
BG_CARD = "#ffffff"
```

- `df`: el DataFrame global que contiene todos los datos ya procesados. Se carga una sola vez al iniciar la aplicacion.
- `min_date` / `max_date`: fechas minima y maxima del dataset, usadas para configurar los limites del selector de fechas.
- `base_options`: lista ordenada de los codigos de base unicos, usada para poblar el dropdown del filtro "Base".
- Las constantes de color definen la paleta visual del dashboard:
  - `ACCENT` (azul `#2F6FD6`): color de acento para las barras, el area del grafico de horas y el borde izquierdo de las tarjetas.
  - `BG_FILTERS` (gris claro `#F3F4F6`): fondo del panel de filtros y de la barra de titulo.
  - `BG_GRAPHS` (gris `#eeeeee`): fondo general de la pagina detras de los graficos.
  - `BG_CARD` (blanco `#ffffff`): fondo de cada tarjeta y grafico individual.

### 4. Inicializacion de la aplicacion

```python
app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Dashboard Uber NYC"
```

- Se crea la instancia de Dash con el tema de Bootstrap como hoja de estilos externa. Esto proporciona un sistema de grillas responsivo (filas/columnas de 12 columnas) y estilos base.
- `app.title` define el titulo que aparece en la pestana del navegador.

### 5. Barra de titulo

```python
title_bar = dbc.Navbar(...)
```

La barra de navegacion superior contiene:

- **Titulo del dashboard**: "Viajes de UBER en New York - Dashboard ECCI", mostrado en negrita con color oscuro (`#333`).
- **Dos logos**: imagenes cargadas desde `assets/logo1.png` y `assets/logo2.png`, alineadas a la derecha de la barra con `display: flex`. Cada logo tiene una altura fija de 44 pixeles.
- **Estilo**: fondo gris claro (`#F3F4F6`) para dar contraste a los logos.

Los logos son actualmente imagenes placeholder. Para reemplazarlos, basta con sobrescribir los archivos en la carpeta `assets/` manteniendo los mismos nombres.

### 6. Panel de filtros

El panel izquierdo del dashboard contiene cuatro filtros interactivos:

#### Rango de fechas (`dcc.DatePickerRange`)
- Permite seleccionar una fecha de inicio y una fecha de fin.
- Los limites estan fijados al rango real de los datos (1 de julio al 31 de julio de 2014).
- El formato de visualizacion es `DD/MM/YYYY` (convencion latinoamericana).
- Por defecto, selecciona todo el rango disponible.

#### Base (`dcc.Dropdown`, multi-seleccion)
- Muestra un dropdown con las 5 bases disponibles.
- Permite seleccionar una o varias bases simultaneamente.
- Por defecto, todas las bases estan seleccionadas.

#### Dia de la semana (`dcc.Dropdown`, multi-seleccion)
- Muestra los 7 dias de la semana en espanol (Lunes a Domingo).
- Permite seleccionar uno o varios dias.
- Por defecto, todos los dias estan seleccionados.

#### Hora del dia (`dcc.RangeSlider`)
- Control deslizante con dos puntos que define un rango de horas (de 0 a 23).
- Las marcas se muestran cada 3 horas (`00`, `03`, `06`, ..., `21`) con un tamano de fuente reducido para evitar solapamiento.
- Un tooltip emergente muestra la hora exacta al arrastrar cada punto.
- Por defecto, cubre las 24 horas.

Todo el panel tiene fondo gris claro (`#F3F4F6`), bordes redondeados y padding interno.

### 7. Tarjetas de indicadores (Scorecards)

```python
scorecard_style = {
    "backgroundColor": BG_CARD,
    "borderLeft": f"5px solid {ACCENT}",
    "borderRadius": "6px",
    "padding": "16px 20px",
    "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
}
```

Se definen tres tarjetas dispuestas en una fila de tres columnas iguales:

| Tarjeta               | ID del valor     | Descripcion                                              |
|-----------------------|------------------|----------------------------------------------------------|
| Total de viajes       | `card-total`     | Cantidad total de viajes que cumplen los filtros activos  |
| Dia con mas viajes    | `card-dia`       | Nombre del dia de la semana con mayor cantidad de viajes  |
| Hora pico             | `card-hora`      | Hora del dia con mayor cantidad de viajes (formato HH:00)|

Cada tarjeta tiene:
- Fondo blanco (`#ffffff`).
- Un borde izquierdo de 5 pixeles en el color de acento azul (`#2F6FD6`) como indicador visual.
- Una sombra sutil para darle profundidad.
- Un titulo descriptivo en gris y el valor en formato grande (H4).

Los valores (`card-total`, `card-dia`, `card-hora`) se actualizan dinamicamente a traves del callback cada vez que cambia un filtro.

### 8. Graficos

Se definen tres graficos dentro de una fila Bootstrap:

#### Mapa de calor (`grafico-mapa`)
- Ocupa el ancho completo de la fila (12 columnas).
- Altura de 580 pixeles para que sea el elemento visual dominante.
- Utiliza `plotly.express.density_mapbox` para representar la densidad de puntos de recogida sobre un mapa de OpenStreetMap (no requiere token de API).
- La escala de colores es un gradiente azul personalizado con opacidad progresiva, desde transparente (baja densidad) hasta azul oscuro semi-transparente (alta densidad), lo que permite ver el mapa de fondo incluso en las zonas mas densas.

#### Grafico de barras - Dias de la semana (`grafico-dia`)
- Ocupa 6 columnas (mitad izquierda de la segunda fila).
- Altura de 300 pixeles.
- Muestra la cantidad de viajes por dia de la semana, ordenados de Lunes a Domingo.
- Las barras estan coloreadas con el color de acento azul (`#2F6FD6`).

#### Grafico de area - Horas del dia (`grafico-hora`)
- Ocupa 6 columnas (mitad derecha de la segunda fila).
- Altura de 300 pixeles.
- Muestra la distribucion de viajes a lo largo de las 24 horas del dia (de 00:00 a 23:00).
- La linea es azul solido y el area de relleno es azul con 25% de opacidad.
- El eje X muestra cada hora individualmente (`dtick=1`).

Cada grafico esta envuelto en un contenedor (`chart_wrapper_style`) con fondo blanco, bordes redondeados y sombra sutil para separarlo visualmente del fondo gris de la pagina.

### 9. Layout principal

```python
app.layout = dbc.Container(
    [
        title_bar,
        dbc.Row(
            [
                dbc.Col(filters_panel, md=3),
                dbc.Col([scorecards, charts], md=9),
            ],
            className="g-3",
        ),
    ],
    fluid=True,
    style={"backgroundColor": BG_GRAPHS, "minHeight": "100vh", "paddingBottom": "24px"},
)
```

El layout esta organizado asi:

- **Contenedor principal**: ocupa el 100% del ancho de la pantalla (`fluid=True`) con fondo gris (`#eeeeee`) y altura minima de 100% del viewport.
- **Barra de titulo**: en la parte superior, ancho completo.
- **Fila principal** dividida en dos columnas:
  - **Columna izquierda (3/12 = 25%)**: panel de filtros.
  - **Columna derecha (9/12 = 75%)**: tarjetas de indicadores arriba, seguidas de los tres graficos.
- `className="g-3"` aplica un espaciado (gutter) uniforme de Bootstrap entre las columnas.

### 10. Callback principal

```python
@app.callback(
    Output("grafico-mapa", "figure"),
    Output("grafico-dia", "figure"),
    Output("grafico-hora", "figure"),
    Output("card-total", "children"),
    Output("card-dia", "children"),
    Output("card-hora", "children"),
    Input("filtro-fecha", "start_date"),
    Input("filtro-fecha", "end_date"),
    Input("filtro-base", "value"),
    Input("filtro-dia", "value"),
    Input("filtro-hora", "value"),
)
def update_dashboard(start_date, end_date, bases, dias, horas):
    ...
```

Este es el nucleo reactivo de la aplicacion. Dash ejecuta esta funcion automaticamente cada vez que el usuario cambia cualquiera de los 5 inputs (los 4 filtros, donde el selector de fechas aporta 2 valores).

#### Flujo de la funcion:

1. **Copia del DataFrame**: se trabaja sobre una copia (`dff = df.copy()`) para no modificar los datos originales.

2. **Aplicacion secuencial de filtros**:
   - **Fecha**: filtra filas cuya `Fecha` este dentro del rango seleccionado.
   - **Base**: conserva solo filas cuya `Base` este en la lista seleccionada. Si no se selecciono ninguna base, el DataFrame queda vacio.
   - **Dia**: conserva solo filas cuyo `Dia` este en la lista seleccionada. Misma logica de vaciado si no hay seleccion.
   - **Hora**: conserva filas cuya `Hora` este entre el minimo y maximo del slider.

3. **Caso vacio**: si despues de filtrar no quedan datos, se generan graficos con valores en cero y un mensaje indicando "Sin datos para los filtros seleccionados".

4. **Generacion de graficos** (caso con datos):
   - El mapa se genera con `px.density_mapbox` y una escala de color azul personalizada.
   - El grafico de barras agrupa por dia, reindexando con `DAY_ORDER` para mantener el orden Lunes-Domingo y rellenando con cero los dias sin datos.
   - El grafico de area agrupa por hora, reindexando de 0 a 23 para asegurar que todas las horas aparezcan.

5. **Calculo de indicadores**:
   - `total_viajes`: cantidad de filas filtradas, formateado con puntos como separador de miles (convencion hispanohablante).
   - `top_day`: nombre del dia con mayor cantidad de viajes.
   - `top_hour`: hora con mayor cantidad de viajes, formateada como `HH:00`.

6. **Retorno**: la funcion devuelve 6 valores en el mismo orden que los `Output` declarados: las 3 figuras y los 3 textos de las tarjetas.

### 11. Punto de entrada

```python
if __name__ == "__main__":
    app.run(debug=False)
```

Arranca el servidor de desarrollo de Flask (integrado en Dash) en el puerto 8050. `debug=False` esta configurado por compatibilidad con Python 3.14; si se utiliza Python 3.12 o inferior, se puede cambiar a `debug=True` para habilitar la recarga automatica al modificar el codigo.

---

## Notas adicionales

- **Logos**: para reemplazar los logos placeholder, simplemente colocar los archivos deseados en `assets/logo1.png` y `assets/logo2.png`. Dash los servira automaticamente.
- **Recarga automatica**: dado que `debug=False`, el servidor no se recarga al guardar cambios en el codigo. Es necesario detener (`Ctrl + C`) y reiniciar (`python3 app.py`) manualmente, o utilizar una herramienta externa como `watchdog`:
  ```bash
  pip install watchdog
  watchmedo auto-restart --patterns="*.py" --recursive -- python3 app.py
  ```
- **Rendimiento**: el dataset tiene ~796K filas. Cada cambio de filtro recalcula los graficos sobre una copia completa. Para datasets significativamente mas grandes, considerar tecnicas de pre-agregacion o muestreo.
