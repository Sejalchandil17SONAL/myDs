# Complete TCS Stock Data Analysis using yfinance
# Step-by-step guide from installation to ML predictions

# STEP 1: INSTALLATION
# Run these commands in your terminal/command prompt:
"""
pip install yfinance
pip install pandas
pip install numpy
pip install matplotlib
pip install seaborn
pip install scikit-learn
"""

# Alternative installation (if above doesn't work):
"""
pip install yfinance pandas numpy matplotlib seaborn scikit-learn --upgrade
"""

# STEP 2: IMPORT LIBRARIES
import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, date
import pickle
import warnings
warnings.filterwarnings('ignore')
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_squared_error, r2_score
import numpy as np
from sklearn.model_selection import train_test_split
# print("🚀 Starting TCS Stock Analysis")
print("="*50)

# STEP 3: DATA COLLECTION
# print("📥 Step 1: Collecting TCS Data...")

# Create TCS ticker object
tcs = yf.Ticker("TCS.NS")

# Get historical stock data
# print("   Downloading historical prices...")
tcs_data = tcs.history(period="3y")  # 3 years of data
# print(f"   ✅ Stock data collected: {tcs_data.shape}")

# Get company information
# print("   Getting company information...")
tcs_info = tcs.info
# print(f"   ✅ Company info collected")

# Get financial statements
print("   Downloading financial statements...")
try:
    tcs_financials = tcs.quarterly_financials
    tcs_balance_sheet = tcs.quarterly_balance_sheet
    tcs_cashflow = tcs.quarterly_cashflow
    # print(f"   ✅ Financial data collected")
except Exception as e:
    print(f"   ⚠  Financial data partially available: {e}")
    tcs_financials = pd.DataFrame()
    tcs_balance_sheet = pd.DataFrame()
    tcs_cashflow = pd.DataFrame()

tcs_data = tcs.history(period="3y")  # 3 years of data
# print(f"   ✅ Stock data collected: {tcs_data.shape}")

price_range = tcs_data['High'] - tcs_data['Low']
# print(tcs_data.isnull().sum())
df= pd.DataFrame(tcs_data)
# tcs_data['Price_Change'] = tcs_data['Close'].diff()
df['Daily_Return'] = df['Close'].pct_change() * 100
df['Price_Change'] = df['Close'].diff()
# print(df.head())
# Features: all except Close
df.dropna(inplace=True)
X = df[["Open", "High", "Low"]]

# # Target: Close price
y = df["Close"]


# print("\nChecking for missing values:")
# print(df.isna().sum())

# # Split data into training and testing sets (80% train, 20% test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)   
# # Create and train the model

model = LinearRegression()
model.fit(X_train, y_train)

# # Make predictions
y_pred = model.predict(X_test)
y_train_pred = model.predict(X_train)
# # Evaluate performance
rmse = np.sqrt(mean_squared_error(y_test, y_pred))
train_rmse = np.sqrt(mean_squared_error(y_train, y_train_pred))
# r2 = r2_score(y_test, y_pred)

print(f"   ✅ Model trained. Test RMSE: {rmse:.2f}, Train RMSE: {train_rmse:.2f}")
with open('model.pkl', 'wb') as f:
    pickle.dump(model, f)