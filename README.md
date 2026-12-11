# Diabetes 

# Diabetes Prediction Using Machine Learning

## Project Overview

This project focuses on developing a machine learning-based system to predict the likelihood of diabetes using patient health information. It explores and compares different machine learning classification algorithms to identify a suitable predictive model.

The selected model is integrated into a web application developed using Flask, allowing users to enter health-related information and receive a prediction.

## Technologies Used

- **Programming Language:** Python
- **Machine Learning:** Scikit-learn
- **Data Analysis:** Pandas, NumPy
- **Data Visualisation:** Matplotlib, Seaborn
- **Web Framework:** Flask
- **Frontend:** HTML and CSS
- **Development Environment:** Jupyter Notebook and Visual Studio Code

## Machine Learning Algorithms

The project investigates the following classification algorithms:

- Logistic Regression
- Decision Tree
- Random Forest
- K-Nearest Neighbours (KNN)
- Support Vector Machine (SVM)
- Naive Bayes
- Gradient Boosting

## Key Features

- Diabetes dataset exploration and preprocessing.
- Exploratory Data Analysis (EDA).
- Machine learning model training and comparison.
- Model performance evaluation.
- Flask-based web application.
- User input and diabetes prediction functionality.

## Project Objective

The main objective is to investigate how machine learning techniques can support diabetes risk prediction and demonstrate the integration of a predictive model into a user-friendly web application.

## Disclaimer

This project is developed for educational and research purposes. Its predictions are not a medical diagnosis and should not replace professional medical advice.

A project workspace for developing a diabetes prediction application.

## Project structure

- `app/` — application source code, static assets, and templates
- `data/` — raw and cleaned datasets
- `docs/` — project documentation and assets
- `models/` — saved or exported machine-learning models
- `notebooks/` — exploratory analysis and experiments
- `screenshots/` — application screenshots
- `scripts/` — project utility scripts

## Status

This repository currently contains the initial project structure. Setup, data preparation, model training, and application run instructions will be added as those workflows are implemented.

# Planning & data understanding

The planning and initial data-understanding stage is documented in the [data profiling notebook](notebooks/01_data_profiling.ipynb). In this stage, I:

- Defined the initial objectives for exploring the diabetes dataset before modelling.
- Loaded the raw CSV file from `data/raw/Raw_data_diabetes.csv`.
- Inspected the dataset structure, column names, data types, and sample records.
- Profiled descriptive statistics, missing values, exact duplicate rows, and the `Outcome` target distribution.
- Reviewed zero values in selected measurements as potential data-quality questions, without assuming they are missing or changing the raw data.
- Created visualizations to explore feature distributions and numeric relationships.

## Data profiling results

The [data profiling notebook](notebooks/01_data_profiling.ipynb) contains the detailed tables and visualizations. The raw dataset has 2,000 rows and 9 columns, with no missing values. It contains 1,256 exact duplicate rows (62.8%), which should be reviewed before modelling.

The notebook also reports zero-valued clinical measurements and flags IQR outliers for investigation; neither is automatically treated as invalid or removed. The target distribution is 1,316 records with `Outcome = 0` and 684 with `Outcome = 1`.

## Data cleaning and preparation

Run `python scripts/clean_data.py` to regenerate the cleaned dataset and report:

- [Cleaned dataset](data/cleaned/diabetes_cleaned.csv)
- [Cleaning report](docs/data_cleaning_report.md)

The script removes exact duplicate rows, converts zero sentinels in selected clinical measurements to missing values, validates numeric predictors and binary target labels, and normalizes data types. Missing predictor values remain in the output for imputation within a training-only preprocessing pipeline.

# Exploratory Data Analysis

The [exploratory data analysis notebook](notebooks/02_exploratory_data_analysis.ipynb) analyses the cleaned diabetes dataset using Pandas, NumPy, Matplotlib, and Seaborn. It explores the data without modifying the source values or applying imputation.

The notebook performs the following analysis:

- Displays the dataset structure, data types, first records, descriptive statistics, and target distribution.
- Compares feature statistics for patients with `Outcome = 0` and `Outcome = 1`.
- Reviews missing values and visualises their number and percentage for each predictor.
- Creates histograms and density plots for all numeric predictors and a count plot for pregnancies.
- Produces outcome-specific boxplots to compare medians and spread between the two target classes.
- Calculates point-biserial correlations and class-conditional standardized mean differences.
- Generates a pairwise Pearson correlation heatmap to examine relationships between predictors and the target.
- Visualises relationships between glucose, BMI, age, and insulin using a pair plot.
- Examines pregnancies through count and percentage cross-tabulations with the diabetes outcome.
- Applies the IQR rule to identify and report potential outliers without removing observations.
- Summarises the key findings and modelling implications.

## EDA findings

The cleaned dataset contains 744 records and has a target distribution of 491 records with `Outcome = 0` and 253 records with `Outcome = 1`. The class imbalance means that accuracy alone should not be the main model-evaluation metric.

The analysis highlights Glucose and BMI as important variables for investigating diabetes-related differences between outcome classes. Insulin and SkinThickness have substantial missing values after the cleaning process, while the remaining predictors have lower or no missing values. Relationships and correlations were assessed with pairwise-complete observations so that available data was retained.

Potential IQR outliers are reported for investigation rather than automatically deleted. Missing values and outliers remain options for careful, training-only preprocessing rather than being removed during EDA.

# Feature preparation and train-test split

The [feature preparation notebook](notebooks/03_feature_preparation.ipynb) separates the target variable from the predictor variables and prepares the data for machine-learning modelling.

The preparation process includes:

- Loading the cleaned diabetes dataset and verifying the predictor and target columns.
- Separating `Outcome` as the binary target variable and the remaining columns as features.
- Checking data types, unique values, and missing values for every predictor.
- Confirming that the cleaned predictors are numeric, so categorical encoding is not required.
- Creating an 80% training subset and a 20% test subset with a reproducible random state.
- Applying stratification to preserve the distribution of `Outcome` in both subsets.
- Using median imputation to replace missing predictor values.
- Adding missing-value indicators so that the model can retain missingness information.
- Applying standard scaling after imputation so that predictors are placed on comparable scales.
- Fitting imputation and scaling only on the training data and applying the fitted transformation to the test data.
- Verifying row separation, target classes, and the absence of missing values in prepared arrays.

This workflow prevents data leakage because test-set information is not used to calculate imputation values or scaling parameters.

# Machine learning model development

The [model development notebook](notebooks/04_model_development.ipynb) trains and compares Logistic Regression, Decision Tree, Random Forest, K-Nearest Neighbours, Support Vector Machine, Naive Bayes, and Gradient Boosting classifiers.

Each classifier is evaluated in a preprocessing pipeline using stratified five-fold cross-validation on the training split. The notebook ranks candidates by mean cross-validated ROC-AUC, then evaluates the selected pipeline once on the held-out test split using accuracy, balanced accuracy, precision, recall, F1-score, ROC-AUC, a classification report, a confusion matrix, and an ROC curve. The imputer and scaler are fit inside each pipeline to prevent data leakage.

Run all cells in the notebook from the project root (or a descendant directory). It saves the selected fitted pipeline, including its preprocessing steps, to `models/selected_diabetes_classifier.joblib`. The notebook's predictions are for educational purposes and are not a medical diagnosis.
