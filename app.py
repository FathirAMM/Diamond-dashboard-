"""Diamond Dataset Dashboard (Dash + Bootstrap, dark theme).

Run with:  python app.py   then open http://127.0.0.1:8050
"""

import dash_bootstrap_components as dbc
import plotly.express as px
from dash import Dash, Input, Output, dash_table, dcc, html

import diamond_data as dd

df = dd.load()
app = Dash(__name__, external_stylesheets=[dbc.themes.DARKLY], title="Diamond Dashboard",
           suppress_callback_exceptions=True)  # home page parts are created by the router
server = app.server  # for gunicorn / hosting

CARD = {"backgroundColor": "#3e3f4b", "margin": 2, "padding": 5, "textAlign": "center", "borderRadius": "10px"}
PANEL = {"backgroundColor": "#111", "margin": 2, "padding": 5, "textAlign": "center", "borderRadius": "12px"}
LABELS = {"color": "Color", "cut": "Cut", "clarity": "Clarity"}


def dropdown(name, emoji):
    return dbc.Col([
        html.Label(f"{LABELS[name]} {emoji}"),
        dcc.Dropdown(id=f"{name}-dropdown", value="All", clearable=False,
                     options=["All"] + dd.ORDERS[name][::-1], style={"color": "#333"}),
    ], md=4)


def stat(label, id_):
    return html.Div([html.Label(label), html.H4(id=id_)], style=CARD)


def small(fig, title):
    return fig.update_layout(template="plotly_dark", title={"text": title, "font": {"size": 12}},
                             margin=dict(l=30, r=10, t=40, b=30))


navbar = dbc.NavbarSimple(
    brand="💎 Dashboard for Diamond Dataset", color="success", dark=True,
    children=[dbc.NavItem(dbc.NavLink("Home", href="/")),
              dbc.NavItem(dbc.NavLink("View dataset", href="/dataset"))],
)

home = html.Div([
    dbc.Row([dropdown("color", "🌈"), dropdown("cut", "🔪"), dropdown("clarity", "🔍")],
            className="g-2", style={"margin": 6}),
    dbc.Row([
        dbc.Col([
            stat("Total diamonds 💎", "n-diamonds"),
            stat("Minimum price 🔻", "min-price"),
            stat("Maximum price 🔺", "max-price"),
            stat("Median price 🟠", "median-price"),
            html.Div([
                dcc.Graph(id="attribute-bar", style={"height": "265px"}),
                dcc.RadioItems(id="attribute-choice", value="color", inline=True,
                               options=[{"label": LABELS[k], "value": k} for k in LABELS],
                               labelStyle={"marginRight": "10px"}),
            ], style=PANEL),
        ], md=3),
        dbc.Col([
            dbc.Row([
                dbc.Col(html.Div(dcc.Graph(id="price-vs-size", style={"height": "250px"}), style=PANEL)),
                dbc.Col(html.Div(dcc.Graph(
                    figure=small(px.imshow(dd.correlation(df), text_auto=".2f", color_continuous_scale="RdBu_r",
                                           zmin=-1, zmax=1), "Correlation of numeric features"),
                    style={"height": "250px"}), style=PANEL)),
            ], className="g-0"),
            dbc.Row([
                dbc.Col(html.Div(dcc.Graph(id="price-vs-shape", style={"height": "250px"}), style=PANEL)),
                dbc.Col(html.Div([
                    dcc.Graph(id="box-plot", style={"height": "250px"}),
                    dcc.RadioItems(id="box-choice", value="price", inline=True, options=dd.NUMERIC,
                                   labelStyle={"marginRight": "10px"}),
                ], style=PANEL)),
            ], className="g-0"),
        ], md=9),
    ], className="g-0", style={"margin": 4}),
])

dataset = html.Div([
    html.P(f"{len(df):,} diamonds after cleaning. Click a column to sort, type to filter.",
           style={"margin": 10}),
    dash_table.DataTable(
        data=df.to_dict("records"), columns=[{"name": c, "id": c} for c in df.columns],
        page_size=25, sort_action="native", filter_action="native",
        style_header={"backgroundColor": "#303030", "color": "white"},
        style_cell={"backgroundColor": "#222", "color": "white", "border": "1px solid #444"},
    ),
], style={"margin": 10})

app.layout = html.Div([dcc.Location(id="url"), navbar, html.Div(id="page-content")])


def money(value):
    return "–" if value is None else f"💰 $ {value:,.0f}"


@app.callback(
    Output("n-diamonds", "children"), Output("min-price", "children"),
    Output("max-price", "children"), Output("median-price", "children"),
    Output("attribute-bar", "figure"), Output("price-vs-size", "figure"),
    Output("price-vs-shape", "figure"), Output("box-plot", "figure"),
    Input("color-dropdown", "value"), Input("cut-dropdown", "value"),
    Input("clarity-dropdown", "value"), Input("attribute-choice", "value"),
    Input("box-choice", "value"),
)
def update(color, cut, clarity, attribute, box_col):
    filtered = dd.apply_filters(df, color, cut, clarity)
    summary = dd.price_summary(filtered)

    # The bar for an attribute ignores that attribute's own filter, so all its values show.
    bar_data = dd.counts(dd.apply_filters(df, color, cut, clarity, exclude=attribute), attribute)
    selected = {"color": color, "cut": cut, "clarity": clarity}[attribute]
    bar = px.bar(bar_data, x=attribute, y="frequency",
                 color=bar_data[attribute].eq(selected).map({True: "selected", False: "other"}),
                 color_discrete_map={"selected": "#f1c40f", "other": "#00bc8c"})
    bar.update_layout(showlegend=False)

    sample = filtered.sample(min(len(filtered), 5000), random_state=0) if len(filtered) else filtered
    size = px.scatter(sample, x=["x", "y", "z"], y="price", opacity=0.4)
    shape = px.scatter(sample, x=["carat", "depth", "table"], y="price", opacity=0.4)
    box = px.box(filtered, y=box_col)  # the notebook always used the unfiltered data here

    return (f"💎 {summary['count']:,}", money(summary["min"]), money(summary["max"]), money(summary["median"]),
            small(bar, f"Diamonds by {LABELS[attribute].lower()}"),
            small(size, "Price against x, y, z (mm)"),
            small(shape, "Price against carat, depth, table"),
            small(box, f"Distribution of {box_col}"))


@app.callback(Output("page-content", "children"), Input("url", "pathname"))
def route(path):
    if path in ("/", None):
        return home
    if path == "/dataset":
        return dataset
    return html.Div([html.H1("404: Not found", className="text-danger"),
                     html.P(f"The page {path} doesn't exist.")], className="p-3")


if __name__ == "__main__":
    app.run(debug=False)  # app.run_server() was removed in Dash 3
