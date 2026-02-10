"""
File Cleanup Scheduler Service
Removes generated images older than specified days (default: 30)
"""
import os
import logging
from pathlib import Path
from datetime import datetime, timedelta
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logger = logging.getLogger(__name__)

class CleanupService:
    """Scheduled cleanup service for generated image files"""
    
    def __init__(self):
        self.static_dir = Path(os.getenv("STATIC_DIR", "static/generated"))
        self.cleanup_days = int(os.getenv("CLEANUP_DAYS", "30"))
        self.scheduler = BackgroundScheduler()
        
        logger.info(f"CleanupService initialized: dir={self.static_dir}, days={self.cleanup_days}")
    
    def cleanup_old_files(self):
        """Remove files older than cleanup_days"""
        try:
            if not self.static_dir.exists():
                logger.warning(f"Static directory does not exist: {self.static_dir}")
                return
            
            cutoff_time = datetime.now() - timedelta(days=self.cleanup_days)
            deleted_count = 0
            total_size = 0
            
            logger.info(f"Starting cleanup: removing files older than {self.cleanup_days} days")
            
            for file_path in self.static_dir.glob("*.png"):
                if file_path.is_file():
                    # Get file modification time
                    file_mtime = datetime.fromtimestamp(file_path.stat().st_mtime)
                    
                    if file_mtime < cutoff_time:
                        file_size = file_path.stat().st_size
                        file_path.unlink()
                        deleted_count += 1
                        total_size += file_size
                        logger.debug(f"Deleted: {file_path.name} (age: {datetime.now() - file_mtime})")
            
            if deleted_count > 0:
                size_mb = total_size / (1024 * 1024)
                logger.info(f"Cleanup completed: {deleted_count} files deleted, {size_mb:.2f} MB freed")
            else:
                logger.info("Cleanup completed: no files to delete")
                
        except Exception as e:
            logger.error(f"Cleanup failed: {str(e)}")
    
    def start(self):
        """Start the cleanup scheduler (runs daily at 2 AM)"""
        try:
            # Schedule cleanup to run daily at 2:00 AM
            self.scheduler.add_job(
                self.cleanup_old_files,
                trigger=CronTrigger(hour=2, minute=0),
                id='cleanup_old_images',
                name='Cleanup old generated images',
                replace_existing=True
            )
            
            self.scheduler.start()
            logger.info("Cleanup scheduler started (daily at 2:00 AM)")
            
            # Run initial cleanup on startup
            logger.info("Running initial cleanup on startup...")
            self.cleanup_old_files()
            
        except Exception as e:
            logger.error(f"Failed to start cleanup scheduler: {str(e)}")
    
    def stop(self):
        """Stop the cleanup scheduler"""
        if self.scheduler.running:
            self.scheduler.shutdown()
            logger.info("Cleanup scheduler stopped")
    
    def run_now(self):
        """Manually trigger cleanup (for testing/admin)"""
        logger.info("Manual cleanup triggered")
        self.cleanup_old_files()


# Singleton instance
_cleanup_service = None

def get_cleanup_service() -> CleanupService:
    """Get or create Cleanup service singleton"""
    global _cleanup_service
    if _cleanup_service is None:
        _cleanup_service = CleanupService()
    return _cleanup_service
