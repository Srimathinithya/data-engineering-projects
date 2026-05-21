from flask import Flask, jsonify, request
import random

app = Flask(__name__)

# Predefined rates database
MOCK_RATES = [
    # Schema 1: Standard
    {"id": 1, "hotel": "Ocean View Resort", "cost": 199.99, "currency": "USD", "date": "2026-05-22", "room_class": "Deluxe"},
    {"id": 2, "hotel": "City Center Inn", "cost": 89.00, "currency": "USD", "date": "2026-05-22", "room_class": "Standard"},
    # Schema 2: Nested/Alternate casing
    {"id": 3, "HOTEL_NAME": "Mountain View Lodge", "pricing": {"amount": 250.00, "currency": "USD"}, "check_in": "2026-05-22", "type": "Suite"},
    {"id": 4, "HOTEL_NAME": "Safari Safari Resort", "pricing": {"amount": 420.00, "currency": "USD"}, "check_in": "2026-05-22", "type": "Luxury Cabin"},
    # Schema 3: Standard but missing field
    {"id": 5, "hotel": "Suburban Motel", "cost": 65.50, "currency": "USD", "date": "2026-05-22"},
    {"id": 6, "hotel": "Ocean View Resort", "cost": 209.99, "currency": "USD", "date": "2026-05-23", "room_class": "Deluxe"},
    {"id": 7, "HOTEL_NAME": "Grand Palace Hotel", "pricing": {"amount": 310.00, "currency": "USD"}, "check_in": "2026-05-23", "type": "Presidential"},
    {"id": 8, "hotel": "Suburban Motel", "cost": 65.50, "currency": "USD", "date": "2026-05-23", "room_class": "Standard"},
]

@app.route('/api/v1/rates', methods=['GET'])
def get_rates():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 3))
    
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    
    paginated_data = MOCK_RATES[start_idx:end_idx]
    
    response = {
        "page": page,
        "limit": limit,
        "total_records": len(MOCK_RATES),
        "total_pages": (len(MOCK_RATES) + limit - 1) // limit,
        "data": paginated_data
    }
    return jsonify(response)

if __name__ == '__main__':
    # Running on local port 5000
    app.run(host='127.0.0.1', port=5000, debug=True)
