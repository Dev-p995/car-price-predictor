# application.py
import pandas as pd
import os
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_cors import CORS

from config import CSV_PATH, DEBUG, PORT, HOST, get_logger
from services.prediction_service import CarPriceModelManager
from utils.validators import validate_prediction_input

# Professional logging
logger = get_logger(__name__)

app = Flask(__name__)
CORS(app)
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')

from utils.responses import success_response, error_response
from services.metadata_service import MetadataService
from services.db_service import MarketplaceDBService

# Service Layer Orchestration
try:
    model_manager = CarPriceModelManager()
    metadata_service = MetadataService()
    marketplace_service = MarketplaceDBService()
    logger.info("System: Professional service layer initialized.")
except Exception as e:
    logger.critical(f"System boot failed: {e}")
    model_manager = None
    metadata_service = None
    marketplace_service = None

@app.route("/health")
def health():
    """System health monitor."""
    status = "healthy" if model_manager and model_manager.model is not None else "degraded"
    return success_response(data={"status": status, "version": "2.1.0-pro"})

@app.route("/")
def index():
    """Main landing page route."""
    companies = metadata_service.get_all_companies() if metadata_service else []
    return render_template("index.html", companies=companies)

@app.route("/get_models", methods=["GET"])
def get_models():
    """API endpoint for dynamic model filtering."""
    company = request.args.get("company")
    if not company:
        return error_response("Company parameter is required.")
    models = metadata_service.get_models(company) if metadata_service else []
    return success_response(data={"models": models})

@app.route("/get_fuel_types", methods=["GET"])
def get_fuel_types():
    """API endpoint for intelligent fuel type filtering."""
    model = request.args.get("model")
    if not model:
        return error_response("Model parameter is required.")
    fuels = metadata_service.get_fuel_types(model) if metadata_service else []
    return success_response(data={"fuel_types": fuels}) 

@app.route("/get_years", methods=["GET"])
def get_years():
    """API endpoint for real-world production timeline filtering."""
    model = request.args.get("model")
    if not model:
        return error_response("Model parameter is required.")
    years = metadata_service.get_years(model) if metadata_service else []
    return success_response(data={"years": years})

@app.route("/predict", methods=["POST"])
def predict():
    """
    Primary Prediction Endpoint.
    Implements strict validation and delegates inference to the ModelManager.
    """
    if not model_manager or model_manager.model is None:
        return error_response("Inference Engine is offline.", code=503)

    try:
        raw_data = request.form.to_dict()
        logger.info(f"Traffic: Prediction request received for {raw_data.get('name')}")

        # Step 1: Professional Validation Layer
        cleaned_data, validation_errors = validate_prediction_input(raw_data, None)
        if validation_errors:
            logger.warning(f"Validation Failure: {validation_errors}")
            return error_response("Validation failed.", code=400, errors=validation_errors)

        # Step 2: Inference via Service Layer
        result = model_manager.predict(cleaned_data)
        
        logger.info(f"Traffic: Prediction success. Result: {result}")
        return success_response(data={"estimated_price": result})

    except Exception as e:
        logger.exception("Traffic: Internal failure during prediction cycle.")
        return error_response("Internal system error occurred.", code=500)

@app.route("/marketplace", methods=["GET"])
def marketplace():
    """View all available cars for sale."""
    if not marketplace_service:
        return error_response("Marketplace service is offline.", code=503)
        
    listings = marketplace_service.get_all_listings()
    return render_template("marketplace.html", listings=listings)

@app.route("/marketplace/post", methods=["GET", "POST"])
def post_car():
    """Form to post a new car listing."""
    if not marketplace_service:
        return error_response("Marketplace service is offline.", code=503)
        
    if request.method == "POST":
        data = request.form.to_dict()
        
        photo = request.files.get('photo')
        if photo and photo.filename:
            filename = secure_filename(photo.filename)
            import time
            unique_filename = f"{int(time.time())}_{filename}"
            photo_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            photo.save(photo_path)
            data['photo_filename'] = unique_filename
            
        success = marketplace_service.add_listing(data)
        if success:
            logger.info(f"Marketplace: New listing added for {data.get('car_model')}")
            return redirect(url_for('marketplace'))
        else:
            return error_response("Failed to add listing.", code=500)
            
    companies = metadata_service.get_all_companies() if metadata_service else []
    return render_template("post_car.html", companies=companies)

@app.route("/marketplace/delete/<string:listing_id>", methods=["POST"])
def delete_listing(listing_id):
    """Delete a car listing and its associated photo."""
    if not marketplace_service:
        return error_response("Marketplace service is offline.", code=503)
        
    listing = marketplace_service.get_listing(listing_id)
    if not listing:
        return error_response("Listing not found.", code=404)
        
    # Delete photo if it exists
    if listing.get('photo_filename'):
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], listing['photo_filename'])
        if os.path.exists(photo_path):
            try:
                os.remove(photo_path)
            except Exception as e:
                logger.error(f"Failed to delete photo {photo_path}: {e}")
                
    success = marketplace_service.delete_listing(listing_id)
    if success:
        logger.info(f"Marketplace: Deleted listing {listing_id}")
    else:
        logger.error(f"Marketplace: Failed to delete listing {listing_id} from database")
        
    return redirect(url_for('marketplace'))

if __name__ == "__main__":
    logger.info(f"System: Starting Professional Car Price Predictor on {HOST}:{PORT}")
    app.run(debug=DEBUG, port=PORT, host=HOST)
