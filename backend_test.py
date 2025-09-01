import requests
import sys
import json
from datetime import datetime

class AIImageGeneratorAPITester:
    def __init__(self, base_url="https://creativeimg.preview.emergentagent.com/api"):
        self.base_url = base_url
        self.token = None
        self.tests_run = 0
        self.tests_passed = 0
        self.test_email = "test+new@example.com"
        self.test_password = "test123"

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}{endpoint}"
        test_headers = {'Content-Type': 'application/json'}
        
        if headers:
            test_headers.update(headers)
        
        if self.token and 'Authorization' not in test_headers:
            test_headers['Authorization'] = f'Bearer {self.token}'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=test_headers, timeout=30)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=test_headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=test_headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:200]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text}")

            return success, response.json() if response.text and response.status_code < 500 else {}

        except requests.exceptions.Timeout:
            print(f"❌ Failed - Request timeout (30s)")
            return False, {}
        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_register(self):
        """Test user registration"""
        success, response = self.run_test(
            "User Registration",
            "POST",
            "/auth/register",
            200,
            data={"email": self.test_email, "password": self.test_password}
        )
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   ✅ Token received: {self.token[:20]}...")
            return True
        return False

    def test_login(self):
        """Test user login"""
        success, response = self.run_test(
            "User Login",
            "POST",
            "/auth/login",
            200,
            data={"email": self.test_email, "password": self.test_password}
        )
        if success and 'access_token' in response:
            self.token = response['access_token']
            print(f"   ✅ Token received: {self.token[:20]}...")
            return True
        return False

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials"""
        success, response = self.run_test(
            "Invalid Login",
            "POST",
            "/auth/login",
            401,
            data={"email": "wrong@example.com", "password": "wrongpass"}
        )
        return success

    def test_generate_image(self):
        """Test image generation"""
        if not self.token:
            print("❌ No token available for image generation test")
            return False, None

        success, response = self.run_test(
            "Image Generation",
            "POST",
            "/generate-image",
            200,
            data={
                "prompt": "Un chat dans un jardin fleuri",
                "model": "gpt-image-1",
                "size": "1024x1024",
                "style": "natural"
            }
        )
        
        if success and 'image_base64' in response:
            print(f"   ✅ Image generated with ID: {response.get('id')}")
            return True, response.get('id')
        return False, None

    def test_get_my_images(self):
        """Test retrieving user's images"""
        if not self.token:
            print("❌ No token available for get images test")
            return False

        success, response = self.run_test(
            "Get My Images",
            "GET",
            "/my-images",
            200
        )
        
        if success:
            print(f"   ✅ Retrieved {len(response)} images")
            return True
        return False

    def test_unauthorized_access(self):
        """Test accessing protected endpoint without token"""
        success, response = self.run_test(
            "Unauthorized Access",
            "GET",
            "/my-images",
            401,
            headers={'Authorization': 'Bearer invalid_token'}
        )
        return success

    def test_cleanup_expired(self):
        """Test cleanup endpoint"""
        success, response = self.run_test(
            "Cleanup Expired Images",
            "DELETE",
            "/cleanup-expired",
            200
        )
        
        if success:
            print(f"   ✅ Deleted {response.get('deleted_count', 0)} expired images")
            return True
        return False

def main():
    print("🚀 Starting AI Image Generator API Tests")
    print("=" * 50)
    
    tester = AIImageGeneratorAPITester()
    
    # Test sequence
    print("\n📝 Testing Authentication Flow...")
    
    # Try to register (might fail if user exists, that's ok)
    register_success = tester.test_register()
    
    # If registration failed, try login (user might already exist)
    if not register_success:
        print("\n🔄 Registration failed, trying login...")
        login_success = tester.test_login()
        if not login_success:
            print("❌ Both registration and login failed, stopping tests")
            return 1
    
    # Test invalid login
    tester.test_login_invalid_credentials()
    
    # Test unauthorized access
    tester.test_unauthorized_access()
    
    print("\n🖼️ Testing Image Generation...")
    
    # Test image generation (this might take time due to AI processing)
    print("⏳ Note: Image generation may take up to 60 seconds...")
    image_success, image_id = tester.test_generate_image()
    
    # Test getting user's images
    tester.test_get_my_images()
    
    # Test cleanup endpoint
    tester.test_cleanup_expired()
    
    # Print final results
    print("\n" + "=" * 50)
    print(f"📊 Final Results: {tester.tests_passed}/{tester.tests_run} tests passed")
    
    if tester.tests_passed == tester.tests_run:
        print("🎉 All tests passed!")
        return 0
    else:
        failed_tests = tester.tests_run - tester.tests_passed
        print(f"⚠️ {failed_tests} test(s) failed")
        return 1

if __name__ == "__main__":
    sys.exit(main())