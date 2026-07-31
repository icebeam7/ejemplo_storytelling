from __future__ import annotations

from pathlib import Path
import random

import pandas as pd
import plotly.express as px
from dash import Dash, Input, Output, dcc, html


BASE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = BASE_DIR / "data"
CSV_PATH = DATA_DIR / "datos_bancarios.csv"
RANDOM_SEED = 42
REFRESH_INTERVAL_MS = 5_000

TIPOS_TRANSACCION = ["Deposito", "Retiro", "Transferencia", "Pago", "Compra"]
SEGMENTOS_CLIENTE = ["Retail", "PyME", "Premium", "Corporativo"]
SUCURSALES = ["Centro", "Norte", "Sur", "Este", "Oeste", "Digital"]
TRANSACCIONES_NEGATIVAS = {"Retiro", "Transferencia", "Pago", "Compra"}

def load_data() -> pd.DataFrame:
    dataframe = pd.read_csv(CSV_PATH, parse_dates=["Fecha"])
    dataframe = dataframe.sort_values("Fecha").reset_index(drop=True)
    dataframe["Fraude"] = dataframe["Fraude"].astype(str).str.strip().str.title()
    dataframe["Impacto_Saldo_USD"] = dataframe.apply(
        lambda row: row["Monto_USD"]
        if row["Tipo_Transaccion"] not in TRANSACCIONES_NEGATIVAS
        else -row["Monto_USD"],
        axis=1,
    )
    dataframe["Saldo_Acumulado_USD"] = dataframe["Impacto_Saldo_USD"].cumsum()
    dataframe["Dia"] = dataframe["Fecha"].dt.date.astype(str)
    return dataframe


def empty_figure(title: str):
    figure = px.scatter(title=title)
    figure.update_layout(
        template="plotly_white",
        annotations=[
            {
                "text": "No hay datos para los filtros seleccionados",
                "xref": "paper",
                "yref": "paper",
                "showarrow": False,
                "font": {"size": 16},
            }
        ],
    )
    figure.update_xaxes(visible=False)
    figure.update_yaxes(visible=False)
    return figure


def format_currency(value: float) -> str:
    return f"USD {value:,.0f}"


def build_app() -> Dash:
    initial_df = load_data()
    segment_options = [{"label": "Todos", "value": "Todos"}] + [
        {"label": segment, "value": segment}
        for segment in sorted(initial_df["Segmento_Cliente"].unique())
    ]
    branch_options = [{"label": "Todas", "value": "Todas"}] + [
        {"label": branch, "value": branch}
        for branch in sorted(initial_df["Sucursal"].unique())
    ]

    app = Dash(__name__)
    app.title = "Exploracion Bancaria"

    card_style = {
        "backgroundColor": "#f8fafc",
        "border": "1px solid #d9e2ec",
        "borderRadius": "14px",
        "padding": "18px",
        "boxShadow": "0 10px 25px rgba(15, 23, 42, 0.08)",
    }

    app.layout = html.Div(
        style={
            "fontFamily": "Helvetica, Arial, sans-serif",
            "background": "linear-gradient(180deg, #eff6ff 0%, #f8fafc 100%)",
            "minHeight": "100vh",
            "padding": "24px",
            "color": "#0f172a",
        },
        children=[
            dcc.Interval(id="refresh-interval", interval=REFRESH_INTERVAL_MS, n_intervals=0),
            html.Div(
                style={"maxWidth": "1400px", "margin": "0 auto"},
                children=[
                    html.H1("Panel de exploracion bancaria en vivo", style={"marginBottom": "8px"}),
                    html.P(
                        "Monitorea transacciones, saldo acumulado y alertas de fraude leyendo el CSV en data/datos_bancarios.csv.",
                        style={"marginTop": "0", "marginBottom": "24px", "color": "#334155"},
                    ),
                    html.Div(
                        style={
                            "display": "grid",
                            "gridTemplateColumns": "repeat(auto-fit, minmax(220px, 1fr))",
                            "gap": "16px",
                            "marginBottom": "24px",
                        },
                        children=[
                            html.Div(
                                style=card_style,
                                children=[
                                    html.Label("Segmento de cliente"),
                                    dcc.Dropdown(
                                        id="segment-filter",
                                        options=segment_options,
                                        value="Todos",
                                        clearable=False,
                                    ),
                                ],
                            ),
                            html.Div(
                                style=card_style,
                                children=[
                                    html.Label("Sucursal"),
                                    dcc.Dropdown(
                                        id="branch-filter",
                                        options=branch_options,
                                        value="Todas",
                                        clearable=False,
                                    ),
                                ],
                            ),
                            html.Div(
                                style=card_style,
                                children=[
                                    html.Label("Periodo disponible"),
                                    dcc.DatePickerRange(
                                        id="date-filter",
                                        min_date_allowed=initial_df["Fecha"].min().date(),
                                        max_date_allowed=initial_df["Fecha"].max().date(),
                                        # max_date_allowed=(initial_df["Fecha"].max() + pd.DateOffset(months=1)).date(),
                                        start_date=initial_df["Fecha"].min().date(),
                                        end_date=initial_df["Fecha"].max().date(),
                                        # end_date=(initial_df["Fecha"].max() + pd.DateOffset(months=1)).date(),
                                        display_format="YYYY-MM-DD",
                                    ),
                                ],
                            ),
                            html.Div(
                                style={**card_style, "display": "flex", "alignItems": "center"},
                                children=[
                                    html.Div(
                                        [
                                            html.Div("Ultima lectura", style={"fontSize": "14px", "color": "#475569"}),
                                            html.Strong(id="last-refresh", style={"fontSize": "18px"}),
                                        ]
                                    )
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        style={
                            "display": "grid",
                            "gridTemplateColumns": "repeat(auto-fit, minmax(220px, 1fr))",
                            "gap": "16px",
                            "marginBottom": "24px",
                        },
                        children=[
                            html.Div(style=card_style, children=[html.Div("Transacciones"), html.H2(id="kpi-transactions")]),
                            html.Div(style=card_style, children=[html.Div("Volumen total"), html.H2(id="kpi-volume")]),
                            html.Div(style=card_style, children=[html.Div("Saldo acumulado"), html.H2(id="kpi-balance")]),
                            html.Div(style=card_style, children=[html.Div("Alertas de fraude"), html.H2(id="kpi-fraud")]),
                        ],
                    ),
                    html.Div(
                        style={
                            "display": "grid",
                            "gridTemplateColumns": "repeat(auto-fit, minmax(420px, 1fr))",
                            "gap": "18px",
                        },
                        children=[
                            html.Div(style=card_style, children=[dcc.Graph(id="transactions-figure")]),
                            html.Div(style=card_style, children=[dcc.Graph(id="balance-figure")]),
                            html.Div(style=card_style, children=[dcc.Graph(id="type-figure")]),
                            html.Div(style=card_style, children=[dcc.Graph(id="fraud-figure")]),
                        ],
                    ),
                ],
            ),
        ],
    )

    @app.callback(
        Output("kpi-transactions", "children"),
        Output("kpi-volume", "children"),
        Output("kpi-balance", "children"),
        Output("kpi-fraud", "children"),
        Output("transactions-figure", "figure"),
        Output("balance-figure", "figure"),
        Output("type-figure", "figure"),
        Output("fraud-figure", "figure"),
        Output("last-refresh", "children"),
        Input("refresh-interval", "n_intervals"),
        Input("segment-filter", "value"),
        Input("branch-filter", "value"),
        Input("date-filter", "start_date"),
        Input("date-filter", "end_date"),
    )

    def refresh_dashboard(_tick: int, segment: str, branch: str, start_date: str, end_date: str):
        dataframe = load_data()

        if segment != "Todos":
            dataframe = dataframe[dataframe["Segmento_Cliente"] == segment]
        if branch != "Todas":
            dataframe = dataframe[dataframe["Sucursal"] == branch]
        if start_date:
            dataframe = dataframe[dataframe["Fecha"] >= pd.to_datetime(start_date)]
        if end_date:
            dataframe = dataframe[dataframe["Fecha"] <= pd.to_datetime(end_date) + pd.Timedelta(days=1) - pd.Timedelta(seconds=1)]

        dataframe = dataframe.sort_values("Fecha")
        if not dataframe.empty:
            dataframe["Saldo_Acumulado_Filtrado"] = dataframe["Impacto_Saldo_USD"].cumsum()

        last_refresh = pd.Timestamp.now().strftime("%Y-%m-%d %H:%M:%S")

        if dataframe.empty:
            empty = empty_figure("Sin datos")
            return "0", format_currency(0), format_currency(0), "0", empty, empty, empty, empty, last_refresh

        daily_transactions = (
            dataframe.groupby("Dia", as_index=False)
            .agg(Total_Transacciones=("Monto_USD", "size"), Volumen_USD=("Monto_USD", "sum"))
        )
        fraud_by_branch = (
            dataframe[dataframe["Fraude"] == "Si"]
            .groupby("Sucursal", as_index=False)
            .agg(Alertas=("Fraude", "size"), Monto_Comprometido=("Monto_USD", "sum"))
        )
        amount_by_type = (
            dataframe.groupby("Tipo_Transaccion", as_index=False)
            .agg(Monto_Total_USD=("Monto_USD", "sum"), Transacciones=("Monto_USD", "size"))
        )

        transactions_figure = px.bar(
            daily_transactions,
            x="Dia",
            y="Volumen_USD",
            color="Total_Transacciones",
            title="Volumen transaccional por dia",
            labels={"Dia": "Fecha", "Volumen_USD": "Monto total (USD)"},
            template="plotly_white",
        )
        transactions_figure.update_layout(coloraxis_colorbar_title="N operaciones")

        balance_figure = px.line(
            dataframe,
            x="Fecha",
            y="Saldo_Acumulado_Filtrado",
            markers=True,
            title="Evolucion del saldo acumulado",
            labels={"Saldo_Acumulado_Filtrado": "Saldo (USD)", "Fecha": "Fecha"},
            template="plotly_white",
        )

        type_figure = px.bar(
            amount_by_type,
            x="Tipo_Transaccion",
            y="Monto_Total_USD",
            color="Transacciones",
            title="Monto total por tipo de transaccion",
            labels={"Monto_Total_USD": "Monto total (USD)", "Tipo_Transaccion": "Tipo"},
            template="plotly_white",
        )

        if fraud_by_branch.empty:
            fraud_figure = empty_figure("Alertas de fraude por sucursal")
        else:
            fraud_figure = px.bar(
                fraud_by_branch,
                x="Sucursal",
                y="Alertas",
                color="Monto_Comprometido",
                title="Alertas de fraude por sucursal",
                labels={"Alertas": "Alertas", "Sucursal": "Sucursal"},
                template="plotly_white",
            )

        return (
            f"{len(dataframe):,}",
            format_currency(dataframe["Monto_USD"].sum()),
            format_currency(dataframe["Saldo_Acumulado_Filtrado"].iloc[-1]),
            f"{(dataframe['Fraude'] == 'Si').sum():,}",
            transactions_figure,
            balance_figure,
            type_figure,
            fraud_figure,
            last_refresh,
        )

    return app


if __name__ == "__main__":
    build_app().run(debug=True, host="0.0.0.0", port=8050)