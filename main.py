import numpy as np
import pandas as pdfrom sklearn.linear_model import LinearRegression
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')
class WaterUsageOptimizer:
 def __init__(self):
 self.model = None
 self.scaler = StandardScaler()
 self.is_fitted = False
 self.df = None
 self.metrics = {}

 def load_data(self, filepath):
 """Load data from CSV"""
 self.df = pd.read_csv(filepath)
 self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
 self.df.set_index('timestamp', inplace=True)
 self.df = self.df.sort_index()
 print(f" Loaded {len(self.df)} records from {filepath}")
 return self.df

 def load_data_from_df(self, df):
 """Load from DataFrame"""
 self.df = df.copy()
 self.df['timestamp'] = pd.to_datetime(self.df['timestamp'])
 self.df.set_index('timestamp', inplace=True)
 self.df = self.df.sort_inde self.df['month'] = self.df.index.month
 self.df['is_weekend'] = (self.df['dayofweek'] >= 5).astype(int)

 for lag in [1, 24, 168]:
 self.df[f'usage_lag_{lag}'] = self.df['usage'].shift(lag)

 self.df['usage_rolling_mean_24'] = self.df['usage'].rolling(24).mean()
 self.df['usage_rolling_std_24'] = self.df['usage'].rolling(24).std()

 if 'temperature' in self.df.columns:
 self.df['temp_lag_1'] = self.df['temperature'].shift(1)

 self.df.dropna(inplace=True)
 print(f" Features ready: {len(self.df)} records")

 def train(self):
 """Train ML model"""
 feature_cols = ['hour', 'dayofweek', 'month', 'is_weekend']
 feature_cols += [col for col in self.df.columns if 'lag_' in col or 'rolling_' in col] if 'temp_lag_1' in self.df.columns:
 feature_cols.append('temp_lag_1')

 X = self.df[feature_cols]
 y = self.df['usage' y_pred = self.model.predict(X_test_scaled)
 self.metrics = {
 'r2': r2_score(y_test, y_pred),
 'rmse': np.sqrt(mean_squared_error(y_test, y_pred))
 }

 self.is_fitted = True
 print(f" Model trained! R²={self.metrics['r2']:.3f}, RMSE={self.metrics['rmse']:.1f}")

 def forecast(self, hours=48):
 """Predict next 48 hours"""
 if not self.is_fitted:
 raise ValueError("Train model first!")

 feature_cols = ['hour', 'dayofweek', 'month', 'is_weekend']
 feature_cols += [col for col in self.df.columns if 'lag_' in col or 'rolling_' in col] if 'temp_lag_1' in self.df.columns:
feature_cols.append('temp_lag_1')

 X = self.df[feature_cols].tail(168)
 forecasts = [ current_X['is_weekend'] = int(future_time.weekday() >= 5)

 if i == 0:
 current_X['usage_lag_1'] = self.df['usage'].iloc[-1]
 else:
 current_X['usage_lag_1'] = forecasts[-1]

 X_scaled = self.scaler.transform(current_X)
 pred = max(0, self.model.predict(X_scaled)[0])
 forecasts.append(pred)

 forecast_times = pd.date_range(self.df.index[-1] + timedelta(hours=1), periods=hours, freq='h')
 return pd.Series(forecasts, index=forecast_times)

 def optimize(self, forecast):
 """Optimize schedule to save money"""
 peak_hours = [17,18,19,20] # 5-8 PM peak pricingbase_price, peak_price = 0.1, 0.25
 base_price, peak_price = 0.1, 0.25

 # Original cost
 orig_cost = 0
 for t, usage in forecast.items():
 price = peak_price if t.hour in peak_hours else base_price optimized = forecast.copy()
 for hour in peak_hours:
 peak_mask = optimized.index.hour == hour
 peak_usage = optimized[peak_mask].sum()
 shift = peak_usage * 0.2

 # Move to off-peak hours
 off_peak = optimized[~optimized.index.hour.isin(peak_hours)]
 if len(off_peak) > 0:
 optimized[peak_mask] -= shift
 off_peak.iloc[:int(shift/len(off_peak)*10)] += shift/10
 opt_cost = 0
 for t, usage in optimized.items():
 price = peak_price if t.hour in peak_hours else base_price
 opt_cost += usage * price
opt_cost = 0
 for t, usage in optimized.items():
 price = peak_price if t.hour in peak_hours else base_price
 opt_cost += usage 

 return {
 'forecast': forecast,
 'optimized': optimized,
 'orig_cost': orig_cost,
 'opt_cost': opt_cost,
 'savings': orig_cost - opt_cost,
 'savings_pct': (orig_cost - opt_cost)/orig_cost * 100
return {
 'forecast': forecast,
 'optimized': optimized,
 'orig_cost': orig_cost,
 'opt_cost': opt_cost,
 'savings': orig_cost - opt_cost,
 'savings_pct': (orig_cost - opt_cost)/orig_cost * 100
} def plot(self, results):
 """Show results" fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))

 # Usage plot
 ax1.plot(results['forecast'], 'r--', label='Forecast', linewidth=2)
 ax1.plot(results['optimized'], 'g-', label='Optimized', linewidth=2)
 ax1.set_title('Water Usage Optimization')
 ax1.set_ylabel('Liters/hour')
 ax1.legend()
 ax1.grid(True, alpha=0.3)

 # Cost savings
 ax2.bar(['Original', 'Optimized'], [results['orig_cost'], results['opt_cost']],
 color=['red', 'green'], alpha=0.7)
 ax2.set_title('Cost Savings')
 ax2.set_ylabel('Cost ($)'plt.tight_layout()
 plt.show()
 print(f" SAVINGS: ${results['savings']:.2f} ({results['savings_pct']:.1f}%)")
def generate_data():
 """Create realistic data file"""
 dates = pd.date_range('2024-01-01', periods=720, freq='h') # 30 days
 hourly_pattern = [40,38,36,34,33,35,45,65,85,95,100,105,110,112,113,114,115,118,120,115,105,90,75,55]
 base_usage = np.tile(hourly_pattern, 30)

 usage = base_usage + np.random.normal(0, 8, 720)
 temp = 22 + 8*np.sin(2*np.pi*np.arange(720)/24) + np.random.normal(0, 2, 720)

 df = pd.DataFrame({'timestamp': dates, 'usage': np.maximum(25, usage), 'temperature': temp})
 df.to_csv('water_usage.csv', in print(" Created water_usage.csv (30 days data)")
 return df
# MAIN EXECUTION
if __name__ == "__main__":
 # Step 1: Create data
 df = generate_data()

 # Step 2: Train model
 optimizer = WaterUsageOptimizer()
 optimizer.load_data_from_df(df)
 optimizer.feature_engineering()
 optimizer.train()

 # Step 3: Forecast & Optimize
 forecast = optimizer.forecast(48)
 results = optimizer.optimize(forecast) # Step 4: Show results
 optimizer.plot(results)

 print("\n COMPLETE! Check water_usage.csv for your data")
