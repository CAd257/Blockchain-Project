# server/fetch_data.py
import requests
import pandas as pd
from datetime import date, timedelta
import time

# --- CONFIGURATION ---
API_KEY = 'fca_live_dRLN7vHgCZeEuT87PewUa3Vbo7ab8jUlUh4vm3EC'
START_DATE = date.today() - timedelta(days=365)
END_DATE = date.today()

# We'll fetch only the missing pairs now
CURRENCY_PAIRS = [
    ('EUR', 'INR'),
    ('INR', 'EUR')
]
# -------------------

def fetch_historical_data_for_pair(base_currency, target_currency):
    output_filename = f"historical_rates_{base_currency}_{target_currency}.csv"
    print(f"--- Fetching 1 year of data for {base_currency} to {target_currency} ---")
    
    all_rates = {}
    current_date = START_DATE
    request_count = 0 # Initialize a counter for the rate limit

    while current_date <= END_DATE:
        # --- THIS IS THE NEW, IMPORTANT PART ---
        # Check if we need to pause to respect the rate limit
        if request_count > 0 and request_count % 10 == 0:
            print("Rate limit approaching. Pausing for 60 seconds...")
            time.sleep(60) # Pause for 60 seconds
        # -----------------------------------------

        date_str = current_date.strftime('%Y-%m-%d')
        url = f"https://api.freecurrencyapi.com/v1/historical?apikey={API_KEY}&date={date_str}&base_currency={base_currency}&currencies={target_currency}"
        
        response = requests.get(url)
        request_count += 1 # Increment the counter after each request

        if response.status_code == 200:
            data = response.json()
            rate = data.get('data', {}).get(date_str, {}).get(target_currency)
            if rate:
                all_rates[date_str] = rate
                print(f"Fetched rate for {date_str}: {rate}")
        else:
            print(f"Failed for {date_str}. Status: {response.status_code}. Halting this pair.")
            if response.status_code == 429: break
        
        current_date += timedelta(days=1)
        # We removed the small sleep from here as the 60s pause is more effective

    if not all_rates:
        print(f"No data fetched for {base_currency}-{target_currency}.")
        return

    df = pd.DataFrame(list(all_rates.items()), columns=['Date', 'Rate'])
    df['Date'] = pd.to_datetime(df['Date'])
    df = df.sort_values(by='Date')
    df.to_csv(output_filename, index=False)
    print(f"Data for {base_currency}-{target_currency} saved to {output_filename}\n")


if __name__ == '__main__':
    for base, target in CURRENCY_PAIRS:
        fetch_historical_data_for_pair(base, target)
    print("--- All remaining currency data has been fetched. ---")