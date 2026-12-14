# model.py - Updated for Kaggle dataset
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import LabelEncoder
import pickle
import os

class PricePredictor:
    def __init__(self):
        # Location mapping based on your dataset
        self.location_map = {
            'mumbai': 1, 'delhi': 2, 'bangalore': 3, 'hyderabad': 4, 'pune': 5
        }
        self.model = None
        self.encoder = LabelEncoder()
        self.load_or_train_model()
    
    def load_and_prepare_data(self):
        """Load the CSV file and prepare data for training"""
        try:
            # Read the CSV file
            df = pd.read_csv('housing_dataset_no_5bhk.csv')
            print(f"✅ Loaded {len(df)} records from dataset")
            
            # Check for missing values
            print(f"Missing values: {df.isnull().sum().to_dict()}")
            
            # Drop any rows with missing values
            df = df.dropna()
            
            # Encode locations
            location_encoded = self.encoder.fit_transform(df['location'])
            
            # Prepare features: area, location_encoded, bedrooms, age
            X = np.column_stack([
                df['area'].values,
                location_encoded,
                df['bedrooms'].values,
                df['age'].values
            ])
            
            # Target variable
            y = df['price'].values
            
            print(f"✅ Data prepared: X shape={X.shape}, y shape={y.shape}")
            print(f"📍 Unique locations: {df['location'].unique()}")
            print(f"🏠 Bedroom range: {df['bedrooms'].min()} to {df['bedrooms'].max()}")
            print(f"📐 Area range: {df['area'].min():.0f} to {df['area'].max():.0f} sq ft")
            print(f"💰 Price range: ₹{y.min():,.0f} to ₹{y.max():,.0f}")
            
            return X, y
        except Exception as e:
            print(f"❌ Error loading dataset: {e}")
            return None, None
    
    def load_or_train_model(self):
        """Load existing model or train a new one"""
        model_path = 'price_model.pkl'
        
        if os.path.exists(model_path):
            try:
                with open(model_path, 'rb') as f:
                    self.model = pickle.load(f)
                print("✅ Model loaded from file")
                return
            except:
                print("⚠️ Could not load model, training new one...")
        
        # Load and prepare data
        X, y = self.load_and_prepare_data()
        
        if X is None or y is None:
            print("❌ Could not load dataset. Using synthetic data as fallback...")
            X, y = self.generate_fallback_data()
        
        # Train the model
        self.model = LinearRegression()
        self.model.fit(X, y)
        
        # Save the model
        with open(model_path, 'wb') as f:
            pickle.dump(self.model, f)
        
        # Print model performance
        score = self.model.score(X, y)
        print(f"✅ Model trained successfully! R² Score: {score:.4f}")
        print(f"📊 Feature coefficients:")
        print(f"   Area: {self.model.coef_[0]:.2f}")
        print(f"   Location: {self.model.coef_[1]:.2f}")
        print(f"   Bedrooms: {self.model.coef_[2]:.2f}")
        print(f"   Age: {self.model.coef_[3]:.2f}")
        print(f"   Intercept: {self.model.intercept_:.2f}")
    
    def generate_fallback_data(self):
        """Generate synthetic data if CSV not found"""
        np.random.seed(42)
        n_samples = 1000
        
        areas = np.random.uniform(400, 5000, n_samples)
        locations = np.random.randint(0, 5, n_samples)
        bedrooms = np.random.randint(1, 5, n_samples)
        ages = np.random.randint(0, 30, n_samples)
        
        # Base price formula
        price = (areas * 5000 + 
                locations * 2000000 + 
                bedrooms * 1500000 - 
                ages * 50000 +
                np.random.normal(0, 1000000, n_samples))
        
        price = np.maximum(price, 1000000)
        
        X = np.column_stack([areas, locations, bedrooms, ages])
        y = price
        
        return X, y
    
    def predict(self, features):
        """Predict price for given features"""
        if self.model is None:
            self.load_or_train_model()
        
        # features should be [area, bedrooms, location_encoded, age]
        prediction = self.model.predict(features)[0]
        return max(prediction, 100000)  # Minimum price ₹1,00,000