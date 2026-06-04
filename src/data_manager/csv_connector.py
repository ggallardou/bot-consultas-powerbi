"""
CSV File connector
"""
import os
import pandas as pd
from src.utils import setup_logger, log_error_with_context

logger = setup_logger(__name__)


class CSVConnector:
    """Connector for CSV files"""
    
    def __init__(self, file_path: str, encoding: str = 'utf-8', table_name: str = None):
        """
        Initialize CSV connector
        
        Args:
            file_path: Path to CSV file
            encoding: File encoding
            table_name: Virtual table name for this CSV
        """
        self.file_path = file_path
        self.encoding = encoding
        self.table_name = table_name or os.path.splitext(os.path.basename(file_path))[0]
        self.data = None
        self._load()
    
    def _load(self):
        """Load CSV file into memory"""
        try:
            if not os.path.exists(self.file_path):
                raise FileNotFoundError(f"CSV file not found: {self.file_path}")
            
            self.data = pd.read_csv(self.file_path, encoding=self.encoding)
            logger.info(f"Loaded CSV: {self.table_name} ({len(self.data)} rows, {len(self.data.columns)} columns)")
        except Exception as e:
            log_error_with_context(logger, e, f"Failed to load CSV: {self.file_path}")
            raise
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute query on CSV data using pandas
        This is a simplified implementation that supports basic filtering
        
        Args:
            query: SQL-like query (note: actual SQL execution not supported)
        
        Returns:
            Pandas DataFrame with results
        """
        try:
            # For CSV, we return the full dataframe
            # In production, you might want to use dask or sqlite for true SQL support
            logger.info(f"Retrieved all data from {self.table_name}")
            return self.data.copy()
        except Exception as e:
            log_error_with_context(logger, e, f"Query failed on CSV: {self.table_name}")
            raise
    
    def reload(self):
        """Reload CSV file from disk"""
        logger.info(f"Reloading CSV: {self.file_path}")
        self._load()
    
    def get_schema(self) -> list:
        """Get CSV schema"""
        return [
            {
                'name': col,
                'type': str(self.data[col].dtype),
                'nullable': self.data[col].isnull().any()
            }
            for col in self.data.columns
        ]
    
    def get_row_count(self) -> int:
        """Get number of rows"""
        return len(self.data)
