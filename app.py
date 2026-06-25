
import pandas as pd
from dash import Dash, dcc, html, Input, Output
import plotly.express as px

# -----------------------------
# Load Data
# -----------------------------
df = pd.read_excel("Data/PP data.xlsx")

# Create Temperature Categories
df["Temperature_Category"] = pd.cut(
    df["AT"],
    bins=[0, 15, 25, 40],
    labels=["Low", "Medium", "High"]
)

# -----------------------------
# Dash App
# -----------------------------
card_style = {
    "width": "22%",
    "padding": "15px",
    "borderRadius": "10px",
    "boxShadow": "0px 0px 5px lightgray",
    "textAlign": "center",
    "backgroundColor": "white"
}
app = Dash(__name__)

app.layout = html.Div(
    style={"fontFamily": "Arial", "padding": "20px"},
    children=[

        html.H1(
            "Power Plant Performance Dashboard",
            style={"textAlign": "center"}
        ),

        html.Br(),



        # KPI Cards
        html.Div([
            html.Div([
                html.H3("Average Power Output"),
                html.H2(f"{df['PE'].mean():.2f} MW")
            ], style=card_style),

            html.Div([
                html.H3("Maximum Power Output"),
                html.H2(f"{df['PE'].max():.2f} MW")
            ], style=card_style),

            html.Div([
                html.H3("Average Temperature"),
                html.H2(f"{df['AT'].mean():.2f} °C")
            ], style=card_style),

            html.Div([
                html.H3("Average Humidity"),
                html.H2(f"{df['RH'].mean():.2f}%")
            ], style=card_style),

        ], style={
            "display": "flex",
            "justifyContent": "space-between"
        }),

        html.Br(),

        html.Label("Select Temperature Category"),

        dcc.Dropdown(
            id="temp_filter",
            options=[
                {"label": i, "value": i}
                for i in df["Temperature_Category"].unique()
            ],
            value=list(df["Temperature_Category"].unique()),
            multi=True
        ),

        html.Br(),

# -------------------------
# Distribution Analysis
# -------------------------

html.H3("Distribution Analysis"),

dcc.Dropdown(
    id='distribution_dropdown',
    options=[
        {'label': col, 'value': col}
        for col in ['AT', 'V', 'AP', 'RH', 'PE']
    ],
    value='PE',
    clearable=False
),

dcc.Graph(id='distribution_graph'),

html.Br(),

        dcc.Graph(id="scatter_plot"),

        html.Br(),

        dcc.Graph(id="histogram"),

        html.Br(),

        dcc.Graph(id="correlation_heatmap")
    ]
)

# -----------------------------
# Card Style
# -----------------------------
card_style = {
    "width": "22%",
    "padding": "15px",
    "borderRadius": "10px",
    "boxShadow": "0px 0px 5px lightgray",
    "textAlign": "center"
}


# -----------------------------
# Callbacks
# -----------------------------
@app.callback(
    [
        Output("scatter_plot", "figure"),
        Output("histogram", "figure"),
        Output("correlation_heatmap", "figure")
    ],
    [
        Input("temp_filter", "value")
    ]
)
def update_graphs(selected_categories):

    filtered_df = df[
        df["Temperature_Category"].isin(selected_categories)
    ]

    scatter = px.scatter(
        filtered_df,
        x="AT",
        y="PE",
        color="RH",
        title="Temperature vs Power Output",
        hover_data=["V", "AP"]
    )

    histogram = px.histogram(
        filtered_df,
        x="PE",
        nbins=30,
        title="Power Output Distribution"
    )

    corr = filtered_df[
        ["AT", "V", "AP", "RH", "PE"]
    ].corr()

    heatmap = px.imshow(
        corr,
        text_auto=True,
        title="Correlation Heatmap"
    )

    return scatter, histogram, heatmap
@app.callback(
    Output('distribution_graph', 'figure'),
    Input('distribution_dropdown', 'value')
)
def update_distribution(selected_column):

    fig = px.histogram(
        df,
        x=selected_column,
        nbins=30,
        marginal='box',
        title=f'Distribution Analysis - {selected_column}'
    )

    mean_val = df[selected_column].mean()

    fig.add_vline(
        x=mean_val,
        annotation_text=f"Mean: {mean_val:.2f}"
    )

    fig.update_layout(
        template='plotly_white'
    )

    return fig


if __name__ == "__main__":
    app.run(debug=True)

