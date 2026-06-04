"""
Google Cloud BigQuery connector
"""
import os
from typing import List, Optional
import pandas as pd
from google.cloud import bigquery
from google.oauth2 import service_account
from src.utils import setup_logger, log_query_execution, log_error_with_context

logger = setup_logger(__name__)


class GCPConnector:
    """Connector for Google Cloud BigQuery"""
    
    def __init__(self, project_id: str, credentials_path: str):
        """
        Initialize BigQuery connector
        
        Args:
            project_id: GCP project ID
            credentials_path: Path to GCP service account JSON
        """
        self.project_id = project_id
        self.credentials_path = credentials_path
        self.client = None
        self._connect()
    
    def _connect(self):
        """Establish connection to BigQuery"""
        try:
            if not os.path.exists(self.credentials_path):
                raise FileNotFoundError(f"Credentials file not found: {self.credentials_path}")
            
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path
            )
            self.client = bigquery.Client(
                project=self.project_id,
                credentials=credentials
            )
            logger.info(f"Connected to BigQuery project: {self.project_id}")
        except Exception as e:
            log_error_with_context(logger, e, "BigQuery connection initialization")
            raise
    
    def execute_query(self, query: str) -> pd.DataFrame:
        """
        Execute BigQuery query
        
        Args:
            query: SQL query string
        
        Returns:
            Pandas DataFrame with results
        """
        try:
            job_config = bigquery.QueryJobConfig()
            query_job = self.client.query(query, job_config=job_config)
            results = query_job.result()
            df = results.to_dataframe()
            
            log_query_execution(
                logger,
                query,
                query_job.total_elapsed_time.total_seconds(),
                len(df),
                "BigQuery"
            )
            
            return df
        except Exception as e:
            log_error_with_context(logger, e, f"Query execution failed: {query[:100]}")
            raise
    
    def list_datasets(self) -> List[str]:
        """List all datasets in the project"""
        try:
            datasets = list(self.client.list_datasets())
            return [dataset.dataset_id for dataset in datasets]
        except Exception as e:
            log_error_with_context(logger, e, "Failed to list datasets")
            raise
    
    def list_tables(self, dataset_id: str) -> List[str]:
        """List tables in a dataset"""
        try:
            dataset_ref = self.client.dataset(dataset_id)
            tables = list(self.client.list_tables(dataset_ref))
            return [table.table_id for table in tables]
        except Exception as e:
            log_error_with_context(logger, e, f"Failed to list tables in {dataset_id}")
            raise
    
    def get_table_schema(self, dataset_id: str, table_id: str) -> List[dict]:
        """Get schema of a table"""
        try:
            table_ref = self.client.dataset(dataset_id).table(table_id)
            table = self.client.get_table(table_ref)
            
            schema = []
            for field in table.schema:
                schema.append({
                    'name': field.name,
                    'type': field.field_type,
                    'mode': field.mode,
                    'description': field.description
                })
            return schema
        except Exception as e:
            log_error_with_context(logger, e, f"Failed to get schema for {dataset_id}.{table_id}")
            raise
    
    def close(self):
        """Close connection"""
        if self.client:
            logger.info("BigQuery connection closed")
