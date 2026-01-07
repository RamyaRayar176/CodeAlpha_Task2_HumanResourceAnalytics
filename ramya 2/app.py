import dash
from dash import dcc, html, Input, Output
import dash_bootstrap_components as dbc
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from datetime import datetime
from sklearn.linear_model import LinearRegression

# Load Data
def load_data():
    try:
        df = pd.read_csv('hr_data.csv')
        df['DateJoined'] = pd.to_datetime(df['DateJoined'])
        df['DateLeft'] = pd.to_datetime(df['DateLeft'])
        return df
    except FileNotFoundError:
        return None

df = load_data()

# Initialize App
app = dash.Dash(__name__, external_stylesheets=[dbc.themes.BOOTSTRAP])
server = app.server

if df is None:
    app.layout = dbc.Container([
        dbc.Alert("Data file not found. Please run data_generator.py first.", color="danger")
    ], fluid=True, className="mt-5")
else:
    # Sidebar
    sidebar = html.Div(
        [
            html.H2("HR Analytics", className="display-4"),
            html.Hr(),
            html.P(
                "Filter data across the dashboard", className="lead"
            ),
            dbc.Nav(
                [
                    html.Label("Select Department"),
                    dcc.Dropdown(
                        id="dept-filter",
                        options=[{"label": i, "value": i} for i in df['Department'].unique()],
                        value=df['Department'].unique(), # Default all
                        multi=True,
                        className="mb-3 text-dark"
                    ),
                    html.Label("Recruitment Source"),
                    dcc.Dropdown(
                        id="source-filter",
                        options=[{"label": i, "value": i} for i in df['RecruitmentSource'].unique()],
                        value=df['RecruitmentSource'].unique(),
                        multi=True,
                        className="mb-3 text-dark"
                    ),
                ],
                vertical=True,
                pills=True,
            ),
        ],
        style={
            "position": "fixed",
            "top": 0,
            "left": 0,
            "bottom": 0,
            "width": "20rem",
            "padding": "2rem 1rem",
            "background-color": "#f8f9fa",
        },
    )

    # Content
    content = html.Div(
        id="page-content",
        style={"margin-left": "22rem", "margin-right": "2rem", "padding": "2rem 1rem"},
        children=[
            html.H1("👥 HR Analytics Dashboard", className="mb-4"),
            dbc.Row(id="kpi-row", className="mb-4"),
            dbc.Tabs(
                [
                    dbc.Tab(label="Overview", tab_id="tab-overview"),
                    dbc.Tab(label="Recruitment", tab_id="tab-recruitment"),
                    dbc.Tab(label="Satisfaction & Performance", tab_id="tab-satisfaction"),
                    dbc.Tab(label="Predictive Analytics", tab_id="tab-predictive"),
                ],
                id="tabs",
                active_tab="tab-overview",
            ),
            html.Div(id="tab-content", className="mt-4")
        ]
    )

    app.layout = html.Div([sidebar, content])

    # Callbacks
    @app.callback(
        [Output("kpi-row", "children"),
         Output("tab-content", "children")],
        [Input("dept-filter", "value"),
         Input("source-filter", "value"),
         Input("tabs", "active_tab")]
    )
    def update_dashboard(selected_depts, selected_sources, active_tab):
        if not selected_depts or not selected_sources:
             return [dbc.Alert("Please select at least one filter.", color="warning")], html.Div()

        # Filter Data
        filtered_df = df[
            (df['Department'].isin(selected_depts)) &
            (df['RecruitmentSource'].isin(selected_sources))
        ]

        # KPIS
        total_emp = len(filtered_df[filtered_df['Attrition'] == 'No'])
        attrition_count = len(filtered_df[filtered_df['Attrition'] == 'Yes'])
        turnover_rate = (attrition_count / len(filtered_df)) * 100 if len(filtered_df) > 0 else 0
        avg_satisfaction = filtered_df['SatisfactionScore'].mean()
        avg_performance = filtered_df['PerformanceScore'].mean()

        kpi_cards = [
             dbc.Col(dbc.Card([dbc.CardBody([html.H4(total_emp, className="card-title"), html.P("Total Active Employees", className="card-text")])], color="primary", inverse=True)),
             dbc.Col(dbc.Card([dbc.CardBody([html.H4(f"{turnover_rate:.1f}%", className="card-title"), html.P("Turnover Rate", className="card-text")])], color="danger", inverse=True)),
             dbc.Col(dbc.Card([dbc.CardBody([html.H4(f"{avg_satisfaction:.2f}/5", className="card-title"), html.P("Avg Satisfaction", className="card-text")])], color="success", inverse=True)),
             dbc.Col(dbc.Card([dbc.CardBody([html.H4(f"{avg_performance:.2f}/5", className="card-title"), html.P("Avg Performance", className="card-text")])], color="info", inverse=True)),
        ]

        # Tab Content
        tab_layout = []

        if active_tab == "tab-overview":
            # Headcount by Dept
            dept_counts = filtered_df[filtered_df['Attrition'] == 'No']['Department'].value_counts().reset_index()
            fig_dept = px.bar(dept_counts, x='Department', y='count', title="Current Headcount by Department", color='Department')
            
            # Tenure
            active_emp = filtered_df[filtered_df['Attrition'] == 'No'].copy()
            active_emp['Tenure Years'] = (datetime.now() - active_emp['DateJoined']).dt.days / 365.25
            fig_tenure = px.histogram(active_emp, x='Tenure Years', nbins=20, title="Tenure Distribution", color_discrete_sequence=['#636EFA'])

            # Gender
            fig_gender = px.pie(active_emp, names='Gender', title="Gender Diversity")

            # Attrition by Dept
            attrition_by_dept = filtered_df[filtered_df['Attrition'] == 'Yes']['Department'].value_counts().reset_index()
            fig_attr = px.pie(attrition_by_dept, names='Department', values='count', title="Attritions by Department", hole=0.4)

            tab_layout = [
                dbc.Row([dbc.Col(dcc.Graph(figure=fig_dept), md=6), dbc.Col(dcc.Graph(figure=fig_tenure), md=6)]),
                dbc.Row([dbc.Col(dcc.Graph(figure=fig_gender), md=6), dbc.Col(dcc.Graph(figure=fig_attr), md=6)])
            ]

        elif active_tab == "tab-recruitment":
            hires_per_year = filtered_df.groupby(filtered_df['DateJoined'].dt.year)['EmployeeID'].count().reset_index()
            hires_per_year.columns = ['Year', 'Hires']
            fig_hires = px.line(hires_per_year, x='Year', y='Hires', markers=True, title="Hiring Trends Over Time")

            source_perf = filtered_df.groupby('RecruitmentSource')['PerformanceScore'].mean().reset_index().sort_values('PerformanceScore', ascending=False)
            fig_source = px.bar(source_perf, x='PerformanceScore', y='RecruitmentSource', orientation='h', title="Avg Performance by Source")

            source_attr = filtered_df.groupby('RecruitmentSource').apply(lambda x: (len(x[x['Attrition']=='Yes'])/len(x)*100) if len(x)>0 else 0).reset_index(name='AttrRate')
            fig_source_attr = px.bar(source_attr, x='RecruitmentSource', y='AttrRate', title="Turnover Rate by Source (%)", color='AttrRate', color_continuous_scale='RdYlGn_r')

            tab_layout = [
                dbc.Row([dbc.Col(dcc.Graph(figure=fig_hires), md=12)]),
                dbc.Row([dbc.Col(dcc.Graph(figure=fig_source), md=6), dbc.Col(dcc.Graph(figure=fig_source_attr), md=6)])
            ]

        elif active_tab == "tab-satisfaction":
            fig_scatter = px.scatter(
                filtered_df, x='SatisfactionScore', y='PerformanceScore', color='Attrition', size='Salary',
                hover_data=['Department', 'Role'], title="Performance vs Satisfaction (Size = Salary)"
            )
            
            fig_box = px.box(filtered_df, x='Attrition', y='SatisfactionScore', color='Attrition', title="Satisfaction Distribution by Attrition Status")
            
            # Simple Correlation
            corr_cols = ['Salary', 'PerformanceScore', 'SatisfactionScore', 'WorkLifeBalance', 'TrainingTimesLastYear']
            corr = filtered_df[corr_cols].corr()
            fig_corr = px.imshow(corr, text_auto=True, title="Correlation Matrix", color_continuous_scale='Viridis')

            tab_layout = [
                dbc.Row([dbc.Col(dcc.Graph(figure=fig_scatter), md=6), dbc.Col(dcc.Graph(figure=fig_box), md=6)]),
                dbc.Row([dbc.Col(dcc.Graph(figure=fig_corr), md=12)])
            ]
            
        elif active_tab == "tab-predictive":
             # Forecasting Logic
            growth_df = filtered_df.groupby(filtered_df['DateJoined'].dt.to_period('M')).size().reset_index(name='Hires')
            growth_df['Month'] = growth_df['DateJoined'].dt.to_timestamp()
            growth_df = growth_df.sort_values('Month')

            if len(growth_df) > 1:
                X = np.array(range(len(growth_df))).reshape(-1, 1)
                y = growth_df['Hires'].values
                model = LinearRegression()
                model.fit(X, y)

                future_X = np.array(range(len(growth_df), len(growth_df)+6)).reshape(-1, 1)
                future_pred = model.predict(future_X)
                
                last_date = growth_df['Month'].iloc[-1]
                future_dates = [last_date + pd.DateOffset(months=i+1) for i in range(6)]
                
                forecast_df = pd.DataFrame({'Month': future_dates, 'Predicted Hires': np.round(future_pred).astype(int), 'Type': 'Forecast'})
                history_df = growth_df[['Month', 'Hires']].copy()
                history_df.columns = ['Month', 'Predicted Hires']
                history_df['Type'] = 'Historical'
                
                combined_df = pd.concat([history_df, forecast_df])
                fig_forecast = px.line(combined_df, x='Month', y='Predicted Hires', color='Type', markers=True, title="Hires Forecast (Next 6 Months)")
                
                curr_turnover = turnover_rate / 100
                est_replacement = int(total_emp * curr_turnover / 12)
                
                tab_layout = [
                    dbc.Alert(f"Based on current turnover ({turnover_rate:.1f}%), expect to replace approx {est_replacement} employees/month.", color="info"),
                    dbc.Row([dbc.Col(dcc.Graph(figure=fig_forecast), md=12)])
                ]
            else:
                tab_layout = [dbc.Alert("Not enough data for forecasting.", color="warning")]
                
        return kpi_cards, tab_layout

if __name__ == "__main__":
    app.run(debug=True)


