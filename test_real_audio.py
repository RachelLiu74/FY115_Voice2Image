"""
Voice-to-Image Test Suite using Real Audio Files
Tests the complete flow with actual audio samples
"""
import asyncio
import httpx
import os
from pathlib import Path
import json
from datetime import datetime

BASE_URL = "http://localhost:5050"
TEST_AUDIO_DIR = Path("/media/r300/1T/A30335/voice2image/testcaseAudio")
RESULTS_DIR = Path("test_results")

async def test_single_audio_file(audio_file: Path, test_number: int):
    """Test voice-to-image with a single audio file"""
    print(f"\n{'='*70}")
    print(f"Test #{test_number}: {audio_file.name}")
    print(f"{'='*70}")
    print(f"Audio file: {audio_file}")
    print(f"File size: {audio_file.stat().st_size / 1024:.2f} KB")
    
    result = {
        "test_number": test_number,
        "audio_file": audio_file.name,
        "file_size_kb": audio_file.stat().st_size / 1024,
        "timestamp": datetime.now().isoformat(),
        "success": False,
        "error": None
    }
    
    try:
        with open(audio_file, 'rb') as f:
            files = {
                'audio': (audio_file.name, f, 'audio/wav')
            }
            data = {
                'enhance_prompt': 'true'
            }
            
            print(f"\n⏳ Uploading audio file...")
            
            async with httpx.AsyncClient(timeout=180.0) as client:
                response = await client.post(
                    f"{BASE_URL}/api/voice-to-image",
                    files=files,
                    data=data
                )
                
                print(f"Status Code: {response.status_code}")
                
                if response.status_code == 200:
                    response_data = response.json()
                    
                    result["success"] = True
                    result["transcript"] = response_data.get('transcript', 'N/A')
                    result["language"] = response_data.get('language', 'N/A')
                    result["image_url"] = response_data.get('image_url', 'N/A')
                    result["filename"] = response_data.get('filename', 'N/A')
                    result["prompt"] = response_data.get('prompt', 'N/A')
                    
                    print(f"\n✅ SUCCESS!")
                    print(f"📝 Transcript: {result['transcript']}")
                    print(f"🌍 Language: {result['language']}")
                    print(f"🖼️  Image URL: {result['image_url']}")
                    print(f"📁 Filename: {result['filename']}")
                    print(f"💡 Enhanced Prompt: {result['prompt'][:100]}...")
                    
                    # Verify image file exists
                    image_path = Path(f"static/generated/{result['filename']}")
                    if image_path.exists():
                        print(f"✅ Image file verified on disk ({image_path.stat().st_size / 1024:.2f} KB)")
                        result["image_file_size_kb"] = image_path.stat().st_size / 1024
                    else:
                        print(f"⚠️  Image file not found on disk")
                    
                else:
                    result["error"] = response.text
                    print(f"\n❌ FAILED!")
                    print(f"Response: {response.text}")
                
    except Exception as e:
        result["error"] = str(e)
        print(f"\n❌ ERROR: {type(e).__name__}: {str(e)}")
    
    return result

async def run_all_tests():
    """Run tests on all audio files in the test directory"""
    print("="*70)
    print("Voice-to-Image Test Suite - Real Audio Files")
    print("="*70)
    print(f"Test Audio Directory: {TEST_AUDIO_DIR}")
    print(f"Backend URL: {BASE_URL}")
    
    # Create results directory
    RESULTS_DIR.mkdir(exist_ok=True)
    
    # Check backend health
    print(f"\n{'='*70}")
    print("Checking Backend Health")
    print(f"{'='*70}")
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{BASE_URL}/health")
            if response.status_code == 200:
                print(f"✅ Backend is healthy: {response.json()}")
            else:
                print(f"❌ Backend health check failed: {response.status_code}")
                return
    except Exception as e:
        print(f"❌ Cannot connect to backend: {str(e)}")
        return
    
    # Get all WAV files
    audio_files = sorted(TEST_AUDIO_DIR.glob("*.wav"))
    
    if not audio_files:
        print(f"❌ No audio files found in {TEST_AUDIO_DIR}")
        return
    
    print(f"\nFound {len(audio_files)} audio files:")
    for i, f in enumerate(audio_files, 1):
        print(f"  {i}. {f.name}")
    
    # Run tests
    all_results = []
    
    for i, audio_file in enumerate(audio_files, 1):
        result = await test_single_audio_file(audio_file, i)
        all_results.append(result)
        
        # Small delay between tests
        if i < len(audio_files):
            await asyncio.sleep(2)
    
    # Generate summary report
    print(f"\n{'='*70}")
    print("Test Summary")
    print(f"{'='*70}")
    
    successful = sum(1 for r in all_results if r["success"])
    failed = len(all_results) - successful
    
    print(f"\nTotal Tests: {len(all_results)}")
    print(f"✅ Successful: {successful}")
    print(f"❌ Failed: {failed}")
    print(f"Success Rate: {successful/len(all_results)*100:.1f}%")
    
    # Detailed results
    print(f"\n{'='*70}")
    print("Detailed Results")
    print(f"{'='*70}")
    
    for result in all_results:
        status = "✅" if result["success"] else "❌"
        print(f"\n{status} Test #{result['test_number']}: {result['audio_file']}")
        if result["success"]:
            print(f"   Transcript: {result['transcript'][:80]}...")
            print(f"   Language: {result['language']}")
            print(f"   Image: {result['filename']}")
        else:
            print(f"   Error: {result['error'][:100]}...")
    
    # Save results to JSON
    results_file = RESULTS_DIR / f"test_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(results_file, 'w', encoding='utf-8') as f:
        json.dump(all_results, f, indent=2, ensure_ascii=False)
    
    print(f"\n📊 Results saved to: {results_file}")
    
    # Generate markdown report
    markdown_file = RESULTS_DIR / f"test_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    generate_markdown_report(all_results, markdown_file)
    print(f"📄 Markdown report: {markdown_file}")

def generate_markdown_report(results, output_file: Path):
    """Generate a markdown test report"""
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Voice-to-Image Test Report\n\n")
        f.write(f"**Date**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        f.write(f"**Backend**: {BASE_URL}\n\n")
        
        successful = sum(1 for r in results if r["success"])
        f.write("## Summary\n\n")
        f.write(f"- Total Tests: {len(results)}\n")
        f.write(f"- Successful: {successful} ✅\n")
        f.write(f"- Failed: {len(results) - successful} ❌\n")
        f.write(f"- Success Rate: {successful/len(results)*100:.1f}%\n\n")
        
        f.write("## Test Results\n\n")
        
        for result in results:
            status = "✅ PASSED" if result["success"] else "❌ FAILED"
            f.write(f"### Test #{result['test_number']}: {result['audio_file']} - {status}\n\n")
            
            if result["success"]:
                f.write(f"**Transcript**: {result['transcript']}\n\n")
                f.write(f"**Language**: {result['language']}\n\n")
                f.write(f"**Generated Image**: `{result['image_url']}`\n\n")
                f.write(f"**Enhanced Prompt**: {result['prompt']}\n\n")
                if 'image_file_size_kb' in result:
                    f.write(f"**Image Size**: {result['image_file_size_kb']:.2f} KB\n\n")
            else:
                f.write(f"**Error**: {result['error']}\n\n")
            
            f.write("---\n\n")

async def test_specific_files(file_patterns: list):
    """Test specific audio files by pattern"""
    print(f"Testing specific files matching: {file_patterns}")
    
    audio_files = []
    for pattern in file_patterns:
        matched = list(TEST_AUDIO_DIR.glob(pattern))
        audio_files.extend(matched)
    
    if not audio_files:
        print(f"No files found matching patterns: {file_patterns}")
        return
    
    print(f"Found {len(audio_files)} files to test")
    
    all_results = []
    for i, audio_file in enumerate(audio_files, 1):
        result = await test_single_audio_file(audio_file, i)
        all_results.append(result)
        if i < len(audio_files):
            await asyncio.sleep(2)
    
    # Print summary
    successful = sum(1 for r in all_results if r["success"])
    print(f"\n{'='*70}")
    print(f"Tests completed: {successful}/{len(all_results)} successful")
    print(f"{'='*70}")

async def main():
    """Main test runner"""
    import sys
    
    if len(sys.argv) > 1:
        # Test specific files
        patterns = sys.argv[1:]
        await test_specific_files(patterns)
    else:
        # Test all files
        await run_all_tests()

if __name__ == "__main__":
    asyncio.run(main())
