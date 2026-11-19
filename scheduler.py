import time
import logging
from app import create_app
from app.services.scheduler_service import check_and_dispatch_reminders

logging.basicConfig(level=logging.INFO, format='%(asctime)s [%(levelname)s] %(message)s')
logger = logging.getLogger(__name__)

def run_standalone_scheduler():
    """
    Standalone persistent scheduler worker for production deployment or independent processes.
    Continuously scans due watering and fertilizer reminders and dispatches Web Push notifications.
    """
    app = create_app()
    interval = app.config.get('SCHEDULER_INTERVAL_SECONDS', 60)
    logger.info(f"Starting PlantCare Standalone Background Scheduler (Interval: {interval}s)...")
    logger.info("Press Ctrl+C to terminate the scheduler.")
    
    while True:
        try:
            logger.info("Executing scheduled reminder check...")
            check_and_dispatch_reminders(app)
        except Exception as e:
            logger.error(f"Error in scheduler execution loop: {e}", exc_info=True)
            
        time.sleep(interval)

if __name__ == '__main__':
    run_standalone_scheduler()
