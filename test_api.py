#!/usr/bin/env python3
"""
Test script for Flask API endpoints
Run this script to test the API functionality
"""

import requests
import json
import time

BASE_URL = "http://127.0.0.1:5000"

def test_api():
    print("🧪 Testing Flask API...")
    
    # Test health endpoint
    print("\n1. Testing health endpoint...")
    response = requests.get(f"{BASE_URL}/api/public/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test user registration
    print("\n2. Testing user registration...")
    user_data = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "testpass123"
    }
    response = requests.post(f"{BASE_URL}/api/auth/register", json=user_data)
    print(f"Status: {response.status_code}")
    print(f"Response: {response.json()}")
    
    # Test user login
    print("\n3. Testing user login...")
    login_data = {
        "username": "testuser",
        "password": "testpass123"
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=login_data)
    print(f"Status: {response.status_code}")
    login_response = response.json()
    print(f"Response: {login_response}")
    
    if response.status_code == 200:
        token = login_response.get('access_token')
        headers = {'Authorization': f'Bearer {token}'}
        
        # Test protected endpoint
        print("\n4. Testing protected profile endpoint...")
        response = requests.get(f"{BASE_URL}/api/users/profile", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        
        # Test logout
        print("\n5. Testing logout...")
        response = requests.post(f"{BASE_URL}/api/auth/logout", headers=headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    
    # Test admin login
    print("\n6. Testing admin login...")
    admin_login = {
        "username": "admin",
        "password": "admin123"
    }
    response = requests.post(f"{BASE_URL}/api/auth/login", json=admin_login)
    print(f"Status: {response.status_code}")
    admin_response = response.json()
    print(f"Response: {admin_response}")
    
    if response.status_code == 200:
        admin_token = admin_response.get('access_token')
        admin_headers = {'Authorization': f'Bearer {admin_token}'}
        
        # Test admin endpoint
        print("\n7. Testing admin users endpoint...")
        response = requests.get(f"{BASE_URL}/api/admin/users", headers=admin_headers)
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
    
    print("\n✅ API testing completed!")

if __name__ == "__main__":
    try:
        test_api()
    except requests.exceptions.ConnectionError:
        print("❌ Connection error. Make sure the Flask app is running on http://localhost:5000")
    except Exception as e:
        print(f"❌ Error: {e}")
