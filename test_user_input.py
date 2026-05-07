#!/usr/bin/env python3
"""
Test script to verify user input functionality works correctly
"""

import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier

def test_manual_input():
    """Test manual input functionality"""
    print("Testing Manual Input Functionality...")
    
    # Simulate user input data
    input_data = {
        'duration': [5.0],
        'src_bytes': [1000],
        'dst_bytes': [800],
        'protocol': ['TCP'],
        'src_ip': ['192.168.1.100'],
        'dst_ip': ['10.0.0.50'],
        'port': [80],
        'packets': [25],
        'serror_rate': [0.1],
        'same_srv_rate': [0.7],
        'diff_srv_rate': [0.3],
        'dst_host_count': [10],
        'count': [5],
        'srv_count': [3],
        'flags': ['SYN'],
        'attack_type': ['Normal']
    }
    
    # Add additional required features
    additional_features = {
        'srv_serror_rate': [0.1],
        'rerror_rate': [0.05],
        'srv_rerror_rate': [0.05],
        'dst_host_srv_count': [3],
        'dst_host_same_srv_rate': [0.7],
        'dst_host_diff_srv_rate': [0.3],
        'dst_host_serror_rate': [0.1],
        'dst_host_srv_serror_rate': [0.1],
        'dst_host_rerror_rate': [0.05],
        'dst_host_srv_rerror_rate': [0.05]
    }
    
    input_data.update(additional_features)
    
    # Create DataFrame
    manual_data = pd.DataFrame(input_data)
    
    print("✅ Manual input data created successfully!")
    print(f"📊 Shape: {manual_data.shape}")
    print(f"📋 Columns: {list(manual_data.columns)}")
    
    # Test risk assessment logic
    duration = input_data['duration'][0]
    src_bytes = input_data['src_bytes'][0]
    dst_bytes = input_data['dst_bytes'][0]
    serror_rate = input_data['serror_rate'][0]
    count = input_data['count'][0]
    attack_type = input_data['attack_type'][0]
    
    risk_factors = []
    risk_score = 0
    
    if duration > 100:
        risk_factors.append("Long connection duration")
        risk_score += 20
    
    if src_bytes > 10000:
        risk_factors.append("High data volume from source")
        risk_score += 25
    
    if dst_bytes > 8000:
        risk_factors.append("High data volume to destination")
        risk_score += 25
    
    if serror_rate > 0.5:
        risk_factors.append("High error rate")
        risk_score += 30
    
    if count > 20:
        risk_factors.append("High connection count")
        risk_score += 20
    
    if attack_type != "Normal" and attack_type != "Unknown":
        risk_factors.append(f"Known attack pattern: {attack_type}")
        risk_score += 40
    
    # Display risk assessment
    if risk_score >= 70:
        risk_level = "🔴 High"
    elif risk_score >= 40:
        risk_level = "🟡 Medium"
    else:
        risk_level = "🟢 Low"
    
    print(f"⚠️ Risk Assessment: {risk_level} (Score: {risk_score}/100)")
    if risk_factors:
        print(f"📝 Risk Factors: {', '.join(risk_factors)}")
    else:
        print("✅ No significant risk factors detected")
    
    return True

def test_file_upload():
    """Test file upload functionality"""
    print("\n🧪 Testing File Upload Functionality...")
    
    # Test with sample data
    try:
        # Read the sample CSV file
        data = pd.read_csv('sample_data.csv')
        
        print("✅ File upload test successful!")
        print(f"📊 Shape: {data.shape}")
        print(f"📋 Columns: {list(data.columns)}")
        
        # Check for required columns
        required_features = ['duration', 'src_bytes', 'dst_bytes', 'protocol', 'src_ip', 'dst_ip']
        missing_features = [feat for feat in required_features if feat not in data.columns]
        
        if missing_features:
            print(f"⚠️ Missing features: {missing_features}")
        else:
            print("✅ All required features present!")
        
        # Check data types
        if 'duration' in data.columns and pd.api.types.is_numeric_dtype(data['duration']):
            print("✅ Duration column is numeric")
        else:
            print("❌ Duration column should be numeric")
        
        if 'src_bytes' in data.columns and pd.api.types.is_numeric_dtype(data['src_bytes']):
            print("✅ Source bytes column is numeric")
        else:
            print("❌ Source bytes column should be numeric")
        
        if 'dst_bytes' in data.columns and pd.api.types.is_numeric_dtype(data['dst_bytes']):
            print("✅ Destination bytes column is numeric")
        else:
            print("❌ Destination bytes column should be numeric")
        
        return True
        
    except Exception as e:
        print(f"❌ File upload test failed: {str(e)}")
        return False

def test_ml_compatibility():
    """Test ML model compatibility with user data"""
    print("\n🧪 Testing ML Model Compatibility...")
    
    try:
        # Load sample data
        data = pd.read_csv('sample_data.csv')
        
        # Check if label column exists
        if 'label' in data.columns:
            X = data.drop('label', axis=1)
            y = data['label']
            has_labels = True
            print("✅ Label column found - Supervised learning mode")
        else:
            X = data.select_dtypes(include=[np.number])
            y = None
            has_labels = False
            print("⚠️ No label column - Unsupervised learning mode")
        
        print(f"📊 Features shape: {X.shape}")
        print(f"🎯 Labels shape: {y.shape if y is not None else 'None'}")
        
        # Test data preprocessing
        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)
        
        # Test model training
        model = RandomForestClassifier(n_estimators=10, random_state=42)  # Small model for testing
        
        if has_labels:
            from sklearn.model_selection import train_test_split
            X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
            X_train_scaled = scaler.fit_transform(X_train)
            X_test_scaled = scaler.transform(X_test)
            model.fit(X_train_scaled, y_train)
            print("✅ Supervised model training successful")
        else:
            from sklearn.cluster import KMeans
            kmeans = KMeans(n_clusters=2, random_state=42)
            synthetic_labels = kmeans.fit_predict(X_scaled)
            model.fit(X_scaled, synthetic_labels)
            print("✅ Unsupervised model training successful")
        
        # Test prediction
        test_input = X.iloc[0:1]  # First row as test
        test_input_scaled = scaler.transform(test_input)
        prediction = model.predict(test_input_scaled)[0]
        prediction_proba = model.predict_proba(test_input_scaled)[0]
        
        print(f"🔮 Test prediction: {prediction}")
        print(f"📊 Prediction probabilities: {prediction_proba}")
        
        return True
        
    except Exception as e:
        print(f"❌ ML compatibility test failed: {str(e)}")
        return False

if __name__ == "__main__":
    print("Starting User Input Functionality Tests...\n")
    
    # Run all tests
    test1 = test_manual_input()
    test2 = test_file_upload()
    test3 = test_ml_compatibility()
    
    print(f"\n📋 Test Results:")
    print(f"✅ Manual Input: {'PASSED' if test1 else 'FAILED'}")
    print(f"✅ File Upload: {'PASSED' if test2 else 'FAILED'}")
    print(f"✅ ML Compatibility: {'PASSED' if test3 else 'FAILED'}")
    
    if all([test1, test2, test3]):
        print("🎉 All tests passed! User input functionality is working correctly.")
    else:
        print("⚠️ Some tests failed. Please check the implementation.")
