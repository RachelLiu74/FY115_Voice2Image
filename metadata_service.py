"""
Image Metadata Storage Service
Stores and retrieves generation metadata for history and analytics
"""
import json
import os
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional
import logging

logger = logging.getLogger(__name__)

METADATA_DIR = Path("static/metadata")
METADATA_DIR.mkdir(parents=True, exist_ok=True)


async def save_metadata(data: Dict) -> str:
    """
    Save generation metadata to JSON file
    
    Args:
        data: Dictionary containing generation metadata
    
    Returns:
        Path to saved metadata file
    """
    try:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"meta_{timestamp}.json"
        filepath = METADATA_DIR / filename
        
        # Add timestamp if not present
        if 'timestamp' not in data:
            data['timestamp'] = datetime.now().isoformat()
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        logger.info(f"Metadata saved: {filename}")
        return str(filepath)
    except Exception as e:
        logger.error(f"Failed to save metadata: {str(e)}")
        raise


async def get_recent_metadata(limit: int = 20) -> List[Dict]:
    """
    Get recent generation metadata
    
    Args:
        limit: Maximum number of records to return
    
    Returns:
        List of metadata dictionaries, newest first
    """
    try:
        files = sorted(METADATA_DIR.glob("meta_*.json"), reverse=True)[:limit]
        
        results = []
        for file in files:
            try:
                with open(file, 'r', encoding='utf-8') as f:
                    results.append(json.load(f))
            except Exception as e:
                logger.warning(f"Failed to read metadata file {file}: {str(e)}")
                continue
        
        return results
    except Exception as e:
        logger.error(f"Failed to get metadata: {str(e)}")
        return []


async def get_metadata_by_id(metadata_id: str) -> Optional[Dict]:
    """
    Get specific metadata by ID
    
    Args:
        metadata_id: Metadata file ID (timestamp)
    
    Returns:
        Metadata dictionary or None if not found
    """
    try:
        filepath = METADATA_DIR / f"meta_{metadata_id}.json"
        
        if not filepath.exists():
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        logger.error(f"Failed to get metadata {metadata_id}: {str(e)}")
        return None


async def delete_old_metadata(days: int = 30):
    """
    Delete metadata older than specified days
    
    Args:
        days: Number of days to keep
    """
    try:
        cutoff_time = datetime.now().timestamp() - (days * 24 * 60 * 60)
        deleted_count = 0
        
        for file in METADATA_DIR.glob("meta_*.json"):
            if file.stat().st_mtime < cutoff_time:
                file.unlink()
                deleted_count += 1
        
        if deleted_count > 0:
            logger.info(f"Deleted {deleted_count} old metadata files")
    except Exception as e:
        logger.error(f"Failed to delete old metadata: {str(e)}")
