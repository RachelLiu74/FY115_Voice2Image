"""
Additional API endpoints for Phase 1
Add these to app.py after the existing endpoints
"""

import json
from datetime import datetime
from metadata_service import save_metadata, get_recent_metadata

# Add this import at the top of app.py:
# from metadata_service import save_metadata, get_recent_metadata


# New endpoint: Generate images from text (without voice)
@app.post("/api/generate-images")
async def generate_images(
    prompt: str = Form(..., description="Text prompt for image generation"),
    size: str = Form("1024x1024", description="Image size"),
    quality: str = Form("standard", description="Image quality (standard or hd)"),
    num_images: int = Form(1, description="Number of images to generate (1-4)"),
    enhance_prompt: bool = Form(True, description="Enhance prompt automatically"),
    styles: Optional[str] = Form(None, description="JSON array of style tags")
):
    """
    Generate images directly from text prompt (no voice input required)
    
    Supports batch generation and style customization
    """
    try:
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


# Enhanced voice-to-image endpoint with new parameters
@app.post("/api/voice-to-image-v2")
async def voice_to_image_v2(
    audio: UploadFile = File(..., description="Audio file"),
    language: Optional[str] = Form(None, description="Language code (auto-detect if None)"),
    enhance_prompt: bool = Form(True, description="Enhance prompt"),
    size: str = Form("1024x1024", description="Image size"),
    quality: str = Form("standard", description="Image quality"),
    num_images: int = Form(1, description="Number of images (1-4)"),
    styles: Optional[str] = Form(None, description="JSON array of style tags")
):
    """
    Enhanced voice-to-image with batch generation and style support
    """
    temp_audio_path = None
    
    try:
        # Validate audio file
        if not audio.filename:
            raise HTTPException(status_code=400, detail="No audio file provided")
        
        supported_formats = {'.mp3', '.wav', '.m4a', '.webm', '.ogg', '.flac'}
        file_ext = Path(audio.filename).suffix.lower()
        
        if file_ext not in supported_formats:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported audio format: {file_ext}"
            )
        
        logger.info(f"Processing voice-to-image request: {audio.filename}")
        
        # Save audio
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_ext) as temp_file:
            content = await audio.read()
            temp_file.write(content)
            temp_audio_path = temp_file.name
        
        file_size = os.path.getsize(temp_audio_path)
        logger.info(f"Audio saved: {temp_audio_path} ({file_size} bytes)")
        
        if file_size < 100:
            os.unlink(temp_audio_path)
            raise HTTPException(status_code=400, detail="Audio file too small or corrupted")
        
        # Convert WebM to WAV if needed
        if file_ext == '.webm':
            try:
                logger.info("Converting WebM to WAV...")
                audio_segment = AudioSegment.from_file(temp_audio_path, format="webm")
                wav_path = temp_audio_path.replace('.webm', '.wav')
                audio_segment.export(wav_path, format="wav")
                os.unlink(temp_audio_path)
                temp_audio_path = wav_path
                logger.info(f"Conversion successful: {wav_path}")
            except Exception as e:
                logger.error(f"WebM conversion failed: {str(e)}")
                logger.info("Attempting to send WebM directly...")
        
        # Transcribe audio
        stt_service = get_stt_service()
        transcription = await stt_service.transcribe_audio(
            audio_path=temp_audio_path,
            language=language
        )
        
        transcript_text = transcription['text']
        detected_language = transcription.get('language', 'unknown')
        
        if not transcript_text or transcript_text.strip() == "":
            raise HTTPException(status_code=400, detail="No speech detected")
        
        logger.info(f"Transcription: {transcript_text[:100]}... (lang: {detected_language})")
        
        # Parse styles
        style_list = json.loads(styles) if styles else []
        
        # Generate images
        image_service = get_image_service()
        result = await image_service.generate_and_save_images(
            prompt=transcript_text,
            size=size,
            quality=quality,
            num_images=num_images,
            enhance_prompt=enhance_prompt,
            styles=style_list
        )
        
        # Save metadata
        metadata = {
            'type': 'voice_generation',
            'transcript': transcript_text,
            'language': detected_language,
            'original_prompt': result['original_prompt'],
            'enhanced_prompt': result['enhanced_prompt'],
            'images': result['images'],
            'size': size,
            'quality': quality,
            'styles': style_list,
            'timestamp': datetime.now().isoformat()
        }
        await save_metadata(metadata)
        
        logger.info(f"Successfully generated {result['count']} images from voice")
        
        return {
            'success': True,
            'transcript': transcript_text,
            'language': detected_language,
            'images': result['images'],
            'enhanced_prompt': result['enhanced_prompt'],
            'original_prompt': result['original_prompt'],
            'settings': {
                'size': size,
                'quality': quality,
                'count': result['count']
            }
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Voice-to-image processing failed: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Processing failed: {str(e)}")
    
    finally:
        if temp_audio_path and os.path.exists(temp_audio_path):
            try:
                os.unlink(temp_audio_path)
                logger.debug(f"Cleaned up temp file: {temp_audio_path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file: {e}")


# Get recent generation history
@app.get("/api/history")
async def get_history(limit: int = 20):
    """
    Get recent generation history
    
    Args:
        limit: Maximum number of records to return (default: 20, max: 100)
    """
    try:
        limit = min(limit, 100)  # Cap at 100
        history = await get_recent_metadata(limit=limit)
        
        return {
            'success': True,
            'count': len(history),
            'history': history
        }
    except Exception as e:
        logger.error(f"Failed to get history: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
