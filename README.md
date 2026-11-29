# jobguard
Fake job posting detector built with scikit-learn (TF-IDF and Linear SVM) and a Streamlit demo app

JobGuard: Fake Job Posting Detection Using Supervised Machine Learning

A supervised text classification project that flags fraudulent job postings.

Dataset
EMSCAD Fake Job Postings (Kaggle, by Shivam Bansal). The data is not included in this repo because of its size.

Method
- Duplicate removal and stratified train/test split
- TF-IDF text features plus engineered features such as missing company profile and missing salary
- Models compared: Logistic Regression, Linear SVM, Random Forest
- Final model: Linear SVM, evaluated with 5-fold cross-validation

Results (5-fold CV, fake class)
Precision 0.84, Recall 0.83, F1 0.84, PR-AUC 0.91

Run the demo
pip install -r requirements.txt
streamlit run app.py

Limitations
The dataset is old, small on fraud examples, and contains repeated scam campaigns, so the model may not generalize to new scams. This is an educational tool, not a guarantee.
