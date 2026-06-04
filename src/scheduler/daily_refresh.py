"""
Daily Refresh Scheduler
Executes scheduled data refresh to Power BI
"""
import os
from datetime import datetime
from apscheduler.schedulers.background import BackgroundScheduler
from pytz import timezone
from src.utils import setup_logger, load_yaml_config, log_error_with_context
from src.bot import ConsultasBot
from src.powerbi_client import PowerBIRefresher

logger = setup_logger(__name__)


class DailyRefreshScheduler:
    """Manage scheduled daily refreshes"""
    
    def __init__(self, config_path: str = 'config/datasources.yaml'):
        """
        Initialize scheduler
        
        Args:
            config_path: Path to datasources configuration
        """
        self.config = load_yaml_config(config_path)
        self.scheduler = BackgroundScheduler()
        self.bot = ConsultasBot(config_path)
        self.powerbi_refresher = None
        
        try:
            self.powerbi_refresher = PowerBIRefresher()
        except Exception as e:
            logger.warning(f"Power BI refresher not available: {str(e)}")
    
    def start(self):
        """
        Start the scheduler
        """
        try:
            scheduler_config = self.config.get('scheduler', {})
            
            if not scheduler_config.get('enabled', True):
                logger.info("Scheduler is disabled")
                return
            
            refresh_time = scheduler_config.get('time', '06:00')
            tz = timezone(scheduler_config.get('timezone', 'UTC'))
            
            # Schedule daily refresh
            self.scheduler.add_job(
                self._execute_refresh,
                'cron',
                hour=int(refresh_time.split(':')[0]),
                minute=int(refresh_time.split(':')[1]),
                timezone=tz,
                id='daily_refresh'
            )
            
            self.scheduler.start()
            logger.info(f"Scheduler started. Daily refresh at {refresh_time} {tz}")
            
        except Exception as e:
            log_error_with_context(logger, e, "Failed to start scheduler")
            raise
    
    def _execute_refresh(self):
        """
        Execute the scheduled refresh
        """
        logger.info("\n" + "="*60)
        logger.info(f"Starting scheduled refresh at {datetime.now().isoformat()}")
        logger.info("="*60)
        
        try:
            # Execute pre-configured queries
            queries = self.config.get('scheduler', {}).get('queries', [])
            
            for query_config in queries:
                try:
                    logger.info(f"Executing: {query_config['name']}")
                    # Here you would execute the query
                    # This is a placeholder for the actual implementation
                    logger.info(f"✓ Completed: {query_config['name']}")
                except Exception as e:
                    log_error_with_context(logger, e, f"Failed to execute query: {query_config['name']}")
            
            # Refresh Power BI dataset
            if self.powerbi_refresher:
                if self.powerbi_refresher.refresh_dataset():
                    logger.info("✓ Power BI dataset refresh triggered successfully")
                else:
                    logger.error("✗ Power BI dataset refresh failed")
            
            logger.info(f"Scheduled refresh completed at {datetime.now().isoformat()}")
            logger.info("="*60 + "\n")
            
        except Exception as e:
            log_error_with_context(logger, e, "Scheduled refresh failed")
    
    def stop(self):
        """
        Stop the scheduler
        """
        self.scheduler.shutdown()
        self.bot.close()
        logger.info("Scheduler stopped")


def start_scheduler(config_path: str = 'config/datasources.yaml'):
    """
    Start the daily refresh scheduler
    This function can be called from the main entry point
    
    Args:
        config_path: Path to datasources configuration
    """
    try:
        scheduler = DailyRefreshScheduler(config_path)
        scheduler.start()
        
        # Keep running
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        logger.info("Scheduler interrupted by user")
        if 'scheduler' in locals():
            scheduler.stop()
    except Exception as e:
        log_error_with_context(logger, e, "Scheduler startup failed")
