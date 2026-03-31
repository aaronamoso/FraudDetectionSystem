import streamlit as st
import pandas as pd
import plotly.express as px
from fraud_detector import FraudDetector

# THIS FILE ACTS LIKE THE FRONTEND (UI) OF ALL DATA RETRIEVAL/INFORMATION
# CONSTANTS
VERDICT_COLORS = {
    'safe': '#1D9E75',
    'FLAGGED': '#E24B4A',
    'FLAGGED (blacklist)': '#993C1D'
}

SCORE_COLORS = ['#1D9E75', '#EF9F27', '#E24B4A']

# PAGE CONFIGURATIONS
st.set_page_config(
    page_title="Fraud Detection System",
    page_icon="[*]",
    layout="wide"
)

st.title("Real-Time Credit Card Fraud Detection")
st.caption("CPSC 3620 — Data Structures & Algorithms Project")


# LOAD DATA
@st.cache_data(ttl=3600)
def load_data():
    # Load random sample of transaction data (cached for 1 hour).
    full_dataset = pd.read_csv('train_transaction.csv')
    transaction_data = full_dataset.sample(
        n=1500, random_state=None).reset_index(drop=True)
    transaction_data = transaction_data[['card1', 'TransactionAmt',
                                         'TransactionDT', 'addr1', 'isFraud']].dropna()
    return transaction_data


@st.cache_data(ttl=3600)
def run_detector(transaction_data):
    # Run fraud detection engine (cached for 1 hour).
    detector = FraudDetector(transaction_data)
    detection_results = detector.run()
    return detection_results


with st.spinner("[*] Analyzing fraud patterns..."):
    transaction_data = load_data()
    detection_results = run_detector(transaction_data)


# SIDEBAR — controls
st.sidebar.header("Controls")
min_amount = st.sidebar.slider(
    "Min transaction amount ($)", 0, 2000, 0
)
show_only_flagged = st.sidebar.checkbox("Show flagged only", False)

filtered = detection_results[detection_results['amount'] >= min_amount]
if show_only_flagged:
    filtered = filtered[filtered['verdict'] != 'safe']


# TOP METRICS ROW
total_transactions = len(detection_results)
flagged_transactions = len(
    detection_results[detection_results['verdict'] != 'safe'])
actual_frauds = len(detection_results[detection_results['actual'] == 'fraud'])
safe_transactions = total_transactions - flagged_transactions

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
metric_col1.metric("Total Scanned",    f"{total_transactions:,}")
metric_col2.metric("Flagged",          f"{flagged_transactions:,}",
                   delta=f"{flagged_transactions/total_transactions*100:.1f}%")
metric_col3.metric("Actual Frauds",    f"{actual_frauds:,}")
metric_col4.metric("Safe Transactions", f"{safe_transactions:,}")

st.divider()


# ROW 1 — Pie chart + Bar chart
verdict_column, histogram_column = st.columns(2)

with verdict_column:
    st.subheader("Transaction verdicts")
    verdict_counts = detection_results['verdict'].value_counts().reset_index()
    verdict_counts.columns = ['verdict', 'count']
    verdict_pie_chart = px.pie(
        verdict_counts,
        names='verdict',
        values='count',
        color='verdict',
        color_discrete_map=VERDICT_COLORS
    )
    verdict_pie_chart.update_traces(
        textposition='inside', textinfo='percent+label')
    st.plotly_chart(verdict_pie_chart, use_container_width=True)

with histogram_column:
    st.subheader("Transaction amount distribution")
    amount_histogram = px.histogram(
        detection_results,
        x='amount',
        color='verdict',
        nbins=50,
        color_discrete_map=VERDICT_COLORS,
        labels={
            'amount': 'Transaction Amount ($)', 'count': 'Number of Transactions'}
    )
    st.plotly_chart(amount_histogram, use_container_width=True)

st.divider()


# ROW 2 — Timeline of flags
st.subheader("Fraud flags over time")
flag_timeline = detection_results.copy()
flag_timeline['flagged_num'] = (flag_timeline['verdict'] != 'safe').astype(int)
flag_timeline['cumulative_flags'] = flag_timeline['flagged_num'].cumsum()

cumulative_flags_line_chart = px.line(
    flag_timeline.reset_index(),
    x='index',
    y='cumulative_flags',
    labels={'index': 'Transaction #', 'cumulative_flags': 'Cumulative flags'},
    color_discrete_sequence=['#E24B4A']
)
cumulative_flags_line_chart.update_layout(showlegend=False)
st.plotly_chart(cumulative_flags_line_chart, use_container_width=True)

st.divider()


# Anomaly Score Distribution
st.subheader("Anomaly score distribution")

anomaly_score_histogram = px.histogram(
    detection_results,
    x='anomaly_score',
    color='verdict',
    nbins=20,
    color_discrete_map=VERDICT_COLORS,
    labels={'anomaly_score': 'Anomaly score (0–100)', 'count': 'Transactions'}
)
anomaly_score_histogram.add_vline(x=40, line_dash="dash", line_color="gray",
                                  annotation_text="Flag threshold (40)",
                                  annotation_position="top right")
st.plotly_chart(anomaly_score_histogram, use_container_width=True)

# Top 10 Riskiest Cards
st.subheader("Top 10 riskiest cards")

risky_cards_summary = (
    detection_results.groupby('card')
    .agg(
        max_score=('anomaly_score', 'max'),
        total_transactions=('amount', 'count'),
        total_amount=('amount', 'sum'),
        confirmed_frauds=('actual', lambda x: (x == 'fraud').sum())
    )
    .sort_values('max_score', ascending=False)
    .head(10)
    .reset_index()
)
risky_cards_summary.columns = ['Card ID', 'Max Score', 'Transactions',
                               'Total Amount ($)', 'Confirmed Frauds']

risky_cards_bar_chart = px.bar(
    risky_cards_summary,
    x='Card ID',
    y='Max Score',
    color='Max Score',
    color_continuous_scale=SCORE_COLORS,
    text='Max Score',
    labels={'Max Score': 'Anomaly score'}
)
risky_cards_bar_chart.update_traces(textposition='outside')
risky_cards_bar_chart.update_layout(
    coloraxis_showscale=False, showlegend=False)
st.plotly_chart(risky_cards_bar_chart, use_container_width=True)

st.dataframe(risky_cards_summary, use_container_width=True)


# Live Score Checker - Select inputs that clearly deonstrate underlying DSA
st.divider()
st.subheader("Live transaction scorer")
st.caption("Simulate a new transaction and see the anomaly score instantly")

amount_input_col, velocity_input_col, cluster_input_col = st.columns(3)
with amount_input_col:
    simulated_amount = st.number_input("Transaction amount ($)", 0, 5000, 150)
with velocity_input_col:
    simulated_velocity_flag = st.selectbox("Velocity flag?", ["No", "Yes"])
with cluster_input_col:
    simulated_cluster_flag = st.selectbox("Graph cluster flag?", ["No", "Yes"])

velocity_present = simulated_velocity_flag == "Yes"
cluster_present = simulated_cluster_flag == "Yes"
simulated_score = 0
if velocity_present:
    simulated_score += 40
if cluster_present:
    simulated_score += 35
if simulated_amount > 1000:
    simulated_score += 25
elif simulated_amount > 500:
    simulated_score += 15
elif simulated_amount > 200:
    simulated_score += 5
simulated_score = min(simulated_score, 100)

if simulated_score >= 75:
    st.error(
        f"Anomaly score: **{simulated_score}/100** — HIGH RISK. Transaction should be blocked.")
elif simulated_score >= 40:
    st.warning(
        f"Anomaly score: **{simulated_score}/100** — MEDIUM RISK. Flag for review.")
else:
    st.success(
        f"Anomaly score: **{simulated_score}/100** — LOW RISK. Transaction approved.")

score_bar = px.bar(
    x=['Score', 'Remaining'],
    y=[simulated_score, 100 - simulated_score],
    color=['Score', 'Remaining'],
    color_discrete_map={
        'Score': '#E24B4A' if simulated_score >= 40 else '#1D9E75',
        'Remaining': '#D3D1C7'
    },
    orientation='v'
)
score_bar.update_layout(
    showlegend=False,
    height=200,
    yaxis=dict(range=[0, 100], title='Score'),
    xaxis=dict(title='')
)
st.plotly_chart(score_bar, use_container_width=True)
st.divider()


# ROW 3 — Raw transaction table
st.subheader(f"Transaction log ({len(filtered):,} records)")


def color_verdict(val):
    if val == 'FLAGGED' or val == 'FLAGGED (blacklist)':
        return 'background-color: #FCEBEB; color: #791F1F; font-weight: bold'
    return 'background-color: #EAF3DE; color: #27500A'


display_df = filtered[['card', 'amount', 'verdict', 'actual']].copy()
display_df.columns = ['Card ID', 'Amount ($)', 'Verdict', 'Actual Label']

st.dataframe(
    display_df.style.applymap(color_verdict, subset=['Verdict']),
    use_container_width=True,
    height=350
)


# FOOTER — DS used
st.divider()
st.caption("Data structures used: Sliding Window (velocity detection) · Hash Map (blacklist lookup) · Graph + BFS (account cluster detection)")
