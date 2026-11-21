# ChurnGuard AI
### Customer Churn Intelligence & Prediction Platform

ChurnGuard AI is a machine learning-based customer churn prediction and analytics platform designed to identify customers who are likely to discontinue a service. It combines predictive modelling, customer risk analysis, explainable AI, and role-based access control to support data-driven customer retention decisions.

## 1. Project Overview

Customer churn is a major challenge for subscription-based businesses. ChurnGuard AI uses machine learning to analyse customer information, predict churn probability, classify customers into risk categories, and provide explanations for predictions.

The platform provides an interactive dashboard for monitoring predictions and analysing customer churn patterns.

## 2. Key Features

- **Customer Churn Prediction:** Predicts whether a customer is likely to leave.
- **Churn Probability:** Calculates the probability of customer churn.
- **Risk Segmentation:** Classifies customers into risk categories.
- **Prediction Analytics:** Displays prediction statistics, charts, and trends.
- **Customer Management:** Provides customer information and prediction access.
- **Explainable AI:** Uses SHAP to explain important prediction factors.
- **Prediction History:** Maintains historical prediction records.
- **CSV Export:** Allows users to export prediction records.
- **Role-Based Access Control:** Supports Admin, Data Scientist, and Retention Manager roles.
- **Model Management Structure:** Includes database models for model registry and retention campaigns.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend | Streamlit |
| Backend | FastAPI |
| Database | MySQL |
| ORM | SQLAlchemy |
| Machine Learning | Scikit-learn, XGBoost |
| Data Processing | Pandas, NumPy, SciPy |
| Explainable AI | SHAP |
| Visualization | Plotly, Matplotlib, Seaborn |
| Model Serialization | Joblib |
| Testing | Pytest |
| API Documentation | Swagger UI |

## 4. Project Structure

```text
ChurnGuard-AI/
│
├── artifacts/
│   └── churnguard_xgboost_v1.joblib
│
├── backend/
│   ├── core/
│   ├── database/
│   ├── models/
│   ├── routes/
│   └── main.py
│
├── data/
├── docs/
├── frontend/
│   ├── components/
│   ├── pages/
│   └── app.py
│
├── ml/
│   └── explainability/
│
├── notebooks/
├── reports/
├── tests/
│   └── test_health.py
│
├── requirements.txt
└── README.md
```

## 5. System Requirements

- Windows 10 or later
- Python 3.13
- MySQL Server
- pip package manager
- Web browser

## 6. Installation and Setup

### Step 1: Clone or download the project

Open PowerShell and navigate to the project directory.

```powershell
cd "D:\MCA\College\Sem 4 Project\ChurnGuard-AI"
```

### Step 2: Create a virtual environment

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### Step 4: Configure MySQL

Create the database:

```sql
CREATE DATABASE churnguard_ai;
```

Create a `.env` file in the project root directory:

```env
DB_USER=your_mysql_username
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=churnguard_ai
```

Replace the placeholders with your local MySQL configuration. Do not commit real credentials to version control.

### Step 5: Initialize database tables

```powershell
python -m backend.database.init_db
```

This creates the registered SQLAlchemy tables.

## 7. Running the Application

### Start the FastAPI backend

Open the first terminal:

```powershell
python -m uvicorn backend.main:app --reload --port 8001
```

Backend URL:

http://127.0.0.1:8001

API documentation:

http://127.0.0.1:8001/docs

### Start the Streamlit frontend

Open a second terminal and activate the virtual environment.

Run:

```powershell
python -m streamlit run frontend/app.py
```

Frontend URL:

http://localhost:8501

Keep both services running while using the application.

## 8. Machine Learning Model

ChurnGuard AI uses an XGBoost classification model for customer churn prediction.

The model analyses customer attributes and generates:
- Churn prediction.
- Churn probability.
- Customer risk category.

The trained model artifact is stored at:

`artifacts/churnguard_xgboost_v1.joblib`

The project also uses SHAP (SHapley Additive exPlanations) to interpret model predictions and identify influential customer attributes.

### Model Evaluation

Previously recorded evaluation results:

| Metric | Score |
|---|---:|
| Validation ROC-AUC | 0.8517 |
| Test Accuracy | 0.7473 |
| Test Precision | 0.5155 |
| Test Recall | 0.8021 |
| Test F1-score | 0.6276 |
| Test ROC-AUC | 0.8454 |

These results should be interpreted using the corresponding validation and test evaluation procedures.

## 9. Database Structure

The application includes the following database tables:

1. `customers`
2. `users`
3. `predictions`
4. `model_registry`
5. `retention_campaigns`

SQLAlchemy is used for database interaction.

## 10. Role-Based Access Control

The application supports three user roles:

- **Admin:** Administrative access and user management.
- **Data Scientist:** Access to data science functionality.
- **Retention Manager:** Access to retention-related functionality.

Role-based authorization is implemented through backend dependencies and protected API endpoints.

## 11. Automated Testing

The project uses Pytest and FastAPI TestClient.

Run the complete test suite:

```powershell
python -m pytest -v
```

Current automated tests cover:

1. Home endpoint.
2. Application health endpoint.
3. Database health endpoint.

Current verified result: **3 tests passed.**

## 12. Health Check Endpoints

| Endpoint | Purpose |
|---|---|
| `GET /` | API welcome endpoint |
| `GET /health` | Application health check |
| `GET /health/database` | MySQL connection health check |

## 13. Future Enhancements

- Automated model retraining and evaluation.
- Advanced model monitoring and drift detection.
- Retention campaign execution and outcome tracking.
- Automated customer retention recommendations.
- Enhanced reporting and downloadable business intelligence reports.
- Expanded automated integration and security testing.

## 14. Project Objective

The main objective of ChurnGuard AI is to help businesses identify customers at risk of churn, understand the factors influencing customer behaviour, and make informed retention decisions through machine learning and explainable analytics.

---

**Project:** ChurnGuard AI
**Category:** Machine Learning / Data Science / Web Application
**Academic Level:** MCA Semester IV
