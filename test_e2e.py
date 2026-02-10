"""
End-to-End Test: Upload Audio and Generate Image
Simulates the full frontend -> backend flow
"""
import asyncio
import httpx
import os
from pathlib import Path

BASE_URL = "http://localhost:5050"

async def test_voice_to_image_endpoint():
    """Test the /api/voice-to-image endpoint with a sample audio file"""
    print("="*60)
    print("Testing /api/voice-to-image Endpoint")
    print("="*60)
    
    # Create a small test audio file (empty wav header)
    # This is a minimal valid WAV file
    wav_header = bytes([
        0x52, 0x49, 0x46, 0x46,  # "RIFF"
        0x24, 0x00, 0x00, 0x00,  # File size - 8
        0x57, 0x41, 0x56, 0x45,  # "WAVE"
        0x66, 0x6D, 0x74, 0x20,  # "fmt "
        0x10, 0x00, 0x00, 0x00,  # Subchunk size
        0x01, 0x00,              # Audio format (PCM)
        0x01, 0x00,              # Number of channels
        0x44, 0xAC, 0x00, 0x00,  # Sample rate (44100)
        0x88, 0x58, 0x01, 0x00,  # Byte rate
        0x02, 0x00,              # Block align
        0x10, 0x00,              # Bits per sample
        0x64, 0x61, 0x74, 0x61,  # "data"
        0x00, 0x00, 0x00, 0x00   # Data size
    ])
    
    test_audio_path = Path("test_audio.wav")
    with open(test_audio_path, 'wb') as f:
        f.write(wav_header)
    
    print(f"\n✅ Created test audio file: {test_audio_path}")
    
    try:
        # Test 1: Check health endpoint
        print(f"\n--- Test 1: Health Check ---")
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health")
            print(f"Status: {response.status_code}")
            print(f"Response: {response.json()}")
        
        # Test 2: Try uploading audio file
        print(f"\n--- Test 2: Upload Audio File ---")
        
        with open(test_audio_path, 'rb') as audio_file:
            files = {
                'audio': ('test_audio.wav', audio_file, 'audio/wav')
            }
            data = {
                'enhance_prompt': 'true'
            }
            
            print(f"Sending POST to {BASE_URL}/api/voice-to-image")
            print(f"Files: {list(files.keys())}")
            print(f"Data: {data}")
            
            async with httpx.AsyncClient(timeout=180.0) as client:
                response = await client.post(
                    f"{BASE_URL}/api/voice-to-image",
                    files=files,
                    data=data
                )
                
                print(f"\nStatus Code: {response.status_code}")
                print(f"Response Headers: {dict(response.headers)}")
                print(f"Response Body: {response.text[:1000]}")
                
                if response.status_code == 200:
                    result = response.json()
                    print(f"\n✅ SUCCESS!")
                    print(f"Transcript: {result.get('transcript', 'N/A')}")
                    print(f"Language: {result.get('language', 'N/A')}")
                    print(f"Image URL: {result.get('image_url', 'N/A')}")
                else:
                    print(f"\n❌ FAILED with status {response.status_code}")
    
    finally:
        # Cleanup
        if test_audio_path.exists():
            test_audio_path.unlink()
            print(f"\n🗑️  Cleaned up test file")

async def test_transcribe_only():
    """Test the /api/transcribe endpoint separately"""
    print("\n" + "="*60)
    print("Testing /api/transcribe Endpoint (STT Only)")
    print("="*60)
    
    test_audio_path = Path("test_audio.wav")
    wav_header = bytes([
        0x52, 0x49, 0x46, 0x46, 0x24, 0x00, 0x00, 0x00,
        0x57, 0x41, 0x56, 0x45, 0x66, 0x6D, 0x74, 0x20,
        0x10, 0x00, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00,
        0x44, 0xAC, 0x00, 0x00, 0x88, 0x58, 0x01, 0x00,
        0x02, 0x00, 0x10, 0x00, 0x64, 0x61, 0x74, 0x61,
        0x00, 0x00, 0x00, 0x00
    ])
    
    with open(test_audio_path, 'wb') as f:
        f.write(wav_header)
    
    try:
        with open(test_audio_path, 'rb') as audio_file:
            files = {
                'audio': ('test_audio.wav', audio_file, 'audio/wav')
            }
            
            async with httpx.AsyncClient(timeout=180.0) as client:
                response = await client.post(
                    f"{BASE_URL}/api/transcribe",
                    files=files
                )
                
                print(f"Status Code: {response.status_code}")
                print(f"Response: {response.text[:500]}")
    
    finally:
        if test_audio_path.exists():
            test_audio_path.unlink()

async def test_image_generation_directly():
    """Test image generation with a simple text prompt"""
    print("\n" + "="*60)
    print("Testing Direct Image Generation")
    print("="*60)
    
    from image_service import get_image_service
    
    try:
        service = get_image_service()
        print(f"✅ Image service initialized")
        print(f"Endpoint: {service.endpoint}")
        print(f"Static dir: {service.static_dir}")
        
        prompt = "A simple red circle on white background"
        print(f"\nGenerating image with prompt: {prompt}")
        
        result = await service.generate_and_save_image(
            prompt=prompt,
            enhance_prompt=False
        )
        
        print(f"\n✅ Image generated successfully!")
        print(f"Image URL: {result['image_url']}")
        print(f"Filename: {result['filename']}")
        print(f"File path: {result['file_path']}")
        
        # Verify file exists
        if Path(result['file_path']).exists():
            print(f"✅ File verified on disk")
        else:
            print(f"❌ File not found on disk")
        
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
        import traceback
        traceback.print_exc()

async def main():
    print("\n" + "="*60)
    print("Voice-to-Image E2E Test Suite")
    print("="*60)
    
    # Test 1: Direct image generation (bypasses STT)
    await test_image_generation_directly()
    
    # Test 2: Transcribe endpoint
    await test_transcribe_only()
    
    # Test 3: Full voice-to-image flow
    await test_voice_to_image_endpoint()
    
    print("\n" + "="*60)
    print("Test Suite Complete")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(main())
