"""
Azure OpenAI Image Generation Service
Generates images from text prompts and saves to static directory
Supports batch generation and style customization
"""
import os
import base64
import httpx
import logging
import asyncio
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict
from uuid import uuid4
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class ImageService:
    """Azure OpenAI DALL-E Image Generation Service with batch support"""
    
    def __init__(self):
        self.endpoint = os.getenv("AZURE_IMAGE_ENDPOINT")
        self.api_key = os.getenv("AZURE_IMAGE_API_KEY")
        self.static_dir = Path(os.getenv("STATIC_DIR", "static/generated"))
        
        if not self.endpoint or not self.api_key:
            raise ValueError("AZURE_IMAGE_ENDPOINT and AZURE_IMAGE_API_KEY must be set in .env")
        
        # Ensure static directory exists
        self.static_dir.mkdir(parents=True, exist_ok=True)
    
    async def generate_and_save_images(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "standard",
        num_images: int = 1,
        enhance_prompt: bool = True,
        styles: Optional[List[str]] = None
    ) -> Dict:
        """
        Generate multiple images from text prompt and save to static directory
        
        Args:
            prompt: Text description for image generation
            size: Image size (1024x1024, 1024x1792, 1792x1024)
            quality: Image quality (standard, hd)
            num_images: Number of images to generate (1-4)
            enhance_prompt: Whether to enhance the prompt for better results
            styles: List of style tags to apply to prompt
        
        Returns:
            Dict with 'images' array, 'enhanced_prompt', and 'original_prompt'
        """
        try:
            # Validate num_images
            num_images = max(1, min(4, num_images))
            
            # Apply styles to prompt
            original_prompt = prompt
            if styles and len(styles) > 0:
                prompt = self._apply_styles(prompt, styles)
            
            # Optionally enhance prompt
            if enhance_prompt:
                prompt = self._enhance_prompt(prompt)
            
            logger.info(f"Generating {num_images} image(s) with prompt: {prompt[:100]}...")
            
            # Generate images concurrently for better performance
            tasks = []
            for i in range(num_images):
                tasks.append(self._generate_single_image(prompt, size, quality, i))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            images = []
            for i, result in enumerate(results):
                if isinstance(result, Exception):
                    logger.error(f"Failed to generate image {i+1}: {str(result)}")
                    continue
                images.append(result)
            
            if len(images) == 0:
                raise Exception("All image generations failed")
            
            logger.info(f"Successfully generated {len(images)}/{num_images} images")
            
            return {
                'images': images,
                'enhanced_prompt': prompt,
                'original_prompt': original_prompt,
                'size': size,
                'quality': quality,
                'count': len(images)
            }
                
        except Exception as e:
            logger.error(f"Batch image generation failed: {str(e)}")
            raise
    
    async def _generate_single_image(
        self,
        prompt: str,
        size: str,
        quality: str,
        index: int
    ) -> Dict:
        """Generate a single image (internal method)"""
        try:
            # Map quality values for Azure API
            # Azure supports: low, medium, high, auto
            quality_map = {
                'standard': 'medium',
                'hd': 'high',
                'medium': 'medium',
                'high': 'high',
                'low': 'low',
                'auto': 'auto'
            }
            azure_quality = quality_map.get(quality, 'medium')
            
            # Map size values for Azure API
            # Azure supports: 1024x1024, 1024x1536, 1536x1024, auto
            size_map = {
                '1024x1024': '1024x1024',
                '1024x1536': '1024x1536',
                '1536x1024': '1536x1024',
                '1024x1792': '1024x1536',  # Map old value to closest supported
                '1792x1024': '1536x1024',  # Map old value to closest supported
                'auto': 'auto'
            }
            azure_size = size_map.get(size, '1024x1024')
            
            # Prepare request
            headers = {
                'Authorization': f'Bearer {self.api_key}',
                'Content-Type': 'application/json'
            }
            
            payload = {
                'prompt': prompt,
                'size': azure_size,
                'quality': azure_quality,
                'output_format': 'png',
                'output_compression': 100,
                'n': 1
            }
            
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    self.endpoint,
                    headers=headers,
                    json=payload
                )
                
                response.raise_for_status()
                result = response.json()
                
                # Extract base64 image data
                b64_image = result['data'][0]['b64_json']
                image_data = base64.b64decode(b64_image)
                
                # Generate unique filename
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                unique_id = str(uuid4())[:8]
                filename = f"{timestamp}_{unique_id}.png"
                
                # Save to static directory
                file_path = self.static_dir / filename
                with open(file_path, 'wb') as f:
                    f.write(image_data)
                
                logger.info(f"Image {index+1} saved successfully: {filename}")
                
                # Return relative URL path
                relative_path = f"/static/generated/{filename}"
                
                return {
                    'image_url': relative_path,
                    'filename': filename,
                    'file_path': str(file_path),
                    'timestamp': datetime.now().isoformat()
                }
                
        except httpx.HTTPStatusError as e:
            logger.error(f"Image generation API error: {e.response.status_code} - {e.response.text}")
            raise Exception(f"Azure Image API error: {e.response.status_code}")
        except Exception as e:
            logger.error(f"Single image generation failed: {str(e)}")
            raise
    
    async def generate_and_save_image(
        self,
        prompt: str,
        size: str = "1024x1024",
        quality: str = "medium",
        enhance_prompt: bool = True
    ) -> dict:
        """
        Generate single image (backward compatibility)
        
        Args:
            prompt: Text description for image generation
            size: Image size (1024x1024, 1024x1792, 1792x1024)
            quality: Image quality (standard, hd)
            enhance_prompt: Whether to enhance the prompt for better results
        
        Returns:
            Dict with 'image_url' (relative path) and 'filename'
        """
        result = await self.generate_and_save_images(
            prompt=prompt,
            size=size,
            quality=quality,
            num_images=1,
            enhance_prompt=enhance_prompt
        )
        
        # Return first image for backward compatibility
        first_image = result['images'][0]
        return {
            'image_url': first_image['image_url'],
            'filename': first_image['filename'],
            'file_path': first_image['file_path'],
            'size': size,
            'prompt': result['enhanced_prompt']
        }
    
    def _apply_styles(self, prompt: str, styles: List[str]) -> str:
        """Apply style tags to prompt"""
        if not styles:
            return prompt
        
        style_text = ", ".join(styles)
        return f"{prompt}, {style_text}"
    
    def _enhance_prompt(self, original_prompt: str) -> str:
        """
        Enhance prompt for better image generation
        Simple template-based enhancement
        """
        # Check if prompt is very short or simple
        if len(original_prompt.strip()) < 20:
            return f"A detailed, high-quality visual representation of: {original_prompt}. Professional photography style, well-composed, sharp focus."
        
        # For longer prompts, add quality modifiers if not present
        quality_keywords = ['detailed', 'high-quality', 'professional', 'sharp']
        if not any(kw in original_prompt.lower() for kw in quality_keywords):
            return f"{original_prompt}, detailed and high-quality"
        
        return original_prompt


# Singleton instance
_image_service = None

def get_image_service() -> ImageService:
    """Get or create Image service singleton"""
    global _image_service
    if _image_service is None:
        _image_service = ImageService()
    return _image_service
