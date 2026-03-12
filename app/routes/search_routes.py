from flask import Blueprint, render_template, request
from app.services.dynamodb_service import search_transport, search_hotels

search_bp = Blueprint('search', __name__)

@search_bp.route('/')
def home():
    # Render the main dashboard with search forms
    return render_template('search/home.html')

@search_bp.route('/transport/results', methods=['GET'])
def transport_results():
    transport_type = request.args.get('type') # Flight, Bus, Train
    origin = request.args.get('origin')
    destination = request.args.get('destination')
    date = request.args.get('date')
    
    results = search_transport(transport_type, origin, destination, date)
    return render_template('search/transport_results.html', results=results, search_params=request.args)

@search_bp.route('/hotels/results', methods=['GET'])
def hotel_results():
    location = request.args.get('location')
    category = request.args.get('category') # Optional
    
    results = search_hotels(location, category)
    return render_template('search/hotel_results.html', results=results, search_params=request.args)
