import logging
import os
import matplotlib
matplotlib.use("Agg")  # Only saves images; safe to use off the UI thread
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

HEATMAP_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "eda_correlation_heatmap.png")


def load_csv(file_path):
    try:
        return pd.read_csv(file_path)
    except UnicodeDecodeError:
        return pd.read_csv(file_path, encoding="cp1252")  # Typical of Excel exports


def perform_eda(file_path):
    """Performs basic Exploratory Data Analysis (EDA) on a CSV file and returns a summary."""
    if not file_path.lower().endswith(".csv"):
        return "⚠️ Unsupported file type. Please choose a CSV file."

    try:
        df = load_csv(file_path)
        numeric_df = df.select_dtypes(include=["number"])
        if numeric_df.empty:
            return "⚠️ No numeric data available for EDA."

        # One row per column, which stays readable however many columns there are
        summary = numeric_df.describe().T.round(2).to_string()
        missing_values = df.isnull().sum().to_string()

        size = max(6, min(20, len(numeric_df.columns)))
        fig, ax = plt.subplots(figsize=(size * 1.2, size))
        try:
            sns.heatmap(numeric_df.corr(), annot=True, cmap="coolwarm", fmt=".2f", vmin=-1, vmax=1, ax=ax)
            ax.set_title("Correlation Heatmap")
            fig.tight_layout()
            fig.savefig(HEATMAP_PATH)
        finally:
            plt.close(fig)

        return (
            f"📊 EDA Summary ({len(df)} rows, {len(df.columns)} columns):\n\n{summary}\n\n"
            f"🔍 Missing Values:\n{missing_values}\n\n"
            f"📌 Correlation heatmap saved as:\n{HEATMAP_PATH}"
        )
    except Exception as e:
        logging.exception("EDA failed")
        return f"⚠️ Error processing EDA: {e}"
