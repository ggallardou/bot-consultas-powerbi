"""
Microsoft SQL Server connector
"""
from typing import List, Optional
import pandas as pd
from sqlalchemy import create_engine, inspect, text
from src.utils import setup_logger, log_query_execution, log_error_with_context

logger = setup_logger(__name__)


class MSSQLConnector:
    """Connector for Microsoft SQL Server"""
    
    def __init__(self, server: str, database: str, user: str, password: str, driver: str = "ODBC Driver 17 for SQL Server"):
        """
        Initialize SQL Server connector
        
        Args:
            server: Server address
            database: Database name
            user: Username
            password: Password
            driver: ODBC driver name
        """
        self.server = server
        self.database = database
        self.user = user
        self.password = password
        self.driver = driver
        self.engine = None
        self._connect()
    
    def _connect(self):
        """Establish connection to SQL Server"""
        try:
            connection_string = (
                f"mssql+pyodbc://{self.user}:{self.password}@"
                f"{self.server}/{self.database}?"
                f"driver={self.driver.replace(' ', '+')}"
            )
            self.engine = create_engine(connection_string, echo=False)
            
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            
            logger.info(f"Connected to SQL Server: {self.server}/{self.database}")
        except Exception as e:
            log_error_with_context(logger, e, "SQL Server connection initialization")
            raise
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute SQL Server query
        
        Args:
            query: SQL query string
        
        Returns:
            Pandas DataFrame with results
        """
        try:
            df = pd.read_sql(query, self.engine)
            
            log_query_execution(
                logger,
                query,
                0,
                len(df),
                "SQL Server"
            )
            
            return df
        except Exception as e:
            log_error_with_context(logger, e, f"Query execution failed: {query[:100]}")
            raise
    
    def list_tables(self) -> List[str]:
        """List all tables in the database"""
        try:
            inspector = inspect(self.engine)
            tables = inspector.get_table_names()
            logger.info(f"Found {len(tables)} tables in {self.database}")
            return tables
        except Exception as e:
            log_error_with_context(logger, e, "Failed to list tables")
            raise
    
    def get_table_schema(self, table_name: str) -> List[dict]:
        """Get schema of a table"""
        try:
            inspector = inspect(self.engine)
            columns = inspector.get_columns(table_name)
            
            schema = []
            for col in columns:
                schema.append({
                    'name': col['name'],
                    'type': str(col['type']),
                    'nullable': col['nullable'],
                    'default': col['default']
                })
            return schema
        except Exception as e:
            log_error_with_context(logger, e, f"Failed to get schema for {table_name}")
            raise
    
    def get_row_count(self, table_name: str) -> int:
        """Get row count for a table"""
        try:
            query = f"SELECT COUNT(*) as count FROM {table_name}"
            result = pd.read_sql(query, self.engine)
            return result['count'].iloc[0]
        except Exception as e:
            log_error_with_context(logger, e, f"Failed to get row count for {table_name}")
            raise
    
    def close(self):
        """Close connection"""
        if self.engine:
            self.engine.dispose()
            logger.info("SQL Server connection closed")
