"""
Azure OpenAI Speech-to-Text (STT) Service
Supports automatic multi-language detection (Chinese, Japanese, English)
"""
import os
import httpx
import logging
from pathlib import Path
from typing import Dict, Optional
from dotenv import load_dotenv
from opencc import OpenCC

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

# Initialize OpenCC for Simplified to Traditional Chinese conversion
s2t_converter = OpenCC('s2t')  # Simplified to Traditional

class STTService:
    """Azure OpenAI Whisper STT Service with auto language detection"""
    
    def __init__(self):
        self.endpoint = os.getenv("AZURE_STT_ENDPOINT")
        self.api_key = os.getenv("AZURE_STT_API_KEY")
        self.model = os.getenv("AZURE_STT_MODEL", "gpt-4o-transcribe-diarize-a30335")
        
        if not self.endpoint or not self.api_key:
            raise ValueError("AZURE_STT_ENDPOINT and AZURE_STT_API_KEY must be set in .env")
    
    async def transcribe_audio(
        self, 
        audio_path: str,
        language: Optional[str] = None,
        response_format: str = "json"
    ) -> Dict[str, str]:
        """
        Transcribe audio file using Azure OpenAI Whisper
        
        Args:
            audio_path: Path to audio file (.wav, .mp3, etc.)
            language: Optional language code (zh, ja, en). If None, auto-detect
            response_format: Response format (json, text, srt, verbose_json, vtt)
        
        Returns:
            Dict with 'text' and optionally 'language' fields
        """
        try:
            audio_file = Path(audio_path)
            if not audio_file.exists():
                raise FileNotFoundError(f"Audio file not found: {audio_path}")
            
            # Prepare multipart form data
            with open(audio_file, 'rb') as f:
                files = {
                    'file': (audio_file.name, f, self._get_content_type(audio_file.suffix))
                }
                
                data = {
                    'model': self.model,
                    'response_format': response_format
                }
                
                # Add language only if specified (otherwise auto-detect)
                if language:
                    data['language'] = language
                
                headers = {
                    'api-key': self.api_key
                }
                
                logger.info(f"Sending STT request for file: {audio_file.name}")
                
                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.post(
                        self.endpoint,
                        headers=headers,
                        files=files,
                        data=data
                    )
                    
                    response.raise_for_status()
                    result = response.json()
                    
                    logger.info(f"STT transcription successful: {len(result.get('text', ''))} chars")
                    
                    # Get transcribed text
                    text = result.get('text', '')
                    detected_language = result.get('language', 'unknown')
                    
                    # Convert Simplified Chinese to Traditional Chinese
                    if detected_language in ['zh', 'chinese', 'cmn']:
                        try:
                            text = s2t_converter.convert(text)
                            logger.info("Converted Simplified Chinese to Traditional Chinese")
                        except Exception as e:
                            logger.warning(f"Failed to convert to Traditional Chinese: {e}")
                    
                    # Return structured response
                    return {
                        'text': text,
                        'language': detected_language,
                        'duration': result.get('duration'),
                    }
                    
        except httpx.HTTPStatusError as e:
            logger.error(f"STT API error: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Azure STT API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"STT transcription failed: {str(e)}")
            raise
    
    def _get_content_type(self, file_extension: str) -> str:
        """Get MIME type for audio file"""
        content_types = {
            '.mp3': 'audio/mpeg',
            '.wav': 'audio/wav',
            '.m4a': 'audio/m4a',
            '.webm': 'audio/webm',
            '.ogg': 'audio/ogg',
            '.flac': 'audio/flac'
        }
        return content_types.get(file_extension.lower(), 'application/octet-stream')


# Singleton instance
_stt_service = None

def get_stt_service() -> STTService:
    """Get or create STT service singleton"""
    global _stt_service
    if _stt_service is None:
        _stt_service = STTService()
    return _stt_service
