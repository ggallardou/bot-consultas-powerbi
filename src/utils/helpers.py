"""
Helper functions for the bot
"""
import os
import yaml
from datetime import datetime
from typing import Dict, Any


def load_yaml_config(file_path: str) -> Dict[str, Any]:
    """
    Load YAML configuration file with environment variable substitution
    
    Args:
        file_path: Path to YAML file
    
    Returns:
        Parsed configuration dictionary
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Replace environment variables
    for key, value in os.environ.items():
        content = content.replace(f'${{{key}}}', value)
    
    return yaml.safe_load(content)


def sanitize_query(query: str) -> str:
    """
    Sanitize SQL query to prevent injection attacks
    
    Args:
        query: SQL query string
    
    Returns:
        Sanitized query
    """
    # Remove common SQL injection patterns
    dangerous_patterns = [
        'DROP ',
        'DELETE ',
        'TRUNCATE ',
        'ALTER ',
        'CREATE ',
        'INSERT ',
        'UPDATE ',
        'EXEC ',
        'EXECUTE ',
        '--',
        '/*',
        '*/',
        'xp_',
        'sp_'
    ]
    
    query_upper = query.upper()
    for pattern in dangerous_patterns:
        if pattern in query_upper:
            raise ValueError(f"Potentially dangerous SQL pattern detected: {pattern}")
    
    return query


def format_result_for_export(result_df, format_type: str = "dict"):
    """
    Format query result for different export types
    
    Args:
        result_df: Pandas DataFrame with results
        format_type: 'dict', 'json', 'csv', 'excel'
    
    Returns:
        Formatted result
    """
    if format_type == "dict":
        return result_df.to_dict(orient='records')
    elif format_type == "json":
        return result_df.to_json(orient='records', date_format='iso')
    elif format_type == "csv":
        return result_df.to_csv(index=False)
    elif format_type == "excel":
        return result_df
    else:
        return result_df.to_dict(orient='records')


def timestamp_now() -> str:
    """
    Get current timestamp in ISO format
    
    Returns:
        ISO format timestamp
    """
    return datetime.now().isoformat()


def humanize_bytes(num_bytes: int) -> str:
    """
    Convert bytes to human readable format
    
    Args:
        num_bytes: Number of bytes
    
    Returns:
        Formatted string
    """
    for unit in ['B', 'KB', 'MB', 'GB']:
        if num_bytes < 1024.0:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} TB"
