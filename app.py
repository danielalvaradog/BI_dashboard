from __future__ import annotations

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html
import dash_bootstrap_components as dbc


DATA_PATH = "uber-raw-data-jul14.csv"
DAY_ORDER = [
    "Lunes",
    "Martes",
    "Miercoles",
    "Jueves",
    "Viernes",
    "Sabado",
    "Domingo",
]
DAY_MAP = {
    0: "Lunes",
    1: "Martes",
    2: "Miercoles",
    3: "Jueves",
    4: "Viernes",
    5: "Sabado",
    6: "Domingo",
}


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


df = load_data()
min_date = pd.to_datetime(df["Fecha"].min())
max_date = pd.to_datetime(df["Fecha"].max())
base_options = sorted(df["Base"].unique().tolist())

ACCENT = "#2F6FD6"
BG_FILTERS = "#F3F4F6"
BG_GRAPHS = "#eeeeee"
BG_CARD = "#ffffff"

app = Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
app.title = "Dashboard Uber NYC"

title_bar = dbc.Navbar(
    dbc.Container(
        [
            dbc.NavbarBrand(
                "Viajes de UBER en New York - Dashboard ECCI",
                className="fw-bold",
                style={"color": "#333"},
            ),
            html.Div(
                [
                    html.Img(src="/assets/logo1.png", style={"height": "44px", "marginRight": "10px"}),
                    html.Img(src="/assets/logo2.png", style={"height": "44px"}),
                ],
                style={"display": "flex", "alignItems": "center"},
            ),
        ],
        fluid=True,
    ),
    style={"backgroundColor": BG_FILTERS},
    dark=False,
    className="mb-3",
)

filters_panel = html.Div(
    [
        html.H5("Filtros", style={"marginBottom": "16px", "fontWeight": "600"}),
        html.Label("Rango de fechas", style={"fontWeight": "500"}),
        dcc.DatePickerRange(
            id="filtro-fecha",
            min_date_allowed=min_date.date(),
            max_date_allowed=max_date.date(),
            start_date=min_date.date(),
            end_date=max_date.date(),
            display_format="DD/MM/YYYY",
            style={"width": "100%", "marginTop": "4px"},
        ),
        html.Label("Base", style={"fontWeight": "500", "marginTop": "18px"}),
        dcc.Dropdown(
            id="filtro-base",
            options=[{"label": b, "value": b} for b in base_options],
            value=base_options,
            multi=True,
            placeholder="Seleccionar base(s)...",
            style={"marginTop": "4px"},
        ),
        html.Label("Dia de la semana", style={"fontWeight": "500", "marginTop": "18px"}),
        dcc.Dropdown(
            id="filtro-dia",
            options=[{"label": d, "value": d} for d in DAY_ORDER],
            value=DAY_ORDER,
            multi=True,
            placeholder="Seleccionar dia(s)...",
            style={"marginTop": "4px"},
        ),
        html.Label("Hora del dia", style={"fontWeight": "500", "marginTop": "18px"}),
        dcc.RangeSlider(
            id="filtro-hora",
            min=0,
            max=23,
            step=1,
            value=[0, 23],
            marks={i: {"label": f"{i:02d}", "style": {"fontSize": "11px"}} for i in range(0, 24, 3)},
            tooltip={"always_visible": False, "placement": "bottom"},
        ),
    ],
    style={
        "backgroundColor": BG_FILTERS,
        "borderRadius": "8px",
        "padding": "20px",
        "height": "100%",
    },
)

scorecard_style = {
    "backgroundColor": BG_CARD,
    "borderLeft": f"5px solid {ACCENT}",
    "borderRadius": "6px",
    "padding": "16px 20px",
    "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
}

scorecards = dbc.Row(
    [
        dbc.Col(
            html.Div([html.Small("Total de viajes", style={"color": "#666"}), html.H4(id="card-total", style={"margin": 0})], style=scorecard_style),
            md=4,
        ),
        dbc.Col(
            html.Div([html.Small("Dia con mas viajes", style={"color": "#666"}), html.H4(id="card-dia", style={"margin": 0})], style=scorecard_style),
            md=4,
        ),
        dbc.Col(
            html.Div([html.Small("Hora pico", style={"color": "#666"}), html.H4(id="card-hora", style={"margin": 0})], style=scorecard_style),
            md=4,
        ),
    ],
    className="g-3 mb-3",
)

chart_wrapper_style = {
    "backgroundColor": BG_CARD,
    "borderRadius": "8px",
    "padding": "10px",
    "boxShadow": "0 1px 3px rgba(0,0,0,0.08)",
}

charts = dbc.Row(
    [
        dbc.Col(html.Div(dcc.Graph(id="grafico-mapa"), style=chart_wrapper_style), md=12, className="mb-3"),
        dbc.Col(html.Div(dcc.Graph(id="grafico-dia"), style=chart_wrapper_style), md=6),
        dbc.Col(html.Div(dcc.Graph(id="grafico-hora"), style=chart_wrapper_style), md=6),
    ]
)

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
    dff = df.copy()

    if start_date and end_date:
        start = pd.to_datetime(start_date).date()
        end = pd.to_datetime(end_date).date()
        dff = dff[(dff["Fecha"] >= start) & (dff["Fecha"] <= end)]

    if bases:
        dff = dff[dff["Base"].isin(bases)]
    else:
        dff = dff.iloc[0:0]

    if dias:
        dff = dff[dff["Dia"].isin(dias)]
    else:
        dff = dff.iloc[0:0]

    if horas and len(horas) == 2:
        dff = dff[(dff["Hora"] >= horas[0]) & (dff["Hora"] <= horas[1])]

    plot_layout = dict(
        paper_bgcolor=BG_CARD,
        plot_bgcolor=BG_CARD,
        font_color="#333",
        title_font_color="#333",
    )

    if dff.empty:
        empty_msg = "Sin datos para los filtros seleccionados"
        fig_map = px.scatter_mapbox(lat=[40.75], lon=[-73.98], zoom=10, height=580)
        fig_map.update_layout(mapbox_style="open-street-map", title=empty_msg, margin={"l": 0, "r": 0, "t": 40, "b": 0}, **plot_layout)
        fig_day = px.bar(x=DAY_ORDER, y=[0] * 7, labels={"x": "Dia", "y": "Viajes"}, title=empty_msg)
        fig_day.update_layout(height=300, **plot_layout)
        fig_hour = px.area(x=list(range(24)), y=[0] * 24, labels={"x": "Hora", "y": "Viajes"}, title=empty_msg)
        fig_hour.update_layout(height=300, **plot_layout)
        return fig_map, fig_day, fig_hour, "0", "N/A", "N/A"

    map_df = dff[["Lat", "Lon"]].copy()
    map_df["Lat"] = map_df["Lat"].round(3)
    map_df["Lon"] = map_df["Lon"].round(3)
    map_df = map_df.groupby(["Lat", "Lon"]).size().reset_index(name="Viajes")

    fig_map = px.density_mapbox(
        map_df,
        lat="Lat",
        lon="Lon",
        z="Viajes",
        radius=8,
        zoom=10,
        center={"lat": 40.75, "lon": -73.98},
        height=580,
        title="Mapa de calor de viajes",
        color_continuous_scale=[
            [0, "rgba(47,111,214,0)"],
            [0.25, "rgba(47,111,214,0.15)"],
            [0.5, "rgba(47,111,214,0.3)"],
            [0.75, "rgba(30,80,180,0.5)"],
            [1, "rgba(15,50,130,0.7)"],
        ],
    )
    fig_map.update_layout(mapbox_style="open-street-map", margin={"l": 0, "r": 0, "t": 40, "b": 0}, **plot_layout)

    day_counts = (
        dff.groupby("Dia")
        .size()
        .reindex(DAY_ORDER, fill_value=0)
        .reset_index(name="Viajes")
    )
    fig_day = px.bar(
        day_counts,
        x="Dia",
        y="Viajes",
        category_orders={"Dia": DAY_ORDER},
        title="Viajes por dia de la semana",
        labels={"Dia": "Dia", "Viajes": "Cantidad de viajes"},
        color_discrete_sequence=[ACCENT],
    )
    fig_day.update_layout(height=300, **plot_layout)

    hour_counts = dff.groupby("Hora").size().reindex(range(24), fill_value=0).reset_index(name="Viajes")
    fig_hour = px.area(
        hour_counts,
        x="Hora",
        y="Viajes",
        title="Viajes por hora del dia",
        labels={"Hora": "Hora", "Viajes": "Cantidad de viajes"},
        color_discrete_sequence=[ACCENT],
    )
    fig_hour.update_traces(fillcolor=f"rgba(47,111,214,0.25)", line_color=ACCENT)
    fig_hour.update_xaxes(tickmode="linear", dtick=1)
    fig_hour.update_layout(height=300, **plot_layout)

    total_viajes = f"{len(dff):,}".replace(",", ".")
    top_day = day_counts.sort_values("Viajes", ascending=False).iloc[0]["Dia"]
    top_hour_value = int(hour_counts.sort_values("Viajes", ascending=False).iloc[0]["Hora"])
    top_hour = f"{top_hour_value:02d}:00"

    return fig_map, fig_day, fig_hour, total_viajes, top_day, top_hour


if __name__ == "__main__":
    app.run(debug=False)
