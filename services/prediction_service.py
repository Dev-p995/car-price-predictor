import os
import pickle
import pandas as pd
import numpy as np
import threading
import sys
from config import MODEL_PATH, get_logger

from services.metadata_service import MetadataService

logger = get_logger(__name__)

# Try to import cloudpickle for better compatibility
try:
    import cloudpickle
    HAS_CLOUDPICKLE = True
except ImportError:
    HAS_CLOUDPICKLE = False

# Numpy compatibility layer for pickled models
import numpy.core

class NumpyCompatibilityUnpickler(pickle.Unpickler):
    """Custom unpickler to handle numpy compatibility issues."""
    def find_class(self, module, name):
        if module.startswith("numpy._core"):
            module = module.replace("numpy._core", "numpy.core")
        return super().find_class(module, name)

def unpickle_with_compat(file_obj):
    """Load pickle with numpy compatibility handling - tries cloudpickle first."""
    if HAS_CLOUDPICKLE:
        try:
            return cloudpickle.load(file_obj)
        except Exception as e:
            logger.warning(f"Cloudpickle failed, trying custom unpickler: {e}")
            file_obj.seek(0)  # Reset file pointer
    
    unpickler = NumpyCompatibilityUnpickler(file_obj)
    return unpickler.load()

class CarPriceModelManager:
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(CarPriceModelManager, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
            
        self.model = None
        self.expected_columns = None
        self.metadata_service = MetadataService()
        self._load_model()
        self._initialized = True

    def _load_model(self):
        """Loads and prepares the model for inference."""
        try:
            if not os.path.exists(MODEL_PATH):
                logger.error(f"Model file critical failure: {MODEL_PATH} not found.")
                return

            with open(MODEL_PATH, "rb") as f:
                loaded = unpickle_with_compat(f)

            if isinstance(loaded, dict):
                self.model = loaded.get("model") or loaded.get("estimator")
                self.expected_columns = loaded.get("columns") or loaded.get("feature_names")
                if self.model is None:
                    for v in loaded.values():
                        if hasattr(v, "predict"):
                            self.model = v
                            break
            else:
                self.model = loaded
                self.expected_columns = getattr(self.model, "feature_names_in_", None)
                if self.expected_columns is not None:
                    try:
                        self.expected_columns = list(self.expected_columns)
                    except Exception:
                        self.expected_columns = None

            if self.model is not None:
                logger.info("CarPriceModelManager: Model loaded successfully.")
            else:
                logger.error("CarPriceModelManager: Failed to extract estimator from pickle.")

        except Exception as e:
            logger.exception(f"Inference Engine: Failed to initialize model: {e}")

    def predict(self, input_row):
        """
        Performs high-precision inference with dynamic feature alignment and calibrated valuation.
        """
        if self.model is None:
            raise RuntimeError("Inference engine not initialized.")

        try:
            # Stage 1: Input Normalization & Mapping
            inference_row = input_row.copy()
            fuel_type = inference_row.get('fuel_type', 'Petrol')
            model_name = inference_row.get('name', '')
            company_name = inference_row.get('company', '')
            year_val = inference_row.get('year', 2024)
            kms_val = inference_row.get('kms_driven', 0)

            # Load Dynamic Configuration
            calibration = self.metadata_service.get_calibration()
            constants = calibration.get("constants", {})
            fallbacks = constants.get("inference_fallbacks", {"company": "Maruti", "name": "Maruti Suzuki Swift"})
            mix_weights = constants.get("valuation_mix", {"ml_weight": 0.3, "calibration_weight": 0.7})
            fuel_mapping = constants.get("fuel_model_mapping", {"Electric": "Petrol", "Hybrid": "Petrol", "CNG": "LPG"})

            # Intelligent Fuel Mapping (Electric/Hybrid -> Petrol for base model compatibility)
            if fuel_type in fuel_mapping:
                inference_row['fuel_type'] = fuel_mapping[fuel_type]

            # Stage 2: Feature Alignment & Name Resolution
            full_model_name = self.metadata_service.get_full_name(company_name, model_name)
            
            if self.expected_columns:
                if f"company_{company_name}" not in self.expected_columns:
                    inference_row['company'] = fallbacks.get("company", "Maruti")
                if f"name_{full_model_name}" not in self.expected_columns:
                    # Resolve internal fallback name
                    fallback_name = fallbacks.get("name", "Maruti Suzuki Swift")
                    inference_row['name'] = fallback_name
                else:
                    inference_row['name'] = full_model_name

            # Stage 3: Base Machine Learning Inference
            X = pd.DataFrame([inference_row])
            X_enc = pd.get_dummies(X)
            if self.expected_columns:
                X_enc = X_enc.reindex(columns=self.expected_columns, fill_value=0)
            
            prediction = self.model.predict(X_enc)[0]
            result = max(0.0, float(prediction if not (prediction is None or np.isnan(prediction)) else 0.0))
            
            # Stage 4: High-Fidelity Valuation Layer
            premium_models = calibration.get("premium_models", {})

            if model_name in premium_models:
                base_premium_val = premium_models[model_name] * 100000
                current_year = constants.get("current_benchmark_year", 2025)
                
                dep_kms = (kms_val / 100000) * constants.get("depreciation_per_100k_kms", 0.1)
                dep_year = max(0, current_year - year_val) * constants.get("depreciation_per_year", 0.08)
                
                calibrated_value = base_premium_val * (1 - dep_kms - dep_year)
                # Weighted blend from de-coupled weights
                result = (result * mix_weights.get("ml_weight", 0.3)) + (calibrated_value * mix_weights.get("calibration_weight", 0.7))

            # Stage 5: Generalized Post-Processing Multipliers
            elif year_val >= constants.get("modernity_premium_start_year", 2021):
                base_mult = constants.get("modernity_base_multiplier", 1.05)
                step_mult = constants.get("modernity_step_multiplier", 0.02)
                multiplier = base_mult + (step_mult * (year_val - constants.get("modernity_premium_start_year", 2021)))
                result *= multiplier

            # Fuel Type Premiums
            fuel_premiums = constants.get("fuel_premiums", {})
            if fuel_type in fuel_premiums:
                result *= fuel_premiums[fuel_type]

            return round(result, 2)

        except Exception as e:
            logger.exception("Inference Engine: Prediction cycle failed.")
            raise
