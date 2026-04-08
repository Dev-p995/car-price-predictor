import json
import os
import threading
import pandas as pd
from config import CSV_PATH, get_logger

logger = get_logger(__name__)

class MetadataService:
    _instance = None
    _lock = threading.Lock()
    _DATA_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'automotive_data.json')

    def __new__(cls):
        with cls._lock:
            if cls._instance is None:
                cls._instance = super(MetadataService, cls).__new__(cls)
                cls._instance._initialized = False
            return cls._instance

    def __init__(self):
        if self._initialized:
            return
        self.data = {}
        self._load_data()
        self._initialized = True

    def _load_data(self):
        try:
            if os.path.exists(self._DATA_PATH):
                with open(self._DATA_PATH, 'r') as f:
                    self.data = json.load(f)
                logger.info("MetadataService: Automotive data loaded successfully.")
            else:
                logger.error(f"MetadataService: Data file not found at {self._DATA_PATH}")
        except Exception as e:
            logger.error(f"MetadataService: Failed to load data: {e}")

    def get_registry(self):
        return self.data.get("registry", {})

    def get_calibration(self):
        return self.data.get("calibration", {})

    def get_constants(self):
        return self.get_calibration().get("constants", {})

    def get_all_companies(self):
        registry = self.get_registry()
        try:
            df = pd.read_csv(CSV_PATH)
            csv_companies = set(df['company'].dropna().unique().tolist())
            registry_companies = set(registry.keys())
            return sorted(list(csv_companies.union(registry_companies)))
        except:
            return sorted(list(registry.keys()))

    def get_models(self, company):
        registry = self.get_registry()
        models = list(registry.get(company, {}).keys())
        try:
            df = pd.read_csv(CSV_PATH)
            csv_models = df[df['company'] == company]['name'].dropna().unique().tolist()
            for m in csv_models:
                if m not in models:
                    models.append(m)
        except:
            pass
        return sorted(models)

    def get_fuel_types(self, model):
        registry = self.get_registry()
        for company in registry:
            if model in registry[company]:
                return registry[company][model]["fuels"]
        try:
            df = pd.read_csv(CSV_PATH)
            fuels = sorted(df[df['name'] == model]['fuel_type'].dropna().unique().tolist())
            if fuels:
                return fuels
        except:
            pass
        return self.get_constants().get("default_fuels", ["Petrol", "Diesel", "CNG", "Electric"])

    def get_full_name(self, company, model):
        """Resolves a clean display name into a full name for ML compatibility."""
        registry = self.get_registry()
        if company in registry and model in registry[company]:
            return registry[company][model].get("full_name", model)
        return model

    def get_years(self, model):
        registry = self.get_registry()
        constants = self.get_constants()
        start_year = constants.get("default_start_year", 2010)
        end_year = constants.get("default_end_year", 2025)
        found = False
        for company in registry:
            if model in registry[company]:
                start_year, end_year = registry[company][model]["years"]
                found = True
                break
        if not found:
            try:
                df = pd.read_csv(CSV_PATH)
                m_df = df[df['name'] == model]
                if not m_df.empty:
                    start_year = int(m_df['year'].min())
                    end_year = int(m_df['year'].max())
                    if end_year < 2023: end_year = 2024
            except:
                pass
        return list(range(end_year, start_year - 1, -1))
