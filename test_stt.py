"""
Test Azure STT API with different configurations
"""
import asyncio
import httpx
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

ENDPOINT = os.getenv("AZURE_STT_ENDPOINT")
API_KEY = os.getenv("AZURE_STT_API_KEY")
MODEL = os.getenv("AZURE_STT_MODEL")

async def test_stt_auth_methods():
    """Test different authentication methods for STT"""
    print("="*60)
    print("Testing Azure STT Authentication Methods")
    print("="*60)
    print(f"Endpoint: {ENDPOINT}")
    print(f"Model: {MODEL}")
    
    # Create minimal test audio
    wav_header = bytes([
        0x52, 0x49, 0x46, 0x46, 0x24, 0x00, 0x00, 0x00,
        0x57, 0x41, 0x56, 0x45, 0x66, 0x6D, 0x74, 0x20,
        0x10, 0x00, 0x00, 0x00, 0x01, 0x00, 0x01, 0x00,
        0x44, 0xAC, 0x00, 0x00, 0x88, 0x58, 0x01, 0x00,
        0x02, 0x00, 0x10, 0x00, 0x64, 0x61, 0x74, 0x61,
        0x00, 0x00, 0x00, 0x00
    ])
    
    test_audio_path = Path("test_stt.wav")
    with open(test_audio_path, 'wb') as f:
        f.write(wav_header)
    
    try:
        auth_methods = [
            {
                "name": "Bearer Token",
                "headers": {'Authorization': f'Bearer {API_KEY}'}
            },
            {
                "name": "api-key Header",
                "headers": {'api-key': API_KEY}
            },
            {
                "name": "Ocp-Apim-Subscription-Key",
                "headers": {'Ocp-Apim-Subscription-Key': API_KEY}
            }
        ]
        
        for auth_method in auth_methods:
            print(f"\n--- Testing {auth_method['name']} ---")
            
            with open(test_audio_path, 'rb') as f:
                files = {
                    'file': ('test.wav', f, 'audio/wav')
                }
                data = {
                    'model': MODEL
                }
                
                try:
                    async with httpx.AsyncClient(timeout=60.0) as client:
                        response = await client.post(
                            ENDPOINT,
                            headers=auth_method['headers'],
                            files=files,
                            data=data
                        )
                        
                        print(f"Status Code: {response.status_code}")
                        
                        if response.status_code == 200:
                            print(f"✅ SUCCESS with {auth_method['name']}!")
                            print(f"Response: {response.json()}")
                            return auth_method['name']
                        else:
                            print(f"❌ FAILED")
                            print(f"Response: {response.text[:500]}")
                            
                except Exception as e:
                    print(f"❌ ERROR: {str(e)}")
        
    finally:
        if test_audio_path.exists():
            test_audio_path.unlink()
    
    return None

async def test_stt_with_real_audio():
    """Try to find a real audio file in the system"""
    print("\n" + "="*60)
    print("Looking for Real Audio Files to Test")
    print("="*60)
    
    # Common locations for audio files
    search_paths = [
        "/usr/share/sounds",
        "/usr/share/sounds/alsa",
        "/home",
    ]
    
    audio_extensions = ['.wav', '.mp3', '.ogg', '.m4a']
    
    for search_path in search_paths:
        search_dir = Path(search_path)
        if not search_dir.exists():
            continue
        
        try:
            for ext in audio_extensions:
                audio_files = list(search_dir.rglob(f"*{ext}"))
                if audio_files:
                    test_file = audio_files[0]
                    print(f"Found audio file: {test_file}")
                    
                    # Try with api-key header (most common for Azure)
                    with open(test_file, 'rb') as f:
                        files = {
                            'file': (test_file.name, f, f'audio/{ext[1:]}')
                        }
                        data = {
                            'model': MODEL
                        }
                        
                        headers = {'api-key': API_KEY}
                        
                        try:
                            async with httpx.AsyncClient(timeout=60.0) as client:
                                response = await client.post(
                                    ENDPOINT,
                                    headers=headers,
                                    files=files,
                                    data=data
                                )
                                
                                print(f"Status: {response.status_code}")
                                if response.status_code == 200:
                                    print(f"✅ Transcription: {response.json()}")
                                else:
                                    print(f"Response: {response.text[:500]}")
                        except Exception as e:
                            print(f"Error: {str(e)}")
                    
                    return
        except Exception as e:
            continue
    
    print("No audio files found for testing")

async def main():
    print("="*60)
    print("Azure STT API Test Suite")
    print("="*60)
    
    if not ENDPOINT or not API_KEY:
        print("❌ ERROR: AZURE_STT_ENDPOINT or AZURE_STT_API_KEY not set")
        return
    
    # Test different auth methods
    successful_auth = await test_stt_auth_methods()
    
    if successful_auth:
        print(f"\n✅ Working auth method: {successful_auth}")
    
    # Try with real audio if available
    await test_stt_with_real_audio()

if __name__ == "__main__":
    asyncio.run(main())
