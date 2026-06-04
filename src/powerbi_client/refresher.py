"""
Power BI Dataset Refresher
Handles automatic refresh of Power BI datasets
"""
import os
import requests
from typing import Optional
from azure.identity import ClientSecretCredential
from src.utils import setup_logger, log_error_with_context

logger = setup_logger(__name__)


class PowerBIRefresher:
    """Manage Power BI dataset refresh"""
    
    def __init__(self):
        """
        Initialize Power BI refresher
        Uses Azure credentials from environment variables
        """
        self.tenant_id = os.getenv('POWERBI_TENANT_ID')
        self.client_id = os.getenv('POWERBI_CLIENT_ID')
        self.client_secret = os.getenv('POWERBI_CLIENT_SECRET')
        self.workspace_id = os.getenv('POWERBI_WORKSPACE_ID')
        self.dataset_id = os.getenv('POWERBI_DATASET_ID')
        
        if not all([self.tenant_id, self.client_id, self.client_secret, 
                   self.workspace_id, self.dataset_id]):
            raise ValueError("Missing Power BI configuration in environment variables")
        
        self.access_token = None
        self._authenticate()
    
    def _authenticate(self):
        """Authenticate with Azure and get access token"""
        try:
            credential = ClientSecretCredential(
                tenant_id=self.tenant_id,
                client_id=self.client_id,
                client_secret=self.client_secret
            )
            
            token = credential.get_token("https://analysis.windows.net/.default")
            self.access_token = token.token
            logger.info("Successfully authenticated with Power BI")
        except Exception as e:
            log_error_with_context(logger, e, "Power BI authentication failed")
            raise
    
    def refresh_dataset(self, timeout: int = 600) -> bool:
        """
        Trigger dataset refresh in Power BI
        
        Args:
            timeout: Timeout in seconds
        
        Returns:
            True if successful
        """
        try:
            url = (
                f"https://api.powerbi.com/v1.0/myorg/groups/{self.workspace_id}/"
                f"datasets/{self.dataset_id}/refreshes"
            )
            
            headers = {
                "Authorization": f"Bearer {self.access_token}",
                "Content-Type": "application/json"
            }
            
            response = requests.post(url, headers=headers, json={})
            
            if response.status_code == 202:
                logger.info(f"Dataset refresh triggered successfully")
                return True
            else:
                logger.error(f"Failed to trigger refresh: {response.text}")
                return False
                
        except Exception as e:
            log_error_with_context(logger, e, "Dataset refresh failed")
            return False
    
    def get_refresh_status(self) -> dict:
        """
        Get status of dataset refreshes
        
        Returns:
            Dictionary with refresh status
        """
        try:
            url = (
                f"https://api.powerbi.com/v1.0/myorg/groups/{self.workspace_id}/"
                f"datasets/{self.dataset_id}/refreshes"
            )
            
            headers = {
                "Authorization": f"Bearer {self.access_token}"
            }
            
            response = requests.get(url, headers=headers)
            
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Failed to get refresh status: {response.text}")
                return {}
                
        except Exception as e:
            log_error_with_context(logger, e, "Failed to get refresh status")
            return {}
