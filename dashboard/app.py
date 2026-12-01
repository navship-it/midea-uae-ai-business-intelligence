
import streamlit as st
import pandas as pd
import pyodbc
import plotly.express as px
from datetime import datetime
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh

# ============================================================
# 1. PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="Midea UAE | Operations Management",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Automatically rerun the dashboard every 5 minutes.
# SQL query results are cached for 5 minutes (see load_data below).
st_autorefresh(interval=5 * 60 * 1000, key="midea_dashboard_auto_refresh")


# ============================================================
# 1A. PROFESSIONAL VISUAL THEME
# ============================================================

st.markdown("""
<style>
:root {
    --midea-navy: #102A43;
    --midea-blue: #1769AA;
    --midea-blue-light: #EAF3FB;
    --midea-bg: #F4F7FB;
    --midea-text: #243447;
    --midea-muted: #64748B;
    --midea-border: #E2E8F0;
}

/* Main canvas */
.stApp {
    background: var(--midea-bg);
    color: var(--midea-text);
}
[data-testid="stAppViewContainer"] > .main {
    background: var(--midea-bg);
}
[data-testid="stMainBlockContainer"] {
    max-width: 1540px;
    padding-top: 2rem;
    padding-bottom: 2.5rem;
    padding-left: clamp(1.2rem, 3vw, 3rem);
    padding-right: clamp(1.2rem, 3vw, 3rem);
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #102A43 0%, #163B5C 100%);
}
[data-testid="stSidebar"] > div:first-child {
    background: transparent;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span {
    color: #E8F0F7 !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #FFFFFF !important;
}
[data-testid="stSidebar"] [data-testid="stRadio"] > label {
    color: #BFD2E2 !important;
    font-size: 0.75rem;
    font-weight: 700;
    letter-spacing: .08em;
    text-transform: uppercase;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
    border-radius: 9px;
    padding: .48rem .65rem;
    margin: .12rem 0;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
    background: rgba(255,255,255,.10);
}
[data-testid="stSidebar"] [data-testid="stButton"] button {
    background: #FFFFFF;
    color: #102A43;
    border: 0;
    border-radius: 9px;
    font-weight: 700;
}

/* Main headings */
h1, h2, h3 {
    color: var(--midea-navy);
    letter-spacing: -0.025em;
}
h1 {
    font-weight: 800 !important;
    font-size: clamp(1.8rem, 3vw, 2.45rem) !important;
}
h2, h3 {
    font-weight: 700 !important;
}
[data-testid="stCaptionContainer"] {
    color: var(--midea-muted);
}

/* Branded dashboard masthead */
.midea-masthead {
    background: linear-gradient(110deg, #102A43 0%, #1769AA 100%);
    padding: 1.45rem 1.7rem;
    border-radius: 16px;
    margin: 0 0 1.35rem 0;
    box-shadow: 0 8px 24px rgba(16,42,67,.12);
}
.midea-masthead .eyebrow {
    color: #C7DDF0;
    font-size: .72rem;
    font-weight: 700;
    letter-spacing: .14em;
    text-transform: uppercase;
    margin-bottom: .35rem;
}
.midea-masthead .heading {
    color: #FFFFFF;
    font-size: clamp(1.45rem, 2.5vw, 2.1rem);
    font-weight: 800;
    line-height: 1.2;
}
.midea-masthead .subheading {
    color: #E4EFF8;
    font-size: .92rem;
    margin-top: .45rem;
}

/* KPI tiles */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid var(--midea-border);
    border-radius: 13px;
    padding: 1rem 1.05rem .9rem 1.05rem;
    box-shadow: 0 3px 12px rgba(15, 40, 65, .045);
    min-height: 112px;
}
[data-testid="stMetricLabel"] {
    color: #64748B !important;
    font-size: .83rem !important;
    font-weight: 650 !important;
}
[data-testid="stMetricValue"] {
    color: #102A43 !important;
    font-size: clamp(1.35rem, 2vw, 1.85rem) !important;
    font-weight: 800 !important;
}

/* Charts and tables */
[data-testid="stPlotlyChart"],
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    background: #FFFFFF;
    border: 1px solid var(--midea-border);
    border-radius: 13px;
    padding: .35rem;
    box-shadow: 0 3px 12px rgba(15, 40, 65, .035);
}
[data-testid="stDataFrame"] {
    padding: .25rem;
}
[data-testid="stDataFrame"] iframe {
    border-radius: 10px;
}

/* Consistent section separators and alerts */
hr {
    border-color: #DCE5EE !important;
}
[data-testid="stAlert"] {
    border-radius: 10px;
}
div[data-testid="stExpander"] {
    border: 1px solid var(--midea-border);
    border-radius: 10px;
    background: #FFFFFF;
}

/* Buttons */
.stButton > button {
    border-radius: 9px;
    font-weight: 650;
    min-height: 2.55rem;
}
.stButton > button[kind="primary"] {
    background: var(--midea-blue);
    border-color: var(--midea-blue);
}

/* Report frame */
iframe {
    border-radius: 12px;
}

/* Footer */
.midea-footer {
    color: #718096;
    font-size: .78rem;
    text-align: center;
    padding: .5rem 0 .2rem 0;
}
</style>
""", unsafe_allow_html=True)

px.defaults.template = "plotly_white"
px.defaults.color_discrete_sequence = [
    "#1769AA", "#39A0ED", "#57B894", "#F0A23B",
    "#8B79C6", "#D96C75", "#6B8299", "#A3B18A"
]


# ============================================================
# 2. DATABASE CONFIGURATION
# ============================================================

SERVER = "localhost"
DRIVER = "ODBC Driver 17 for SQL Server"

DATABASE_BI = "Midea_UAE_BI"
DATABASE_ACTIONS = "Midea_AI_Actions"


def get_connection(database):

    connection_string = (
        f"DRIVER={{{DRIVER}}};"
        f"SERVER={SERVER};"
        f"DATABASE={database};"
        "Trusted_Connection=yes;"
        "TrustServerCertificate=yes;"
    )

    return pyodbc.connect(connection_string)


@st.cache_data(ttl=300)
def load_data(database, query):

    conn = get_connection(database)

    try:
        return pd.read_sql_query(query, conn)
    finally:
        conn.close()


# ============================================================
# 3. GENERAL FORMATTING
# ============================================================

def money(value):

    if pd.isna(value):
        return "AED 0"

    return f"AED {value:,.0f}"


def number(value):

    if pd.isna(value):
        return "0"

    return f"{int(value):,}"


def show_error(error):

    st.error(
        "Unable to retrieve the requested information from SQL Server."
    )

    with st.expander("Technical details"):
        st.code(str(error))




def polish_chart(fig, height=390):
    """Apply consistent sizing and typography to dashboard charts."""
    fig.update_layout(
        height=height,
        autosize=True,
        font=dict(family="Arial, sans-serif", size=12, color="#334155"),
        title=dict(font=dict(size=16, color="#102A43"), x=0.02, xanchor="left"),
        margin=dict(l=22, r=22, t=58, b=35),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="#FFFFFF",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1
        ),
        xaxis=dict(showgrid=False, zeroline=False, automargin=True),
        yaxis=dict(gridcolor="#E8EEF4", zeroline=False, automargin=True)
    )
    return fig


def show_dataframe(df):

    if df.empty:
        st.info("No records available.")
    else:
        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )


def show_recommendations(items, heading="Management Recommendations"):
    """Display concise, data-driven management actions for the current page."""
    st.divider()
    st.subheader(f"💡 {heading}")
    if not items:
        st.success("No immediate action is indicated by the available data. Continue routine monitoring.")
        return
    for item in items:
        st.markdown(f"- {item}")


# ============================================================
# 4. SIDEBAR
# ============================================================

st.sidebar.markdown(
    "<div style='font-size:1.35rem;font-weight:800;letter-spacing:.04em;"
    "color:white;padding:.35rem 0 .1rem 0'>MIDEA UAE</div>"
    "<div style='font-size:.78rem;color:#C7DDF0;margin-bottom:1.2rem'>"
    "OPERATIONS INTELLIGENCE</div>",
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Executive Overview",
        "Sales Performance",
        "Order Fulfilment",
        "Inventory Management",
        "After-Sales Service",
        "AI Management Report"
    ]
)

st.sidebar.divider()

st.sidebar.caption("Data sources")
st.sidebar.write("SQL Server – Midea_UAE_BI")
st.sidebar.write("SQL Server – Midea_AI_Actions")

if st.sidebar.button("🔄 Refresh Dashboard", use_container_width=True):

    st.cache_data.clear()
    st.rerun()

st.sidebar.divider()

st.sidebar.caption(
    f"Last page refresh: {datetime.now().strftime('%d %b %Y, %H:%M:%S')}"
)
st.sidebar.caption("Automatic refresh: every 5 minutes")


# ============================================================
# 5. DASHBOARD HEADER
# ============================================================

st.markdown("""
<div class="midea-masthead">
    <div class="eyebrow">MIDEA UAE • BUSINESS INTELLIGENCE</div>
    <div class="heading">Operations Management Dashboard</div>
    <div class="subheading">
        Integrated business performance, operational risk and AI-powered decision support
    </div>
</div>
""", unsafe_allow_html=True)


# ============================================================
# 6. EXECUTIVE OVERVIEW
# ============================================================

if page == "Executive Overview":

    st.subheader("Executive Overview")

    kpi_query = """
    WITH LatestSnapshot AS
    (
        SELECT MAX(snapshot_date) AS snapshot_date
        FROM dbo.Inventory_Snapshot
    )

    SELECT

        (
            SELECT
                CASE
                    WHEN SUM(target_sales_aed) > 0
                    THEN SUM(actual_sales_aed) * 100.0
                         / SUM(target_sales_aed)
                    ELSE 0
                END
            FROM dbo.Sales_Performance
            WHERE reporting_period_status = 'Valid Month'
              AND month < DATEFROMPARTS(
                  YEAR(GETDATE()), MONTH(GETDATE()), 1
              )
        ) AS sales_achievement_pct,

        (
            SELECT COUNT(*)
            FROM dbo.Sales_Orders
            WHERE promised_delivery_date < CAST(GETDATE() AS DATE)
              AND actual_delivery_date IS NULL
              AND order_status NOT IN ('Cancelled', 'Delivered')
        ) AS overdue_orders,

        (
            SELECT COUNT(*)
            FROM dbo.Inventory_Snapshot i
            CROSS JOIN LatestSnapshot s
            WHERE i.snapshot_date = s.snapshot_date
              AND i.inventory_arithmetic_valid = 1
              AND i.available_qty + i.in_transit_qty
                  < i.safety_stock_qty
        ) AS inventory_shortages,

        (
            SELECT COUNT(*)
            FROM dbo.After_Sales_Tickets
            WHERE ticket_status IN ('Open', 'In Progress')
        ) AS unresolved_tickets;
    """

    try:

        kpi = load_data(DATABASE_BI, kpi_query).iloc[0]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Sales Achievement",
            f"{kpi['sales_achievement_pct']:.2f}%"
        )

        c2.metric(
            "Overdue Orders",
            number(kpi["overdue_orders"])
        )

        c3.metric(
            "Inventory Shortages",
            number(kpi["inventory_shortages"])
        )

        c4.metric(
            "Unresolved Tickets",
            number(kpi["unresolved_tickets"])
        )

    except Exception as e:
        show_error(e)

    st.divider()

    # MONTHLY SALES CHART

    st.subheader("Monthly Sales: Actual vs Target")

    sales_query = """
    SELECT
        CAST(month AS DATE) AS sales_month,
        SUM(actual_sales_aed) AS actual_sales,
        SUM(target_sales_aed) AS target_sales
    FROM dbo.Sales_Performance
    WHERE reporting_period_status = 'Valid Month'
      AND month < DATEFROMPARTS(
          YEAR(GETDATE()), MONTH(GETDATE()), 1
      )
    GROUP BY CAST(month AS DATE)
    ORDER BY sales_month;
    """

    try:

        sales = load_data(DATABASE_BI, sales_query)

        if not sales.empty:

            sales["Month"] = pd.to_datetime(
                sales["sales_month"]
            ).dt.strftime("%b %Y")

            chart = sales.melt(
                id_vars="Month",
                value_vars=["actual_sales", "target_sales"],
                var_name="Sales Type",
                value_name="Sales AED"
            )

            chart["Sales Type"] = chart["Sales Type"].map({
                "actual_sales": "Actual Sales",
                "target_sales": "Sales Target"
            })

            fig = px.bar(
                chart,
                x="Month",
                y="Sales AED",
                color="Sales Type",
                barmode="group",
                text_auto=".3s"
            )

            fig.update_layout(
                hovermode="x unified",
                legend_title="Sales Category"
            )

            polish_chart(fig)
            st.plotly_chart(
                fig,
                use_container_width=True,
                config={"displayModeBar": False, "responsive": True}
            )

    except Exception as e:
        show_error(e)

    st.info(
        "Sales reporting excludes undated records and the current "
        "incomplete month."
    )

    recommendations = []
    try:
        achievement_value = float(kpi["sales_achievement_pct"])
        overdue_value = int(kpi["overdue_orders"])
        shortage_value = int(kpi["inventory_shortages"])
        ticket_value = int(kpi["unresolved_tickets"])

        if achievement_value < 100:
            recommendations.append(
                f"Sales are at {achievement_value:.2f}% of target. Ask sales managers to review territory and salesperson gaps, agree recovery actions, and monitor progress against the remaining target."
            )
        else:
            recommendations.append(
                f"Sales have achieved {achievement_value:.2f}% of target. Review the strongest contributors and maintain the practices supporting target achievement."
            )
        if overdue_value:
            recommendations.append(
                f"Review and assign owners for the {overdue_value:,} overdue undelivered orders, prioritising the oldest commitments and customers with the greatest delivery impact."
            )
        if shortage_value:
            recommendations.append(
                f"Investigate the {shortage_value:,} warehouse-product combinations below safety stock and prioritise replenishment using projected stock and replenishment gap."
            )
        if ticket_value:
            recommendations.append(
                f"Assign service-team owners to the {ticket_value:,} unresolved tickets and review high-priority cases daily to reduce the backlog."
            )
    except Exception:
        recommendations.append("Review sales, overdue orders, inventory shortages and unresolved tickets with the relevant team owners.")
    show_recommendations(recommendations)


# ============================================================
# 7. SALES PERFORMANCE
# ============================================================

elif page == "Sales Performance":

    st.subheader("Sales Performance Analysis")

    query = """
    SELECT
        CAST(month AS DATE) AS sales_month,
        salesperson_name,
        sales_territory,
        sales_channel,
        SUM(actual_sales_aed) AS actual_sales,
        SUM(target_sales_aed) AS target_sales,
        CASE
            WHEN SUM(target_sales_aed) > 0
            THEN SUM(actual_sales_aed) * 100.0
                 / SUM(target_sales_aed)
            ELSE 0
        END AS achievement_pct
    FROM dbo.Sales_Performance
    WHERE reporting_period_status = 'Valid Month'
      AND month < DATEFROMPARTS(
          YEAR(GETDATE()), MONTH(GETDATE()), 1
      )
    GROUP BY
        CAST(month AS DATE),
        salesperson_name,
        sales_territory,
        sales_channel
    ORDER BY sales_month;
    """

    try:

        df = load_data(DATABASE_BI, query)

        if df.empty:
            st.warning("No sales records available.")
        else:

            total_actual = df["actual_sales"].sum()
            total_target = df["target_sales"].sum()

            achievement = (
                total_actual / total_target * 100
                if total_target else 0
            )

            c1, c2, c3 = st.columns(3)

            c1.metric("Actual Sales", money(total_actual))
            c2.metric("Sales Target", money(total_target))
            c3.metric("Achievement", f"{achievement:.2f}%")

            st.divider()

            # TERRITORY PERFORMANCE

            st.subheader("Sales by Territory")

            territory = (
                df.groupby("sales_territory", as_index=False)
                [["actual_sales", "target_sales"]]
                .sum()
            )

            fig = px.bar(
                territory,
                x="sales_territory",
                y=["actual_sales", "target_sales"],
                barmode="group",
                title="Territory Actual Sales vs Target"
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            # SALES CHANNEL

            st.subheader("Sales by Channel")

            channel = (
                df.groupby("sales_channel", as_index=False)
                ["actual_sales"]
                .sum()
            )

            fig = px.pie(
                channel,
                names="sales_channel",
                values="actual_sales",
                hole=0.45
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            # SALESPERSON PERFORMANCE

            st.subheader("Salesperson Performance")

            salesperson = (
                df.groupby("salesperson_name", as_index=False)
                [["actual_sales", "target_sales"]]
                .sum()
            )

            salesperson["Achievement %"] = (
                salesperson["actual_sales"]
                / salesperson["target_sales"].replace(0, pd.NA)
                * 100
            )

            show_dataframe(salesperson.sort_values(
                "actual_sales",
                ascending=False
            ))

            recommendations = []
            territory["achievement_pct"] = (
                territory["actual_sales"] / territory["target_sales"].replace(0, pd.NA) * 100
            )
            valid_territories = territory.dropna(subset=["achievement_pct"])
            if not valid_territories.empty:
                weakest = valid_territories.sort_values("achievement_pct").iloc[0]
                recommendations.append(
                    f"Prioritise {weakest['sales_territory']} for a sales recovery review; its achievement is {weakest['achievement_pct']:.2f}% of target. Validate pipeline, conversion and account coverage before setting corrective actions."
                )
            salesperson_gaps = salesperson[salesperson["actual_sales"] < salesperson["target_sales"]]
            if not salesperson_gaps.empty:
                recommendations.append(
                    f"Review the {len(salesperson_gaps):,} salesperson records below target. Agree individual recovery plans and track progress in the next review cycle."
                )
            if achievement < 100:
                recommendations.append(
                    f"Overall achievement is {achievement:.2f}%. Calculate the remaining sales gap and assign measurable weekly targets to the responsible teams."
                )
            else:
                recommendations.append("Overall sales have met or exceeded target. Identify repeatable practices from high-performing territories and salespeople.")
            show_recommendations(recommendations)

    except Exception as e:
        show_error(e)


# ============================================================
# 8. ORDER FULFILMENT
# ============================================================

elif page == "Order Fulfilment":

    st.subheader("Order Fulfilment Analysis")

    status_query = """
    SELECT
        order_status,
        COUNT(*) AS order_count
    FROM dbo.Sales_Orders
    GROUP BY order_status
    ORDER BY order_count DESC;
    """

    overdue_query = """
    SELECT
        order_id,
        order_line_id,
        customer_name,
        salesperson_name,
        sales_territory,
        promised_delivery_date,
        order_status,
        DATEDIFF(
            DAY,
            promised_delivery_date,
            GETDATE()
        ) AS days_overdue
    FROM dbo.Sales_Orders
    WHERE promised_delivery_date < CAST(GETDATE() AS DATE)
      AND actual_delivery_date IS NULL
      AND order_status NOT IN ('Cancelled', 'Delivered')
    ORDER BY days_overdue DESC;
    """

    try:

        status = load_data(DATABASE_BI, status_query)
        overdue = load_data(DATABASE_BI, overdue_query)

        c1, c2, c3 = st.columns(3)

        c1.metric("Total Orders", number(status["order_count"].sum()))

        c2.metric(
            "Delayed Status",
            number(
                status.loc[
                    status["order_status"] == "Delayed",
                    "order_count"
                ].sum()
            )
        )

        c3.metric("Overdue Orders", number(len(overdue)))

        st.divider()

        st.subheader("Order Status Distribution")

        fig = px.bar(
            status,
            x="order_status",
            y="order_count",
            color="order_status",
            text_auto=True
        )

        polish_chart(fig)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

        st.subheader("Overdue Order Details")

        show_dataframe(overdue)

        recommendations = []
        overdue_count = len(overdue)
        delayed_count = int(status.loc[status["order_status"] == "Delayed", "order_count"].sum())
        if overdue_count:
            oldest = overdue.sort_values("days_overdue", ascending=False).iloc[0]
            recommendations.append(
                f"Start with the oldest overdue commitment: order {oldest['order_id']} for {oldest['customer_name']} is {int(oldest['days_overdue']):,} days overdue. Confirm the blocker, revised delivery date and accountable owner."
            )
            recommendations.append(
                f"Create a daily review queue for all {overdue_count:,} overdue orders. Contact the responsible salespeople and record a customer update and next action for each order."
            )
        if delayed_count:
            recommendations.append(
                f"Investigate the {delayed_count:,} orders currently marked Delayed by grouping the causes (for example, stock availability or logistics) before agreeing corrective actions."
            )
        if not recommendations:
            recommendations.append("No overdue or delayed orders are currently indicated. Continue monitoring promised delivery dates and order status changes.")
        show_recommendations(recommendations)

    except Exception as e:
        show_error(e)


# ============================================================
# 9. INVENTORY MANAGEMENT
# ============================================================

elif page == "Inventory Management":

    st.subheader("Inventory and Replenishment Analysis")

    inventory_query = """
    WITH LatestSnapshot AS
    (
        SELECT MAX(snapshot_date) AS snapshot_date
        FROM dbo.Inventory_Snapshot
    )

    SELECT
        i.snapshot_date,
        i.warehouse_id,
        i.warehouse_emirate,
        i.product_id,
        i.on_hand_qty,
        i.reserved_qty,
        i.available_qty,
        i.in_transit_qty,
        i.safety_stock_qty,
        i.inventory_value_aed,
        i.available_qty + i.in_transit_qty AS projected_stock,
        i.safety_stock_qty -
            i.available_qty -
            i.in_transit_qty AS replenishment_gap
    FROM dbo.Inventory_Snapshot i
    CROSS JOIN LatestSnapshot s
    WHERE i.snapshot_date = s.snapshot_date
      AND i.inventory_arithmetic_valid = 1
    ORDER BY replenishment_gap DESC;
    """

    try:

        inventory = load_data(DATABASE_BI, inventory_query)

        if inventory.empty:
            st.warning("No inventory data available.")
        else:

            shortages = inventory[
                inventory["projected_stock"]
                < inventory["safety_stock_qty"]
            ].copy()

            zero_stock = inventory[
                inventory["projected_stock"] == 0
            ]

            c1, c2, c3, c4 = st.columns(4)

            c1.metric(
                "Inventory Snapshot",
                pd.to_datetime(
                    inventory["snapshot_date"].iloc[0]
                ).strftime("%d %b %Y")
            )

            c2.metric(
                "Shortage Combinations",
                number(len(shortages))
            )

            c3.metric(
                "Total Replenishment Gap",
                number(shortages["replenishment_gap"].sum())
            )

            c4.metric(
                "Zero Projected Stock",
                number(len(zero_stock))
            )

            st.divider()

            # WAREHOUSE ANALYSIS

            st.subheader("Shortages by Warehouse Emirate")

            warehouse = (
                shortages.groupby("warehouse_emirate")
                ["replenishment_gap"]
                .sum()
                .reset_index()
            )

            fig = px.bar(
                warehouse,
                x="warehouse_emirate",
                y="replenishment_gap",
                text_auto=True,
                title="Replenishment Gap by Emirate"
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            # CRITICAL SHORTAGES

            st.subheader("Critical Product Shortages")

            top_shortages = shortages.sort_values(
                "replenishment_gap",
                ascending=False
            ).head(15)

            fig = px.bar(
                top_shortages,
                x="product_id",
                y="replenishment_gap",
                color="warehouse_emirate",
                title="Highest Replenishment Gaps"
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            st.subheader("Inventory Exception Details")

            show_dataframe(shortages.sort_values(
                "replenishment_gap",
                ascending=False
            ))

            recommendations = []
            if not zero_stock.empty:
                zero_list = ", ".join(
                    f"{row.product_id} ({row.warehouse_emirate})"
                    for row in zero_stock.head(5).itertuples()
                )
                recommendations.append(
                    f"Treat the {len(zero_stock):,} zero-projected-stock combinations as urgent. First review: {zero_list}. Confirm open demand and replenishment lead time before allocating stock."
                )
            if not shortages.empty:
                top = shortages.sort_values("replenishment_gap", ascending=False).iloc[0]
                recommendations.append(
                    f"Prioritise {top['product_id']} at {top['warehouse_emirate']} warehouse: projected stock is {int(top['projected_stock']):,} against safety stock of {int(top['safety_stock_qty']):,}, leaving a gap of {int(top['replenishment_gap']):,} units."
                )
                recommendations.append(
                    f"Plan replenishment against the total gap of {int(shortages['replenishment_gap'].sum()):,} units. Check incoming stock first and avoid duplicating existing purchase or transfer orders."
                )
            else:
                recommendations.append("All valid records in the latest snapshot are at or above safety stock. Continue monitoring demand, incoming stock and safety-stock levels.")
            show_recommendations(recommendations)

    except Exception as e:
        show_error(e)


# ============================================================
# 10. AFTER-SALES SERVICE
# ============================================================

elif page == "After-Sales Service":

    st.subheader("After-Sales Service Analysis")

    ticket_query = """
    SELECT
        ticket_id,
        emirate,
        service_team,
        issue_type,
        priority,
        sla_hours,
        opened_at,
        closed_at,
        ticket_status,
        resolution_hours
    FROM dbo.After_Sales_Tickets;
    """

    try:

        tickets = load_data(DATABASE_BI, ticket_query)

        if tickets.empty:
            st.warning("No after-sales tickets available.")
        else:

            unresolved = tickets[
                tickets["ticket_status"].isin(
                    ["Open", "In Progress"]
                )
            ]

            p1 = unresolved[
                unresolved["priority"] == "P1"
            ]

            c1, c2, c3, c4 = st.columns(4)

            c1.metric("Total Tickets", number(len(tickets)))
            c2.metric("Unresolved Tickets", number(len(unresolved)))
            c3.metric("Unresolved P1 Tickets", number(len(p1)))

            # SLA BREACH CALCULATION

            now = pd.Timestamp.now()

            opened = pd.to_datetime(
                tickets["opened_at"], errors="coerce"
            )

            closed = pd.to_datetime(
                tickets["closed_at"], errors="coerce"
            )

            sla = pd.to_numeric(
                tickets["sla_hours"], errors="coerce"
            )

            resolution = pd.to_numeric(
                tickets["resolution_hours"], errors="coerce"
            )

            open_breach = (
                tickets["ticket_status"].isin(
                    ["Open", "In Progress"]
                )
                & opened.notna()
                & sla.notna()
                & ((now - opened).dt.total_seconds() / 3600 > sla)
            )

            closed_breach = (
                (tickets["ticket_status"] == "Closed")
                & resolution.notna()
                & sla.notna()
                & (resolution > sla)
            )

            breached = open_breach | closed_breach

            c4.metric("SLA Breached Tickets", number(breached.sum()))

            st.divider()

            # TICKET STATUS

            st.subheader("Ticket Status Distribution")

            status = (
                tickets.groupby("ticket_status")
                .size()
                .reset_index(name="ticket_count")
            )

            fig = px.pie(
                status,
                names="ticket_status",
                values="ticket_count",
                hole=0.45
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            # ISSUE TYPES

            st.subheader("Most Common Service Issues")

            issues = (
                tickets.groupby("issue_type")
                .size()
                .reset_index(name="ticket_count")
                .sort_values("ticket_count", ascending=False)
            )

            fig = px.bar(
                issues,
                x="issue_type",
                y="ticket_count",
                text_auto=True
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            # PRIORITY ANALYSIS

            st.subheader("Ticket Priority")

            priority = (
                tickets.groupby("priority")
                .size()
                .reset_index(name="ticket_count")
            )

            fig = px.bar(
                priority,
                x="priority",
                y="ticket_count",
                color="priority",
                text_auto=True
            )

            polish_chart(fig)
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False, "responsive": True})

            st.subheader("Unresolved Ticket Details")

            show_dataframe(unresolved)

            recommendations = []
            if not p1.empty:
                recommendations.append(
                    f"Escalate the {len(p1):,} unresolved P1 tickets to the service manager. Assign a named owner and confirm the next customer update and resolution plan."
                )
            if int(breached.sum()):
                recommendations.append(
                    f"Review the {int(breached.sum()):,} tickets identified as SLA-breached. Separate open-ticket breaches from closed-ticket breaches and address recurring process delays."
                )
            if not issues.empty:
                top_issue = issues.iloc[0]
                recommendations.append(
                    f"Investigate the most frequently recorded issue type, {top_issue['issue_type']} ({int(top_issue['ticket_count']):,} tickets), to identify whether training, parts availability or a process improvement could reduce repeat cases."
                )
            if not recommendations:
                recommendations.append("No unresolved P1 tickets or SLA breaches are indicated by the current data. Continue routine service-level monitoring.")
            show_recommendations(recommendations)

    except Exception as e:
        show_error(e)


# ============================================================
# 11. AI MANAGEMENT REPORT
# ============================================================

elif page == "AI Management Report":

    st.subheader("AI-Generated Operations Management Report")

    st.caption(
        "Latest management report generated by the n8n "
        "Operations Reporting workflow."
    )

    try:

        report_query = """
        SELECT TOP (1)
            report_id,
            report_html,
            generated_at
        FROM dbo.Operations_Reports
        ORDER BY generated_at DESC, report_id DESC;
        """

        report = load_data(
            DATABASE_ACTIONS,
            report_query
        )

        if report.empty:

            st.warning(
                "No AI management report has been saved yet."
            )

        else:

            report_row = report.iloc[0]

            st.caption(
                "Generated: "
                + str(report_row["generated_at"])
            )

            components.html(
                str(report_row["report_html"]),
                height=1100,
                scrolling=True
            )

    except Exception as e:
        show_error(e)

    st.divider()

    st.subheader("Automated Follow-up Tasks")

    try:

        tasks_query = """
        SELECT
            task_id,
            order_id,
            order_line_id,
            customer_name,
            salesperson_name,
            sales_territory,
            promised_delivery_date,
            task_description,
            priority,
            task_status,
            created_at
        FROM dbo.Follow_Up_Tasks
        ORDER BY created_at DESC;
        """

        tasks = load_data(
            DATABASE_ACTIONS,
            tasks_query
        )

        st.metric(
            "Total Follow-up Tasks",
            number(len(tasks))
        )

        show_dataframe(tasks)

        pending_count = 0
        if not tasks.empty and "task_status" in tasks.columns:
            pending_count = int(tasks["task_status"].astype(str).str.lower().isin(["pending", "open", "in progress"]).sum())
        report_actions = []
        if pending_count:
            report_actions.append(
                f"Review and assign owners to the {pending_count:,} follow-up tasks still marked Pending, Open or In Progress. Update task status after each action is completed."
            )
        if not report.empty:
            report_actions.append(
                "Use the latest AI report as the management review agenda: assign an owner and due date to each recommendation, then track completion at the next daily review."
            )
        else:
            report_actions.append("Run the n8n Operations Reporting workflow and verify that the generated report is saved before using this page for management review.")
        show_recommendations(report_actions, heading="Management Follow-through")

    except Exception as e:
        show_error(e)


# ============================================================
# 12. FOOTER
# ============================================================

st.divider()

st.markdown("""
<div class="midea-footer">
    MIDEA UAE OPERATIONS MANAGEMENT • SQL SERVER • STREAMLIT • N8N • AI<br>
    Business data is retrieved from the connected SQL Server databases.
</div>
""", unsafe_allow_html=True)
