"""
Main entry point for the bot
"""
import os
import sys
from dotenv import load_dotenv
from src.utils import setup_logger
from src.bot import ConsultasBot
from src.scheduler import DailyRefreshScheduler

# Load environment variables
load_dotenv()

# Setup logging
logger = setup_logger(
    __name__,
    log_file=os.getenv('LOG_FILE', './logs/bot.log'),
    level=os.getenv('LOG_LEVEL', 'INFO')
)


def main():
    """
    Main entry point
    """
    logger.info("Starting Bot de Consultas Power BI...")
    logger.info("="*60)
    
    try:
        # Initialize bot
        bot = ConsultasBot('config/datasources.yaml')
        logger.info("Bot initialized successfully")
        
        # Example queries
        queries = [
            "Dame todos los RUTs que usaron beneficio salud en el último mes",
            "¿Cuántos créditos activos hay actualmente?",
            "Afiliados nuevos registrados en mayo 2024"
        ]
        
        logger.info("\nEjecutando consultas de ejemplo...")
        for query in queries:
            print(f"\n{'='*60}")
            print(f"Solicitud: {query}")
            print(f"{'='*60}")
            
            result = bot.consultar(query)
            
            if result['status'] == 'success':
                print(f"✓ Consulta exitosa - {result['rows']} filas retornadas")
                print(f"Query generado: {result['query'][:100]}...")
            else:
                print(f"✗ Error: {result['error']}")
        
        # Print query history
        print(f"\n{'='*60}")
        print("Historial de Consultas")
        print(f"{'='*60}")
        for entry in bot.get_query_history():
            print(f"[{entry['timestamp']}] {entry['solicitud'][:50]}... ({entry['rows']} filas)")
        
        bot.close()
        logger.info("\nBot execution completed successfully")
        
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        sys.exit(1)


def run_scheduler():
    """
    Run the daily refresh scheduler
    """
    logger.info("Starting Daily Refresh Scheduler...")
    logger.info("="*60)
    
    try:
        scheduler = DailyRefreshScheduler('config/datasources.yaml')
        scheduler.start()
    except KeyboardInterrupt:
        logger.info("Scheduler interrupted by user")
        if 'scheduler' in locals():
            scheduler.stop()
    except Exception as e:
        logger.error(f"Scheduler error: {str(e)}", exc_info=True)
        sys.exit(1)


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Bot de Consultas Power BI')
    parser.add_argument(
        '--mode',
        choices=['interactive', 'scheduler'],
        default='interactive',
        help='Modo de ejecución'
    )
    
    args = parser.parse_args()
    
    if args.mode == 'scheduler':
        run_scheduler()
    else:
        main()
