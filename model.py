# server/model.py
import pandas as pd
from statsmodels.tsa.arima.model import ARIMA
import warnings

warnings.filterwarnings("ignore")

def get_exchange_rate_forecast(base_currency, target_currency, live_rate):
    """Generates a forecast and recommendation based on historical data and a live rate."""
    filename = f"historical_rates_{base_currency}_{target_currency}.csv"
    try:
        df = pd.read_csv(filename, index_col='Date', parse_dates=True)
        # Add the live rate as today's data point for a more current model
        df.loc[pd.to_datetime('today').normalize()] = live_rate
        df = df.asfreq('D').fillna(method='ffill')
    except FileNotFoundError:
        return {"error": f"Historical data for {base_currency}-{target_currency} not found."}

    model = ARIMA(df['Rate'], order=(5, 1, 0))
    model_fit = model.fit()
    forecast = model_fit.forecast(steps=7)
    
    avg_forecast = forecast.mean()
    thirty_day_avg = df['Rate'][-30:].mean()

    # The recommendation logic now uses the live rate for better accuracy
    recommendation = "Hold. The rate is stable."
    if live_rate > thirty_day_avg and avg_forecast < live_rate:
        recommendation = "Good time to send. The current rate is high and is predicted to drop."
    elif live_rate < thirty_day_avg and avg_forecast > live_rate:
        recommendation = "Consider waiting. The current rate is low and is predicted to rise."

    return {
        "historical_data": df[-30:].reset_index().to_dict('records'),
        "forecast_data": forecast.reset_index().rename(columns={'index': 'Date', 'predicted_mean': 'Rate'}).to_dict('records'),
        "recommendation_text": recommendation,
        "current_rate": live_rate # We now return the live rate
    }