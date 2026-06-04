"""
Main Bot for Processing Natural Language Queries
"""
import os
from typing import Optional, Dict, Any, List
import pandas as pd
from datetime import datetime
from src.utils import (
    setup_logger,
    load_yaml_config,
    format_result_for_export,
    timestamp_now
)
from src.data_manager import DataSourceManager
from src.llm_engine import QueryBuilder
from src.powerbi_client import PowerBIRefresher

logger = setup_logger(__name__, log_file=os.getenv('LOG_FILE', './logs/bot.log'))


class ConsultasBot:
    """Main bot for processing natural language queries"""
    
    def __init__(self, config_path: str = 'config/datasources.yaml'):
        """
        Initialize the bot
        
        Args:
            config_path: Path to datasources configuration
        """
        self.config = load_yaml_config(config_path)
        self.data_manager = DataSourceManager(config_path)
        self.query_builder = QueryBuilder(config_path)
        self.powerbi_refresher = None
        self.query_history = []
        
        # Initialize Power BI refresher if configured
        try:
            self.powerbi_refresher = PowerBIRefresher()
        except Exception as e:
            logger.warning(f"Power BI refresher not available: {str(e)}")
        
        logger.info("ConsultasBot initialized successfully")
    
    def consultar(self, solicitud: str, source: Optional[str] = None, 
                 export_format: Optional[str] = None) -> Dict[str, Any]:
        """
        Process a natural language query
        
        Args:
            solicitud: User's request in natural language
            source: Specific data source ('bigquery', 'mssql', 'csv') or None for auto-detect
            export_format: Export format ('excel', 'csv', 'json', 'dict')
        
        Returns:
            Dictionary with results and metadata
        """
        logger.info(f"Processing query: {solicitud}")
        
        result = {
            'status': 'error',
            'timestamp': timestamp_now(),
            'solicitud': solicitud,
            'query': None,
            'data': None,
            'rows': 0,
            'error': None
        }
        
        try:
            # Generate SQL query from natural language
            query = self.query_builder.generate_query(solicitud)
            result['query'] = query
            logger.info(f"Generated query: {query[:100]}...")
            
            # Determine source
            if source is None:
                source = self._detect_source(solicitud)
            
            # Execute query
            df = self.data_manager.execute_query(source, query)
            result['rows'] = len(df)
            
            # Format result
            if export_format:
                result['data'] = format_result_for_export(df, export_format)
            else:
                result['data'] = df.to_dict(orient='records')
            
            result['status'] = 'success'
            
            # Log to history
            self._log_query(solicitud, query, source, len(df))
            
            logger.info(f"Query successful: {len(df)} rows returned")
            
        except Exception as e:
            result['error'] = str(e)
            logger.error(f"Query failed: {str(e)}")
        
        return result
    
    def _detect_source(self, solicitud: str) -> str:
        """
        Auto-detect data source based on query content
        
        Args:
            solicitud: User's request
        
        Returns:
            Source name ('bigquery', 'mssql', 'csv')
        """
        solicitud_lower = solicitud.lower()
        
        # Simple heuristics
        if 'beneficio' in solicitud_lower or 'beneficios' in solicitud_lower:
            return 'csv'
        elif 'crédito' in solicitud_lower or 'credito' in solicitud_lower or 'seguro' in solicitud_lower:
            return 'mssql'
        elif 'afiliado' in solicitud_lower or 'afiliados' in solicitud_lower:
            return 'bigquery'
        
        # Default to first available
        available = self.data_manager.get_available_sources()
        return available[0] if available else 'mssql'
    
    def _log_query(self, solicitud: str, query: str, source: str, rows: int):
        """
        Log query execution
        
        Args:
            solicitud: Original request
            query: Generated SQL
            source: Data source
            rows: Number of rows returned
        """
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'solicitud': solicitud,
            'query': query,
            'source': source,
            'rows': rows
        }
        self.query_history.append(log_entry)
    
    def refresh_powerbi(self) -> bool:
        """
        Manually trigger Power BI dataset refresh
        
        Returns:
            True if successful
        """
        if not self.powerbi_refresher:
            logger.warning("Power BI refresher not available")
            return False
        
        return self.powerbi_refresher.refresh_dataset()
    
    def get_query_history(self) -> List[dict]:
        """
        Get history of executed queries
        
        Returns:
            List of query history entries
        """
        return self.query_history.copy()
    
    def close(self):
        """
        Close all connections
        """
        self.data_manager.close_all()
        logger.info("ConsultasBot closed")
