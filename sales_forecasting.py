
import numpy as np
import pandas as pd

from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def prepare_monthly_series(df, target="Revenue", product=None):
    """Convert transaction data into a monthly time series."""

    if df is None or df.empty:
        raise ValueError("No dataset available.")

    required = ["Date", "Product", "Revenue", "Quantity"]
    missing = [col for col in required if col not in df.columns]

    if missing:
        raise ValueError(f"Missing columns: {missing}")

    data = df.copy()
    data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
    data[target] = pd.to_numeric(data[target], errors="coerce")

    data = data.dropna(subset=["Date", target])

    if product and product != "All Products":
        data = data[data["Product"].astype(str) == product]

    if data.empty:
        raise ValueError("No valid records for the selected product.")

    monthly = (
        data.set_index("Date")[target]
        .resample("MS")
        .sum()
        .asfreq("MS", fill_value=0)
    )

    monthly.name = target

    if len(monthly) < 10:
        raise ValueError(
            "At least 10 months of historical data are required "
            "for this prototype. Preferably provide 12–24 months or more."
        )

    return monthly


def create_features(series):
    """Create time-series lag, trend and seasonal features."""

    frame = pd.DataFrame({"Actual": series})

    frame["Lag_1"] = frame["Actual"].shift(1)
    frame["Lag_2"] = frame["Actual"].shift(2)
    frame["Lag_3"] = frame["Actual"].shift(3)

    frame["Rolling_Mean_3"] = (
        frame["Actual"].shift(1).rolling(window=3).mean()
    )

    frame["Trend"] = np.arange(len(frame))

    month = frame.index.month
    frame["Month_Sin"] = np.sin(2 * np.pi * month / 12)
    frame["Month_Cos"] = np.cos(2 * np.pi * month / 12)

    return frame.dropna()


FEATURE_COLUMNS = [
    "Lag_1",
    "Lag_2",
    "Lag_3",
    "Rolling_Mean_3",
    "Trend",
    "Month_Sin",
    "Month_Cos"
]


def train_and_evaluate(series):
    """Chronological holdout evaluation and final model training."""

    features = create_features(series)

    if len(features) < 7:
        raise ValueError(
            "Not enough usable observations after creating lag features."
        )

    test_size = max(2, int(np.ceil(len(features) * 0.20)))

    train = features.iloc[:-test_size]
    test = features.iloc[-test_size:]

    if len(train) < 5:
        raise ValueError(
            "Not enough training observations. Add more historical data."
        )

    evaluation_model = LinearRegression()

    evaluation_model.fit(
        train[FEATURE_COLUMNS],
        train["Actual"]
    )

    predictions = evaluation_model.predict(
        test[FEATURE_COLUMNS]
    )

    predictions = np.maximum(predictions, 0)

    mae = mean_absolute_error(test["Actual"], predictions)
    rmse = np.sqrt(mean_squared_error(test["Actual"], predictions))

    if len(test) >= 2:
        r2 = r2_score(test["Actual"], predictions)
    else:
        r2 = np.nan

    evaluation = pd.DataFrame({
        "Date": test.index,
        "Actual": test["Actual"].values,
        "Predicted": predictions
    })

    # Train final model using all available historical data.
    final_model = LinearRegression()

    final_model.fit(
        features[FEATURE_COLUMNS],
        features["Actual"]
    )

    metrics = {
        "MAE": mae,
        "RMSE": rmse,
        "R2": r2
    }

    return final_model, evaluation, metrics


def forecast_future(series, model, periods=3):
    """Generate recursive monthly forecasts."""

    history = list(series.astype(float).values)
    last_date = series.index[-1]

    results = []

    for step in range(1, periods + 1):

        next_date = last_date + pd.DateOffset(months=step)

        lag_1 = history[-1]
        lag_2 = history[-2]
        lag_3 = history[-3]

        rolling_mean = np.mean(history[-3:])

        trend = len(series) + step - 1

        month = next_date.month

        row = pd.DataFrame([{
            "Lag_1": lag_1,
            "Lag_2": lag_2,
            "Lag_3": lag_3,
            "Rolling_Mean_3": rolling_mean,
            "Trend": trend,
            "Month_Sin": np.sin(2 * np.pi * month / 12),
            "Month_Cos": np.cos(2 * np.pi * month / 12)
        }])

        prediction = float(
            model.predict(row[FEATURE_COLUMNS])[0]
        )

        prediction = max(0, prediction)

        history.append(prediction)

        results.append({
            "Date": next_date,
            "Forecast": prediction
        })

    return pd.DataFrame(results)
