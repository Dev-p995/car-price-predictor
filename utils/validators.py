import numpy as np
from datetime import datetime

def validate_prediction_input(data, valid_years):
    """
    Validates and cleans input data for car price prediction.
    Ensures all fields are present and numerical values are within logical bounds.
    """
    errors = []
    cleaned_data = {}

    # Required fields
    required = ['name', 'company', 'year', 'fuel_type', 'kms_driven']
    for field in required:
        val = data.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            errors.append(f"Missing required field: {field}")
            continue
        cleaned_data[field] = val

    if errors:
        return None, errors

    # Year validation
    try:
        year = int(data['year'])
        current_year = datetime.now().year
        if year < 1900 or year > current_year + 1:
            errors.append(f"Invalid year: {year}")
        cleaned_data['year'] = year
    except ValueError:
        errors.append("Year must be a valid integer")

    # Kms validation
    try:
        kms = float(str(data['kms_driven']).replace(",", "").strip())
        if kms < 0:
            errors.append("Kilometres driven cannot be negative")
        cleaned_data['kms_driven'] = kms
    except ValueError:
        errors.append("Kilometres driven must be a valid number")

    if errors:
        return None, errors
        
    return cleaned_data, None
