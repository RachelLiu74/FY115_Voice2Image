"""
Detailed Azure Image API Testing - Check Response Format
"""
import asyncio
import httpx
import os
import json
from dotenv import load_dotenv

load_dotenv()

ENDPOINT = os.getenv("AZURE_IMAGE_ENDPOINT")
API_KEY = os.getenv("AZURE_IMAGE_API_KEY")

async def test_full_generation():
    """Test full image generation and inspect response"""
    print("="*60)
    print("Testing Full Image Generation Flow")
    print("="*60)
    
    headers = {
        'Authorization': f'Bearer {API_KEY}',
        'Content-Type': 'application/json'
    }
    
    # Test with exact parameters from image_service.py
    payload = {
        'prompt': 'A red fox in an autumn forest',
        'size': '1024x1024',
        'quality': 'medium',
        'output_format': 'png',
        'output_compression': 100,
        'n': 1
    }
    
    print(f"\nEndpoint: {ENDPOINT}")
    print(f"\nPayload:")
    print(json.dumps(payload, indent=2))
    
    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            print("\n⏳ Sending request...")
            response = await client.post(
                ENDPOINT,
                headers=headers,
                json=payload
            )
            
            print(f"\n✅ Status Code: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                print(f"\n✅ Response Structure:")
                print(f"  Top-level keys: {list(result.keys())}")
                
                if 'data' in result:
                    print(f"  Data array length: {len(result['data'])}")
                    if result['data']:
                        first_item = result['data'][0]
                        print(f"  First item keys: {list(first_item.keys())}")
                        
                        # Check for b64_json
                        if 'b64_json' in first_item:
                            b64_data = first_item['b64_json']
                            print(f"  ✅ b64_json found, length: {len(b64_data)} chars")
                            print(f"  Sample (first 100 chars): {b64_data[:100]}")
                        else:
                            print(f"  ❌ b64_json NOT found in response")
                            print(f"  Available data: {json.dumps(first_item, indent=2)[:500]}")
                        
                        # Check for url
                        if 'url' in first_item:
                            print(f"  ℹ️ URL found: {first_item['url']}")
                
                print(f"\n✅ Full response (first 1000 chars):")
                print(json.dumps(result, indent=2)[:1000])
                
            else:
                print(f"\n❌ Request failed!")
                print(f"Response: {response.text}")
                
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(test_full_generation())
