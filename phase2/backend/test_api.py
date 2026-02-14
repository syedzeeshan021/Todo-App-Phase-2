import requests
import json

# Test the API endpoints
BASE_URL = "http://127.0.0.1:5000"

def test_signup():
    """Test the signup endpoint"""
    url = f"{BASE_URL}/api/auth/signup"
    payload = {
        "email": "test@example.com",
        "password": "TestPass123!",
        "name": "Test User"
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Signup response status: {response.status_code}")
        print(f"Signup response: {response.text}")
        return response
    except Exception as e:
        print(f"Error during signup test: {e}")
        return None

def test_signin():
    """Test the signin endpoint"""
    url = f"{BASE_URL}/api/auth/signin"
    payload = {
        "email": "test@example.com",
        "password": "TestPass123!"
    }
    
    try:
        response = requests.post(url, json=payload)
        print(f"Signin response status: {response.status_code}")
        print(f"Signin response: {response.text}")
        return response
    except Exception as e:
        print(f"Error during signin test: {e}")
        return None

def test_get_tasks():
    """Test the get tasks endpoint"""
    url = f"{BASE_URL}/api/users/123/tasks"  # Using placeholder user ID
    
    try:
        response = requests.get(url)
        print(f"Get tasks response status: {response.status_code}")
        print(f"Get tasks response: {response.text}")
        return response
    except Exception as e:
        print(f"Error during get tasks test: {e}")
        return None

if __name__ == "__main__":
    print("Testing API endpoints...")
    
    print("\n1. Testing signup:")
    signup_resp = test_signup()
    
    print("\n2. Testing signin:")
    signin_resp = test_signin()
    
    print("\n3. Testing get tasks:")
    tasks_resp = test_get_tasks()
    
    print("\nAPI testing completed.")