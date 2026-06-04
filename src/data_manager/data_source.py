"""
Centralized Data Source Manager
Abstracts multiple data sources (BigQuery, SQL Server, CSV)
"""
from typing import Dict, Any, Optional
import pandas as pd
from src.utils import setup_logger, load_yaml_config, log_error_with_context
from .gcp_connector import GCPConnector
from .mssql_connector import MSSQLConnector
from .csv_connector import CSVConnector

logger = setup_logger(__name__)


class DataSourceManager:
    """Manage multiple data sources"""
    
    def __init__(self, config_path: str):
        """
        Initialize data source manager
        
        Args:
            config_path: Path to datasources.yaml
        """
        self.config = load_yaml_config(config_path)
        self.connectors = {}
        self._initialize_connectors()
    
    def _initialize_connectors(self):
        """Initialize all enabled connectors"""
        datasources = self.config.get('datasources', {})
        
        # BigQuery
        if datasources.get('gcp_bigquery', {}).get('enabled'):
            try:
                config = datasources['gcp_bigquery']
                self.connectors['bigquery'] = GCPConnector(
                    project_id=config['project_id'],
                    credentials_path=config['credentials_path']
                )
                logger.info("BigQuery connector initialized")
            except Exception as e:
                log_error_with_context(logger, e, "Failed to initialize BigQuery connector")
        
        # SQL Server
        if datasources.get('mssql_dwh', {}).get('enabled'):
            try:
                config = datasources['mssql_dwh']
                self.connectors['mssql'] = MSSQLConnector(
                    server=config['server'],
                    database=config['database'],
                    user=config['user'],
                    password=config['password'],
                    driver=config.get('driver', 'ODBC Driver 17 for SQL Server')
                )
                logger.info("SQL Server connector initialized")
            except Exception as e:
                log_error_with_context(logger, e, "Failed to initialize SQL Server connector")
        
        # CSV
        if datasources.get('csv_beneficios', {}).get('enabled'):
            try:
                config = datasources['csv_beneficios']
                self.connectors['csv'] = CSVConnector(
                    file_path=config['path'],
                    encoding=config.get('encoding', 'utf-8'),
                    table_name=config.get('table_name')
                )
                logger.info("CSV connector initialized")
            except Exception as e:
                log_error_with_context(logger, e, "Failed to initialize CSV connector")
    
    def execute_query(self, source: str, query: str) -> pd.DataFrame:
        """
        Execute query on specified source
        
        Args:
            source: Data source ('bigquery', 'mssql', 'csv')
            query: SQL query
        
        Returns:
            Pandas DataFrame
        """
        if source not in self.connectors:
            raise ValueError(f"Data source '{source}' not initialized")
        
        return self.connectors[source].execute_query(query)
    
    def get_available_sources(self) -> list:
        """Get list of available data sources"""
        return list(self.connectors.keys())
    
    def close_all(self):
        """Close all connections"""
        for source, connector in self.connectors.items():
            try:
                connector.close()
                logger.info(f"Closed {source} connector")
            except Exception as e:
                log_error_with_context(logger, e, f"Error closing {source} connector")
