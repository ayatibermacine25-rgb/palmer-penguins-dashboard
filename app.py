import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ---------------------------------------------------------
# Palmer Penguins Dashboard
# Data source: Palmer Penguins project
# ---------------------------------------------------------
st.set_page_config(
    page_title="Palmer Penguins | Data Dashboard",
    page_icon="🐧",
    layout="wide",
    initial_sidebar_state="expanded"
)

DATA_URL = (
    "https://raw.githubusercontent.com/allisonhorst/"
    "palmerpenguins/main/inst/extdata/penguins.csv"
)

st.markdown("""
<style>
    .main {background-color: #F7FAFC;}
    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E6EDF3;
        padding: 16px 18px;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(30, 60, 90, 0.04);
    }
    .hero {
        padding: 24px 28px;
        border-radius: 18px;
        background: linear-gradient(110deg, #DDF4F1 0%, #FDF3D4 100%);
        margin-bottom: 18px;
    }
    .hero h1 {color: #173B4D; margin-bottom: 4px;}
    .hero p {color: #496575; font-size: 1.02rem; margin-bottom: 0;}
    .section-note {color: #607482; font-size: 0.92rem;}
</style>
""", unsafe_allow_html=True)


@st.cache_data(show_spinner="Loading Palmer Penguins dataset...")
def load_data():
    data = pd.read_csv(DATA_URL)
    return data


try:
    raw_df = load_data()
except Exception as exc:
    st.error("Could not load the Palmer Penguins dataset.")
    st.write("Check your internet connection and try again.")
    st.exception(exc)
    st.stop()

required_columns = [
    "species", "island", "bill_length_mm", "bill_depth_mm",
    "flipper_length_mm", "body_mass_g", "sex", "year"
]
missing_columns = [col for col in required_columns if col not in raw_df.columns]
if missing_columns:
    st.error(f"Dataset columns are missing: {missing_columns}")
    st.stop()

# Follow the TP3 preparation logic: remove exact duplicates,
# then keep complete cases for physical measurements and species.
clean_df = raw_df.drop_duplicates().copy()
measurement_cols = [
    "bill_length_mm", "bill_depth_mm", "flipper_length_mm", "body_mass_g"
]
analysis_df = clean_df.dropna(subset=measurement_cols + ["species"]).copy()
sex_df = analysis_df.dropna(subset=["sex"]).copy()
analysis_df["body_mass_kg"] = analysis_df["body_mass_g"] / 1000

species_order = ["Adelie", "Chinstrap", "Gentoo"]
analysis_df["species"] = pd.Categorical(
    analysis_df["species"], categories=species_order, ordered=True
)
sex_df["species"] = pd.Categorical(
    sex_df["species"], categories=species_order, ordered=True
)

# ---------------- Sidebar filters ----------------
st.sidebar.markdown("# 🐧 Dashboard Filters")
st.sidebar.caption("Filter the observations displayed across the dashboard.")

species_options = [s for s in species_order if s in analysis_df["species"].astype(str).unique()]
selected_species = st.sidebar.multiselect(
    "Penguin species",
    options=species_options,
    default=species_options
)

island_options = sorted(analysis_df["island"].dropna().unique().tolist())
selected_islands = st.sidebar.multiselect(
    "Island",
    options=island_options,
    default=island_options
)

sex_options = sorted(analysis_df["sex"].dropna().unique().tolist())
selected_sexes = st.sidebar.multiselect(
    "Recorded sex",
    options=sex_options,
    default=sex_options
)

year_options = sorted(analysis_df["year"].dropna().unique().tolist())
selected_years = st.sidebar.multiselect(
    "Observation year",
    options=year_options,
    default=year_options
)

filtered = analysis_df[
    analysis_df["species"].astype(str).isin(selected_species)
    & analysis_df["island"].isin(selected_islands)
    & analysis_df["year"].isin(selected_years)
].copy()

filtered_sex = filtered[filtered["sex"].isin(selected_sexes)].copy()

if filtered.empty:
    st.warning("No observations match the selected filters. Change the filters in the sidebar.")
    st.stop()

# ---------------- Header ----------------
st.markdown("""
<div class="hero">
    <h1>🐧 Palmer Penguins Dashboard</h1>
    <p>Interactive exploration of penguin species, physical measurements,
    group differences and statistical relationships.</p>
</div>
""", unsafe_allow_html=True)

st.caption(
    "Data source: Palmer Penguins project • Analysis follows the documented "
    "complete-case preparation approach used in the TP3 notebook."
)

# ---------------- KPI cards ----------------
st.markdown("### Overview")
c1, c2, c3, c4 = st.columns(4)
c1.metric("Penguin observations", f"{len(filtered):,}")
c2.metric("Species represented", f"{filtered['species'].nunique()}")
c3.metric("Islands represented", f"{filtered['island'].nunique()}")
c4.metric("Average body mass", f"{filtered['body_mass_g'].mean():,.0f} g")

c5, c6, c7, c8 = st.columns(4)
c5.metric("Average flipper length", f"{filtered['flipper_length_mm'].mean():.1f} mm")
c6.metric("Average bill length", f"{filtered['bill_length_mm'].mean():.1f} mm")
c7.metric("Average bill depth", f"{filtered['bill_depth_mm'].mean():.1f} mm")
c8.metric("Missing values in source", f"{int(raw_df.isna().sum().sum())}")

st.divider()

# ---------------- Tabs ----------------
tab_overview, tab_species, tab_measurements, tab_relationships, tab_quality = st.tabs([
    "📊 Overview",
    "🐧 Species Analysis",
    "📏 Measurements",
    "🔗 Relationships",
    "🧹 Data Quality"
])

with tab_overview:
    left, right = st.columns(2)

    with left:
        species_counts = (
            filtered["species"].astype(str).value_counts()
            .reindex(species_order).dropna().reset_index()
        )
        species_counts.columns = ["Species", "Observations"]
        fig = px.pie(
            species_counts, names="Species", values="Observations",
            hole=0.55, title="Distribution by species"
        )
        fig.update_layout(legend_title_text="Species", margin=dict(t=55, b=10))
        st.plotly_chart(fig, use_container_width=True)

    with right:
        island_counts = filtered["island"].value_counts().reset_index()
        island_counts.columns = ["Island", "Observations"]
        fig = px.bar(
            island_counts, x="Island", y="Observations",
            color="Island", title="Observations by island",
            text="Observations"
        )
        fig.update_layout(showlegend=False, margin=dict(t=55, b=10))
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Dataset preview")
    st.dataframe(filtered.head(15), use_container_width=True, hide_index=True)

with tab_species:
    st.markdown("#### Compare physical measurements across species")
    metric = st.selectbox(
        "Choose a measurement",
        options=measurement_cols,
        format_func=lambda x: {
            "bill_length_mm": "Bill length (mm)",
            "bill_depth_mm": "Bill depth (mm)",
            "flipper_length_mm": "Flipper length (mm)",
            "body_mass_g": "Body mass (g)"
        }[x]
    )

    species_summary = (
        filtered.groupby("species", observed=True)[metric]
        .agg(["mean", "median", "count"]).reset_index()
    )
    species_summary["species"] = species_summary["species"].astype(str)

    left, right = st.columns(2)
    with left:
        fig = px.bar(
            species_summary, x="species", y="mean", color="species",
            text_auto=".1f", title=f"Mean {metric.replace('_', ' ')} by species",
            labels={"species": "Species", "mean": f"Mean {metric}"}
        )
        fig.update_layout(showlegend=False)
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.box(
            filtered, x=filtered["species"].astype(str), y=metric,
            color=filtered["species"].astype(str), points="outliers",
            title=f"Distribution of {metric.replace('_', ' ')}",
            labels={"x": "Species", "y": metric}
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Summary by species")
    st.dataframe(
        filtered.groupby("species", observed=True)[measurement_cols]
        .agg(["count", "mean", "median", "std"]).round(2),
        use_container_width=True
    )

with tab_measurements:
    left, right = st.columns(2)

    with left:
        fig = px.histogram(
            filtered, x="body_mass_g", color=filtered["species"].astype(str),
            nbins=20, marginal="box", opacity=0.75,
            title="Body mass distribution",
            labels={"body_mass_g": "Body mass (g)", "color": "Species"}
        )
        st.plotly_chart(fig, use_container_width=True)

    with right:
        fig = px.scatter(
            filtered, x="bill_length_mm", y="bill_depth_mm",
            color=filtered["species"].astype(str),
            hover_data=["island", "sex", "body_mass_g"],
            title="Bill length versus bill depth",
            labels={
                "bill_length_mm": "Bill length (mm)",
                "bill_depth_mm": "Bill depth (mm)",
                "color": "Species"
            }
        )
        st.plotly_chart(fig, use_container_width=True)

    st.markdown("#### Compare recorded sex")
    if filtered_sex.empty:
        st.info("No observations remain for the selected sex filters.")
    else:
        sex_summary = (
            filtered_sex.groupby("sex")[measurement_cols]
            .mean().round(2).reset_index()
        )
        fig = px.bar(
            sex_summary, x="sex", y="body_mass_g", color="sex",
            title="Average body mass by recorded sex",
            labels={"sex": "Recorded sex", "body_mass_g": "Mean body mass (g)"}
        )
        st.plotly_chart(fig, use_container_width=True)

with tab_relationships:
    corr = filtered[measurement_cols].corr(method="pearson")
    fig = px.imshow(
        corr, text_auto=".2f", aspect="auto",
        color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
        title="Pearson correlation matrix"
    )
    st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(
        filtered, x="flipper_length_mm", y="body_mass_g",
        color=filtered["species"].astype(str),
        trendline="ols",
        hover_data=["island", "sex", "year"],
        title="Flipper length and body mass",
        labels={
            "flipper_length_mm": "Flipper length (mm)",
            "body_mass_g": "Body mass (g)",
            "color": "Species"
        }
    )
    st.plotly_chart(fig, use_container_width=True)

    r = filtered["flipper_length_mm"].corr(filtered["body_mass_g"])
    st.info(
        f"Pearson correlation between flipper length and body mass: **{r:.3f}**. "
        "Correlation describes a linear association; it does not establish causation."
    )

with tab_quality:
    st.markdown("#### Data quality summary")
    q1, q2, q3 = st.columns(3)
    q1.metric("Original rows", f"{len(raw_df):,}")
    q2.metric("Exact duplicates removed", f"{len(raw_df) - len(clean_df):,}")
    q3.metric("Rows in measurement analysis", f"{len(analysis_df):,}")

    missing_audit = pd.DataFrame({
        "Missing count": raw_df.isna().sum(),
        "Missing percentage (%)": (raw_df.isna().mean() * 100).round(2)
    }).sort_values("Missing count", ascending=False)

    st.markdown("**Missing values by variable (original dataset)**")
    st.dataframe(missing_audit, use_container_width=True)

    retention = len(analysis_df) / len(raw_df) * 100 if len(raw_df) else 0
    st.metric("Complete-case retention rate", f"{retention:.1f}%")

    st.markdown(
        "The dashboard preserves the original downloaded data in memory. "
        "Exact duplicates are removed from the working copy, and rows missing "
        "required physical measurements or species are excluded from measurement "
        "analysis. Missing sex is excluded only from sex-specific comparisons. "
        "Potential outliers are not automatically deleted."
    )

# ---------------- Footer ----------------
st.divider()
st.markdown(
    "<div style='text-align:center;color:#718096;font-size:0.85rem;'>"
    "Palmer Penguins • Exploratory Data Analysis • Data Science TP3"
    "</div>",
    unsafe_allow_html=True
)
