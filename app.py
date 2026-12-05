import streamlit as st
import pandas as pd
from pathlib import Path

P = Path(__file__).parent
st.set_page_config(page_title="AI Pharmacovigilance", page_icon="🏥", layout="wide")

@st.cache_data
def load_csv(name, modified):
    return pd.read_csv(P / name)

def read_csv(name):
    path = P / name
    return load_csv(name, path.stat().st_mtime) if path.is_file() else None

def show_image(name):
    path = P / name
    if path.is_file():
        st.image(str(path))

m = read_csv("metrics.csv")
t = read_csv("trend.csv")
q = read_csv("review_queue.csv")
summary = read_csv("signal_summary.csv")

st.title("AI Pharmacovigilance Dashboard")
st.markdown("### FDA FAERS/AEMS Drug Safety Signal Detection")
st.warning("Research use only. Statistical reporting flags do not establish causation or provide clinical advice. Model scores estimate next-year statistical flags, not clinical risk.")
st.info("Current experiment: 91 quarters acquired (2004 Q1–2026 Q3), eligible analytical records from 2012–2026 Q3. Historical coverage before 2012 is unresolved; 2012 coverage is incomplete and 2026 is a partial year.")

if m is None or t is None:
    st.error("Missing metrics.csv or trend.csv. Upload the original analytical results beside app.py.")
    st.stop()

page = st.selectbox("Project Navigation", ["Overview", "Model Performance", "Reporting Trends", "Safety Signal Explorer", "Explainable AI", "Project Information"], key="project_navigation")

if page == "Overview":
    st.header("Project Overview")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Eligible report-year records", f"{int(t.reports.sum()):,}")
    c2.metric("Loaded review candidates", f"{len(q):,}" if q is not None else "Not uploaded")
    c3.metric("ML algorithms", len(m))
    c4.metric("Analyzed years", f"{t.yr.min()}–{t.yr.max()}")
    best = m.loc[m.roc_auc.idxmax()]
    st.write(f"Highest ROC-AUC: {best['model']} ({best['roc_auc']:.4f})")
    st.subheader("Machine learning comparison")
    st.dataframe(m.round(4), hide_index=True)
    if summary is not None:
        st.subheader("Statistical safety signal summary")
        st.dataframe(summary, hide_index=True)

elif page == "Model Performance":
    st.header("Random Forest vs XGBoost")
    metric_columns = [c for c in ["accuracy","roc_auc","pr_auc","f1","precision","recall"] if c in m.columns]
    st.dataframe(m.round(4), hide_index=True)
    st.bar_chart(m.set_index("model")[metric_columns])
    show_image("model_comparison.png")
    st.caption("Held-out 2024 features and 2025 statistical labels; bounded training and test samples. pr_auc is average precision.")

elif page == "Reporting Trends":
    st.header("Annual FDA reporting trends")
    years = sorted(t.yr.unique().tolist())
    first, last = st.select_slider("Select year range", options=years, value=(years[0], years[-1]))
    filtered = t[t.yr.between(first,last)]
    st.line_chart(filtered.set_index("yr")[["reports"]])
    st.dataframe(filtered, hide_index=True)
    if summary is not None:
        st.bar_chart(summary[summary.yr.between(first,last)].set_index("yr")[["detected_flags"]])
    show_image("report_trend.png")
    show_image("annual_safety_flags.png")
    st.caption("The complete_year column describes quarter availability, not validated analytical completeness. Counts are not incidence rates.")

elif page == "Explainable AI":
    st.header("Explainable AI (XAI)")
    st.caption("Verified offline TreeSHAP results from 1,000 held-out 2024 records, seed 42. No retraining.")
    importance = read_csv("xai/feature_importance.csv")
    examples = read_csv("xai/shap_examples.csv")
    validation = read_csv("xai/xai_validation.csv")
    if importance is None or examples is None or validation is None:
        st.warning("XAI result files missing.")
    else:
        model = st.selectbox("Model", ["Random Forest", "XGBoost"])
        selected = importance[importance.model == model]
        unit = selected.shap_unit.iloc[0]
        st.subheader("Native feature importance")
        st.bar_chart(selected.set_index("feature")[["native_importance"]])
        st.subheader("Global TreeSHAP importance")
        st.caption("Mean absolute SHAP value, " + unit + ". Compare rankings within each model, not magnitudes across models.")
        st.bar_chart(selected.set_index("feature")[["mean_abs_shap"]])
        st.dataframe(selected.sort_values("mean_abs_shap", ascending=False), hide_index=True)
        st.subheader("Individual prediction explanation")
        example = st.selectbox("Held-out example by model score", ["low", "median", "high"], index=1)
        row = examples[(examples.model == model) & (examples.example == example)]
        st.metric("Model score for future statistical flag", f"{row.score.iloc[0]:.4f}")
        st.write(f"Baseline: {row.base_value.iloc[0]:.5f}; output: {row.model_output.iloc[0]:.5f} ({unit})")
        st.bar_chart(row.set_index("feature")[["shap_value"]])
        st.dataframe(row[["feature", "feature_value", "shap_value"]], hide_index=True)
        st.subheader("Validation")
        st.dataframe(validation, hide_index=True)
        st.caption("Positive SHAP raises the explained output; negative lowers it. XGBoost uses log-odds, Random Forest probability. Correlated ROR/PRR/count features can share attribution. Statistical flags are not causal or clinical risk estimates. Results apply to the original model, not a corrected historical experiment.")

elif page == "Safety Signal Explorer":
    st.header("Drug safety signal explorer")
    st.caption("2025 review queue: up to 100,000 pairs selected by ROR lower confidence bound. Not a list of confirmed adverse reactions.")
    if q is None:
        st.warning("Upload the original review_queue.csv to the repository root to enable this page.")
    else:
        search = st.text_input("Search drug or adverse reaction")
        rank = st.selectbox("Ranking method", ["XGBoost","Random Forest","ror_lower","ror","prr","a"])
        flagged = st.checkbox("Statistical flags only")
        minimum = st.number_input("Minimum number of reports", min_value=3, value=3, step=1)
        filtered = q[q.a >= minimum]
        if search:
            filtered = filtered[filtered.drug.str.contains(search,case=False,regex=False,na=False) | filtered.reaction.str.contains(search,case=False,regex=False,na=False)]
        if flagged:
            filtered = filtered[filtered.flag == 1]
        filtered = filtered.sort_values(rank,ascending=False)
        st.metric("Matching review candidates", f"{len(filtered):,}")
        st.dataframe(filtered.head(1000), hide_index=True)
        if not filtered.empty:
            top = filtered.head(15).copy()
            top["Drug - Reaction"] = top.drug.astype(str) + " | " + top.reaction.astype(str)
            st.bar_chart(top.set_index("Drug - Reaction")[[rank]])
        st.download_button("Download filtered results", filtered.to_csv(index=False), "filtered_safety_signals.csv", "text/csv")
    show_image("top_safety_signals.png")

else:
    st.header("About this project")
    st.markdown("""
**Data:** FDA FAERS/AEMS quarterly spontaneous reports.  
**Pipeline:** Kaggle, DuckDB, Pandas and Parquet.  
**Models:** Random Forest and XGBoost.  
**Statistical methods:** reporting odds ratio (ROR), proportional reporting ratio (PRR), and ROR lower confidence bound.  
**Target:** future statistical reporting flag, not confirmed regulatory warning.  
**Limitations:** historical parsing coverage, incomplete reporting, confounding, repeated cases across years, and absence of exposure denominators. The model comparison is based on a bounded temporal test set. Human review and independent evidence are necessary.
""")
    st.markdown("[Original Kaggle notebook](https://www.kaggle.com/code/mayur4373/drug-s-safety-new)")

st.divider()
st.caption("AI Pharmacovigilance Research Project | Random Forest + XGBoost | FDA FAERS/AEMS")
