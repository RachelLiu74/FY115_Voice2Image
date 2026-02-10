"""
Voice-to-Image FastAPI Application
Converts audio input to images via Azure OpenAI STT + Image Generation
"""
import os
import logging
import tempfile
from pathlib import Path
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from pydub import AudioSegment

from stt_service import get_stt_service
from image_service import get_image_service
from cleanup_service import get_cleanup_service
from metadata_service import save_metadata, get_recent_metadata

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


# Lifespan context manager for startup/shutdown events
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Manage application lifecycle"""
    # Startup
    logger.info("Starting Voice-to-Image API server...")
    
    # Start cleanup scheduler
    cleanup_service = get_cleanup_service()
    cleanup_service.start()
    
    logger.info("Application startup complete")
    
    yield
    
    # Shutdown
    logger.info("Shutting down Voice-to-Image API server...")
    cleanup_service.stop()
    logger.info("Application shutdown complete")


# Create FastAPI app
app = FastAPI(
    title="Voice-to-Image API",
    description="Convert voice input to images using Azure OpenAI",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS - Allow all origins for development, restrict for production
allowed_origins = os.getenv("ALLOWED_ORIGINS", "*").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins if allowed_origins != ["*"] else ["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files directory
static_dir = Path(os.getenv("STATIC_DIR", "static/generated"))
static_dir.mkdir(parents=True, exist_ok=True)
app.mount("/static", StaticFiles(directory="static"), name="static")

# Mount frontend static files (for Azure deployment)
frontend_dir = Path("static/frontend")
if frontend_dir.exists():
    app.mount("/assets", StaticFiles(directory="static/frontend/assets"), name="frontend-assets")
    logger.info(f"Frontend assets mounted from {frontend_dir}")


# Serve frontend index.html for root path
@app.get("/")
async def serve_frontend():
    """Serve frontend index.html"""
    frontend_index = Path("static/frontend/index.html")
    if frontend_index.exists():
        return FileResponse(frontend_index)
    return {"message": "Voice-to-Image API", "docs": "/docs"}



# Response models
class TranscriptionResponse(BaseModel):
    text: str
    language: str
    duration: Optional[float] = None


class ImageResponse(BaseModel):
    image_url: str
    filename: str
    prompt: str


class VoiceToImageResponse(BaseModel):
    transcript: str
    language: str
    image_url: str
    filename: str
    prompt: str


# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "voice-to-image",
        "version": "1.0.0"
    }


# Main voice-to-image endpoint
@app.post("/api/voice-to-image", response_model=VoiceToImageResponse)
async def voice_to_image(
    audio: UploadFile = File(..., description="Audio file (.wav, .mp3, .m4a, etc.)"),
    language: Optional[str] = Form(None, description="Language code (zh, ja, en) or auto-detect"),
    enhance_prompt: bool = Form(True, description="Enhance prompt for better image quality")
):
    """
    Convert voice input to image
    
    1. Transcribe audio to text (STT)
    2. Generate image from transcription (Text-to-Image)
    3. Return transcription and image URL
    """
    temp_audio_path = None
    
    try:
        # Validate audio file
        if not audio.filename:
            raise HTTPException(status_code=400, detail="No audio file provided")
        
        # Supported audio formats
        supported_formats = {'.mp3', '.wav', '.m4a', '.webm', '.ogg', '.flac'}
        file_ext = Path(audio.filename).suffix.lower()
        
        if file_ext not in supported_formats:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported audio format: {file_ext}. Supported: {', '.join(supported_formats)}"
            )
        
        logger.info(f"Processing voice-to-image request: {audio.filename}")
        
        # Save uploaded audio to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
            content = await audio.read()
            temp_file.write(content)
            temp_audio_path = temp_file.name
        
        # Verify file size
        file_size = os.path.getsize(temp_audio_path)
        logger.info(f"Audio saved to temp file: {temp_audio_path} (size: {file_size} bytes)")
        
        if file_size < 100:  # Less than 100 bytes is likely corrupted
            os.unlink(temp_audio_path)
            raise HTTPException(status_code=400, detail="Audio file is too small or corrupted")
        
        # Convert WebM to WAV for better Azure compatibility
        if file_ext == '.webm':
            try:
                logger.info("Converting WebM to WAV format...")
                audio_segment = AudioSegment.from_file(temp_audio_path, format="webm")
                wav_path = temp_audio_path.replace('.webm', '.wav')
                audio_segment.export(wav_path, format="wav")
                
                # Clean up original webm file and use wav
                os.unlink(temp_audio_path)
                temp_audio_path = wav_path
                logger.info(f"Conversion successful: {wav_path}")
            except Exception as e:
                logger.error(f"WebM conversion failed: {str(e)}")
                logger.info("Attempting to send WebM directly to Azure STT...")
                # Don't raise error, try to send WebM directly
        
        # Step 1: Transcribe audio
        stt_service = get_stt_service()
        transcription = await stt_service.transcribe_audio(
            audio_path=temp_audio_path,
            language=language
        )
        
        transcript_text = transcription['text']
        detected_language = transcription.get('language', 'unknown')
        
        if not transcript_text or transcript_text.strip() == "":
            raise HTTPException(status_code=400, detail="No speech detected in audio")
        
        logger.info(f"Transcription successful: {transcript_text[:100]}... (lang: {detected_language})")
        
        # Step 2: Generate image from transcript
        image_service = get_image_service()
        image_result = await image_service.generate_and_save_image(
            prompt=transcript_text,
            enhance_prompt=enhance_prompt
        )
        
        logger.info(f"Image generated successfully: {image_result['filename']}")
        
        # Return combined response
        return VoiceToImageResponse(
            transcript=transcript_text,
            language=detected_language,
            image_url=image_result['image_url'],
            filename=image_result['filename'],
            prompt=image_result['prompt']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice-to-image processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
    
    finally:
        # Cleanup temporary audio file
        if temp_audio_path and os.path.exists(temp_audio_path):
            try:
                os.unlink(temp_audio_path)
                logger.debug(f"Cleaned up temp file: {temp_audio_path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file: {e}")


# Separate transcription endpoint (for testing)
@app.post("/api/transcribe", response_model=TranscriptionResponse)
async def transcribe_only(
    audio: UploadFile = File(...),
    language: Optional[str] = Form(None)
):
    """Transcribe audio to text only (no image generation)"""
    temp_audio_path = None
    
    try:
        # Validate audio file
        if not audio.filename:
            raise HTTPException(status_code=400, detail="No audio file provided")
        
        # Supported audio formats
        supported_formats = {'.mp3', '.wav', '.m4a', '.webm', '.ogg', '.flac'}
        file_ext = Path(audio.filename).suffix.lower()
        
        if file_ext not in supported_formats:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported audio format: {file_ext}. Supported: {', '.join(supported_formats)}"
            )
        
        logger.info(f"Processing transcription request: {audio.filename}")
        
        # Save uploaded audio to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
            content = await audio.read()
            temp_file.write(content)
            temp_audio_path = temp_file.name
        
        # Verify file size
        file_size = os.path.getsize(temp_audio_path)
        logger.info(f"Audio saved to temp file: {temp_audio_path} (size: {file_size} bytes)")
        
        if file_size < 100:  # Less than 100 bytes is likely corrupted
            os.unlink(temp_audio_path)
            raise HTTPException(status_code=400, detail="Audio file is too small or corrupted")
        
        # Convert WebM to WAV for better Azure compatibility
        if file_ext == '.webm':
            try:
                logger.info("Converting WebM to WAV format...")
                audio_segment = AudioSegment.from_file(temp_audio_path, format="webm")
                wav_path = temp_audio_path.replace('.webm', '.wav')
                audio_segment.export(wav_path, format="wav")
                
                # Clean up original webm file and use wav
                os.unlink(temp_audio_path)
                temp_audio_path = wav_path
                logger.info(f"Conversion successful: {wav_path}")
            except Exception as e:
                logger.error(f"WebM conversion failed: {str(e)}")
                logger.info("Attempting to send WebM directly to Azure STT...")
                # Don't raise error, try to send WebM directly
        
        stt_service = get_stt_service()
        result = await stt_service.transcribe_audio(
            audio_path=temp_audio_path,
            language=language
        )
        
        logger.info(f"Transcription successful: {result['text'][:100]}... (lang: {result.get('language', 'unknown')})")
        
        return TranscriptionResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Transcription failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
    
    finally:
        # Cleanup temporary audio file
        if temp_audio_path and os.path.exists(temp_audio_path):
            try:
                os.unlink(temp_audio_path)
                logger.debug(f"Cleaned up temp file: {temp_audio_path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file: {e}")


# Download image endpoint with proper headers
@app.get("/api/download/{filename}")
async def download_image(filename: str):
    """Download generated image with proper headers"""
    try:
        # Validate filename to prevent directory traversal
        if '..' in filename or '/' in filename:
            raise HTTPException(status_code=400, detail="Invalid filename")
        
        file_path = Path("static/generated") / filename
        
        if not file_path.exists():
            logger.error(f"Image not found: {file_path}")
            raise HTTPException(status_code=404, detail=f"Image not found: {filename}")
        
        logger.info(f"Downloading image: {filename}")
        
        # Return file with proper headers for download
        return FileResponse(
            path=str(file_path),
            media_type="image/png",
            filename=filename,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Cache-Control": "no-cache",
                "Access-Control-Allow-Origin": "*",
                "Access-Control-Expose-Headers": "Content-Disposition"
            }
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Download failed: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Generate images from text (Phase 1)
@app.post("/api/generate-images")
async def generate_images(
    prompt: str = Form(..., description="Text prompt for image generation"),
    size: str = Form("1024x1024", description="Image size"),
    quality: str = Form("medium", description="Image quality (low, medium, high, auto)"),
    num_images: int = Form(1, description="Number of images to generate (1-4)"),
    enhance_prompt: bool = Form(True, description="Enhance prompt automatically"),
    styles: Optional[str] = Form(None, description="JSON array of style tags")
):
    """Generate images directly from text prompt (no voice input required)"""
    try:
        import json
        from datetime import datetime
        
        # Parse styles from JSON string
        style_list = json.loads(styles) if styles else []
        
        logger.info(f"Generating {num_images} images from text prompt: {prompt[:50]}...")
        
        # Generate images
        image_service = get_image_service()
        result = await image_service.generate_and_save_images(
            prompt=prompt,
            size=size,
            quality=quality,
            num_images=num_images,
            enhance_prompt=enhance_prompt,
            styles=style_list
        )
        
        # Save metadata
        metadata = {
            'type': 'text_generation',
            'prompt': prompt,
            'original_prompt': result['original_prompt'],
            'enhanced_prompt': result['enhanced_prompt'],
            'images': result['images'],
            'size': size,
            'quality': quality,
            'styles': style_list,
            'timestamp': datetime.now().isoformat()
        }
        await save_metadata(metadata)
        
        logger.info(f"Successfully generated {result['count']} images")
        
        return {
            'success': True,
            'images': result['images'],
            'enhanced_prompt': result['enhanced_prompt'],
            'original_prompt': result['original_prompt'],
            'settings': {
                'size': size,
                'quality': quality,
                'count': result['count']
            }
        }
        
    except Exception as e:
        logger.error(f"Image generation failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Generation failed: {str(e)}")


# Get generation history
@app.get("/api/history")
async def get_history(limit: int = 20):
    """Retrieve recent generation metadata"""
    try:
        metadata_list = await get_recent_metadata(limit=limit)
        return {
            'success': True,
            'count': len(metadata_list),
            'history': metadata_list
        }
    except Exception as e:
        logger.error(f"Failed to retrieve history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# Manual cleanup trigger (admin endpoint)
@app.post("/api/admin/cleanup")
async def trigger_cleanup():
    """Manually trigger cleanup of old files (admin only)"""
    try:
        cleanup_service = get_cleanup_service()
        cleanup_service.run_now()
        return {"status": "success", "message": "Cleanup triggered"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# WSGI application object for Gunicorn
# Gunicorn will use this directly: gunicorn app:app
# No need for if __name__ == "__main__" block when using Gunicorn

# For local development with uvicorn (optional)
if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("API_HOST", "0.0.0.0")
    port = int(os.getenv("API_PORT", "5050"))
    
    print(f"Starting development server on {host}:{port}")
    print("For production, use: gunicorn app:app -c gunicorn_config.py")
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=True,
        log_level="info"
    )
