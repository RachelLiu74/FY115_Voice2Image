"""
Azure Image Generation API Test Script
Tests the image generation endpoint with different configurations
"""
import asyncio
import httpx
import os
import json
from dotenv import load_dotenv

load_dotenv()

ENDPOINT = os.getenv("AZURE_IMAGE_ENDPOINT")
API_KEY = os.getenv("AZURE_IMAGE_API_KEY")

async def test_image_api(prompt: str, test_name: str):
    """Test Azure Image Generation API"""
    print(f"\n{'='*60}")
    print(f"Test: {test_name}")
    print(f"{'='*60}")
    print(f"Endpoint: {ENDPOINT}")
    print(f"Prompt: {prompt}")
    
    headers = {
        'api-key': API_KEY,
        'Content-Type': 'application/json'
    }
    
    # Test different payload formats
    payloads = [
        {
            "name": "Format 1 (with all params)",
            "data": {
                'prompt': prompt,
                'size': '1024x1024',
                'quality': 'medium',
                'output_format': 'png',
                'output_compression': 100,
                'n': 1
            }
        },
        {
            "name": "Format 2 (minimal params)",
            "data": {
                'prompt': prompt,
                'n': 1
            }
        },
        {
            "name": "Format 3 (without output_format)",
            "data": {
                'prompt': prompt,
                'size': '1024x1024',
                'quality': 'standard',
                'n': 1
            }
        },
        {
            "name": "Format 4 (with response_format)",
            "data": {
                'prompt': prompt,
                'size': '1024x1024',
                'n': 1,
                'response_format': 'b64_json'
            }
        }
    ]
    
    for payload_config in payloads:
        print(f"\n--- Testing {payload_config['name']} ---")
        print(f"Payload: {json.dumps(payload_config['data'], indent=2)}")
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    ENDPOINT,
                    headers=headers,
                    json=payload_config['data']
                )
                
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"✅ SUCCESS!")
                    print(f"Response keys: {list(result.keys())}")
                    if 'data' in result:
                        print(f"Data items: {len(result['data'])}")
                        if result['data']:
                            print(f"First item keys: {list(result['data'][0].keys())}")
                    return True
                else:
                    print(f"❌ FAILED!")
                    print(f"Response: {response.text}")
                    
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
    
    return False

async def test_different_auth_methods(prompt: str):
    """Test different authentication methods"""
    print(f"\n{'='*60}")
    print(f"Testing Different Authentication Methods")
    print(f"{'='*60}")
    
    auth_methods = [
        {
            "name": "Bearer Token",
            "headers": {
                'Authorization': f'Bearer {API_KEY}',
                'Content-Type': 'application/json'
            }
        },
        {
            "name": "api-key Header",
            "headers": {
                'api-key': API_KEY,
                'Content-Type': 'application/json'
            }
        },
        {
            "name": "Ocp-Apim-Subscription-Key",
            "headers": {
                'Ocp-Apim-Subscription-Key': API_KEY,
                'Content-Type': 'application/json'
            }
        }
    ]
    
    payload = {
        'prompt': prompt,
        'size': '1024x1024',
        'n': 1
    }
    
    for auth_method in auth_methods:
        print(f"\n--- Testing {auth_method['name']} ---")
        
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    ENDPOINT,
                    headers=auth_method['headers'],
                    json=payload
                )
                
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    print(f"✅ SUCCESS with {auth_method['name']}!")
                    return auth_method['name']
                else:
                    print(f"❌ FAILED")
                    print(f"Response: {response.text[:500]}")
                    
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
    
    return None

async def main():
    print("="*60)
    print("Azure Image Generation API Test Suite")
    print("="*60)
    
    if not ENDPOINT or not API_KEY:
        print("❌ ERROR: AZURE_IMAGE_ENDPOINT or AZURE_IMAGE_API_KEY not set in .env")
        return
    
    test_prompt = "A red fox in an autumn forest"
    
    # Test 1: Different authentication methods
    successful_auth = await test_different_auth_methods(test_prompt)
    
    if successful_auth:
        print(f"\n{'='*60}")
        print(f"✅ Found working auth method: {successful_auth}")
        print(f"{'='*60}")
    else:
        # Test 2: Different payload formats
        await test_image_api(test_prompt, "Payload Format Testing")
    
    print("\n" + "="*60)
    print("Test Suite Complete")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
