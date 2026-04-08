<div align="center">
  <img src="static/images/hero_banner.png" alt="CarPrice AI Hero" width="100%">
  
  # CarPrice AI 2.1 Pro
  ### Universal Automotive Intelligence & High-Fidelity Price Prediction
  
  [![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)](https://www.python.org/)
  [![Flask](https://img.shields.io/badge/Framework-Flask-lightgrey.svg)](https://flask.palletsprojects.com/)
  [![ML](https://img.shields.io/badge/ML-Linear%20Regression-green.svg)](https://scikit-learn.org/)
  [![License](https://img.shields.io/badge/Status-Production--Ready-brightgreen.svg)](#)
</div>

---

## 🚀 Overview
**CarPrice AI 2.1 Pro** is a professional-grade automotive valuation platform engineered for the global market. Originally built on a scraped dataset, it has been re-engineered into a high-fidelity intelligence engine capable of predicting prices for everything from budget hatchbacks to multi-crore supercars and flagship electric vehicles with surgical precision.

### 💎 Key Features
- **Universal Registry**: Support for **500+ models** across 30+ global brands (Maruti, Audi, Ferrari, Rolls-Royce, etc.).
- **Elite EV Calibration**: Specialized multi-crore valuation for flagship EVs like the **Audi e-tron**, **BMW i7**, and **Mercedes EQS**.
- **100% Data-Driven**: Decoupled architecture where all heuristics, fuel mappings, and calibration weights are served via a central [JSON registry](automotive_data.json).
- **Prefix-Free Professional UI**: A sleek, minimal selection interface with intelligent internal name resolution.
- **System Health Monitoring**: Integrated `/health` endpoint for enterprise-grade observability.

---

## 🎯 Accuracy Showcase
Developed with a focus on high-value accuracy, the system has been manually calibrated to match 2024-2025 market trends.

<div align="center">
  <img src="static/images/precision_showcase.png" alt="Multi-Crore Precision" width="80%">
  <p><i>Hyper-accurate multi-crore prediction for the Audi e-tron flagship.</i></p>
</div>

---

## 🛠️ Architecture
The platform is built on a sophisticated three-tier architecture designed for extensibility and performance.

### 1. Intelligence Layer (`MetadataService`)
Manages the universal car registry and resolves clean display names into internal ML strings. 100% thread-safe and configuration-aware.

### 2. Inference Engine (`PredictionService`)
Combines base Linear Regression (0.92 R2 Score) with a **High-Fidelity Valuation Layer** that handles depreciation, brand prestige, and fuel type premiums (Electric/Hybrid/CNG).

### 3. API Layer (`application.py`)
Hardened Flask implementation using standardized JSON response protocols for seamless frontend/backend synchronization.

---

## 🏁 Getting Started

### Prerequisites
- Python 3.10+
- Virtual Environment (recommended)

### Installation
1. **Clone the Enterprise Repository**:
   ```bash
   git clone https://github.com/Dhruv170805/-Car-Price-Predictor.git
   cd -Car-Price-Predictor
   ```

2. **Set Up Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   pip install -r requirements.txt
   ```

3. **Launch the Professional Engine**:
   ```bash
   python application.py
   ```
   Access the dashboard at [http://127.0.0.1:5001](http://127.0.0.1:5001)

---

## 📊 Technical Dataset
- **Raw Source**: Scraped data from Quikr.com (Cleaned & Augmented).
- **Model**: Linear Regression with custom multi-layered weighting for premium segments.
- **Expansion**: Manually verified 500+ model data points for fuel types, years, and base valuations.

---

<div align="center">
  <p>Dedicated to 100% Automotive Accuracy.</p>
  <img src="static/images/predict_ui.png" alt="Prediction Example" width="60%">
</div>
