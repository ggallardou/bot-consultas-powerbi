"""
LLM-powered query builder
Converts natural language requests to SQL queries
"""
import os
from typing import Optional, Dict, Any
import openai
from src.utils import setup_logger, sanitize_query, load_yaml_config, log_error_with_context
from .prompt_templates import PROMPT_TEMPLATES

logger = setup_logger(__name__)


class QueryBuilder:
    """Build SQL queries from natural language using LLM"""
    
    def __init__(self, config_path: str = 'config/datasources.yaml'):
        """
        Initialize Query Builder
        
        Args:
            config_path: Path to datasources config
        """
        self.config = load_yaml_config(config_path)
        self.schema_info = self._build_schema_info()
        openai.api_key = os.getenv('OPENAI_API_KEY')
    
    def _build_schema_info(self) -> str:
        """Build schema information from config"""
        datasources = self.config.get('datasources', {})
        schema_parts = []
        
        for source_name, source_config in datasources.items():
            if source_config.get('schema_info'):
                schema_parts.append(f"\n{source_config['schema_info']}")
        
        return ''.join(schema_parts)
    
    def generate_query(self, user_request: str, retries: int = 3) -> str:
        """
        Generate SQL query from natural language request
        
        Args:
            user_request: User's request in natural language
            retries: Number of retries on failure
        
        Returns:
            SQL query string
        """
        system_prompt = PROMPT_TEMPLATES['system'].format(
            schema_info=self.schema_info
        )
        user_prompt = PROMPT_TEMPLATES['user'].format(
            user_request=user_request
        )
        
        for attempt in range(retries):
            try:
                response = openai.ChatCompletion.create(
                    model=self.config['openai']['model'],
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=self.config['openai']['temperature'],
                    max_tokens=self.config['openai']['max_tokens']
                )
                
                query = response['choices'][0]['message']['content'].strip()
                logger.info(f"Generated query from request: {user_request[:50]}...")
                logger.debug(f"Query: {query}")
                
                # Validate query
                sanitize_query(query)
                
                return query
                
            except Exception as e:
                logger.warning(f"Query generation attempt {attempt + 1}/{retries} failed: {str(e)}")
                if attempt == retries - 1:
                    log_error_with_context(logger, e, f"Failed to generate query after {retries} attempts")
                    raise
    
    def validate_query(self, query: str) -> bool:
        """
        Validate SQL query for safety
        
        Args:
            query: SQL query to validate
        
        Returns:
            True if valid, raises exception otherwise
        """
        try:
            sanitize_query(query)
            return True
        except ValueError as e:
            logger.error(f"Query validation failed: {str(e)}")
            raise
