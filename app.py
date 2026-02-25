# server/app.py
from flask import Flask, jsonify, request
from flask_cors import CORS
import requests
from model import get_exchange_rate_forecast

app = Flask(__name__)
CORS(app)

API_KEY = 'fca_live_dRLN7vHgCZeEuT87PewUa3Vbo7ab8jUlUh4vm3EC' # Your API key is needed here too

def get_live_rate(base, target):
    """Fetches the latest, real-time exchange rate."""
    url = f"https://api.freecurrencyapi.com/v1/latest?apikey={API_KEY}&base_currency={base}&currencies={target}"
    response = requests.get(url)
    if response.status_code == 200:
        return response.json()['data'][target]
    return None

@app.route('/api/predict', methods=['GET'])
def predict():
    base = request.args.get('base', 'USD')
    target = request.args.get('target', 'INR')
    
    # 1. Get the live rate first
    live_rate = get_live_rate(base, target)
    if live_rate is None:
        return jsonify({"error": "Could not fetch live exchange rate."}), 500
        
    # 2. Pass the live rate to the model
    prediction_data = get_exchange_rate_forecast(base, target, live_rate)
    
    if "error" in prediction_data:
        return jsonify(prediction_data), 404
    return jsonify(prediction_data)

if __name__ == '__main__':
    app.run(debug=True, port=5001)