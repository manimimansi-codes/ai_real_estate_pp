# app.py - Without Admin Features
from functools import wraps
import traceback
from flask import Flask, render_template, request, redirect, url_for, session, jsonify
from database import Database
from model import PricePredictor
import numpy as np

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_in_production'

db = Database()
predictor = PricePredictor()

@app.route('/')
def home():
    if 'user_id' in session:
        return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            name = request.form.get('name', '').strip()
            email = request.form.get('email', '').strip()
            password = request.form.get('password', '').strip()
            
            if not all([name, email, password]):
                return render_template('register.html', error="All fields are required!")
            
            if len(password) < 4:
                return render_template('register.html', error="Password must be at least 4 characters!")
            
            if db.register_user(name, email, password, None):
                return redirect(url_for('login'))
            else:
                return render_template('register.html', error="Email already exists!")
        except Exception as e:
            print(f"Registration error: {e}")
            return render_template('register.html', error="Registration failed.")
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = db.authenticate_user(email, password)
        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error="Invalid credentials!")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    try:
        user_predictions = db.get_user_predictions(session['user_id'])
        
        predictions_list = []
        for pred in user_predictions:
            pred_dict = {
                'id': pred[0],
                'area': pred[1],
                'bedrooms': pred[2],
                'location': pred[3],
                'age': pred[4],
                'floor': pred[5],
                'facing': pred[6],
                'price': pred[7],
                'date': pred[8]
            }
            predictions_list.append(pred_dict)
        
        return render_template('dashboard.html', 
                             user_name=session['user_name'], 
                             predictions=predictions_list)
    except Exception as e:
        print(f"Dashboard error: {e}")
        return render_template('dashboard.html', 
                             user_name=session['user_name'], 
                             predictions=[])

@app.route('/predict', methods=['GET', 'POST'])
def predict():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        try:
            area = float(request.form.get('area', 0))
            bedrooms = int(request.form.get('bedrooms', 0))
            location = request.form.get('location', '').lower()
            age = int(request.form.get('age', 0))
            floor = request.form.get('floor', 'Mid')
            facing = request.form.get('facing', 'North')
            
            if area < 200 or area > 10000:
                return render_template('predict.html', 
                                     error="❌ Area must be between 200 and 10,000 sq ft!",
                                     locations=predictor.location_map.keys())
            
            if bedrooms < 1 or bedrooms > 4:
                return render_template('predict.html', 
                                     error="❌ Bedrooms must be between 1 and 4 only!",
                                     locations=predictor.location_map.keys())
            
            if age < 0 or age > 30:
                return render_template('predict.html', 
                                     error="❌ Property age must be between 0 and 30 years!",
                                     locations=predictor.location_map.keys())
            
            if not location or location not in predictor.location_map:
                return render_template('predict.html', 
                                     error="❌ Please select a valid location!",
                                     locations=predictor.location_map.keys())
            
            location_encoded = predictor.location_map.get(location, 0)
            features = np.array([[area, location_encoded, bedrooms, age]])
            price = predictor.predict(features)
            
            bathrooms = 2
            db.save_prediction(session['user_id'], area, bedrooms, bathrooms, location, age, floor, facing, float(price))
            
            return render_template('predict.html', 
                                 prediction=f"₹{price:,.2f}", 
                                 form_data=request.form,
                                 locations=predictor.location_map.keys())
        except Exception as e:
            print(f"Prediction error: {e}")
            return render_template('predict.html', 
                                 error="❌ An error occurred during prediction.",
                                 locations=predictor.location_map.keys())
    
    return render_template('predict.html', locations=predictor.location_map.keys())

@app.route('/delete_prediction/<int:prediction_id>', methods=['POST'])
def delete_prediction(prediction_id):
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    
    try:
        success = db.delete_prediction(prediction_id, session['user_id'])
        if success:
            return jsonify({'success': True, 'message': 'Prediction deleted successfully'})
        else:
            return jsonify({'success': False, 'error': 'Prediction not found'}), 404
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/delete_all_predictions', methods=['POST'])
def delete_all_predictions():
    if 'user_id' not in session:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    
    try:
        count = db.delete_all_predictions(session['user_id'])
        return jsonify({'success': True, 'count': count, 'message': f'Deleted {count} predictions'})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)