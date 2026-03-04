"""
Utility helper functions
"""
import hashlib
import re
from typing import Optional, List, Dict, Any
import json
import logging

logger = logging.getLogger(__name__)


def hash_password(password: str) -> str:
    """
    Hash password using SHA256
    
    Args:
        password: Plain text password
        
    Returns:
        Hashed password
    """
    return hashlib.sha256(password.encode()).hexdigest()


def validate_email(email: str) -> bool:
    """
    Validate email format
    
    Args:
        email: Email address to validate
        
    Returns:
        True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def validate_password_strength(password: str) -> Dict[str, Any]:
    """
    Validate password strength
    
    Args:
        password: Password to validate
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'valid': True,
        'errors': []
    }
    
    if len(password) < 8:
        result['valid'] = False
        result['errors'].append('Password must be at least 8 characters')
    
    if not re.search(r'[A-Z]', password):
        result['valid'] = False
        result['errors'].append('Password must contain uppercase letter')
    
    if not re.search(r'[a-z]', password):
        result['valid'] = False
        result['errors'].append('Password must contain lowercase letter')
    
    if not re.search(r'\d', password):
        result['valid'] = False
        result['errors'].append('Password must contain digit')
    
    return result


def sanitize_input(text: str) -> str:
    """
    Sanitize user input
    
    Args:
        text: Input text to sanitize
        
    Returns:
        Sanitized text
    """
    text = text.strip()
    text = re.sub(r'[<>]', '', text)
    return text


def format_response(data: Any, status: str = 'success') -> Dict[str, Any]:
    """
    Format API response
    
    Args:
        data: Response data
        status: Response status
        
    Returns:
        Formatted response dictionary
    """
    return {
        'status': status,
        'data': data
    }


def parse_json_safe(json_string: str) -> Optional[Dict]:
    """
    Safely parse JSON string
    
    Args:
        json_string: JSON string to parse
        
    Returns:
        Parsed dictionary or None
    """
    try:
        return json.loads(json_string)
    except json.JSONDecodeError as e:
        logger.error(f"JSON parse error: {e}")
        return None


def calculate_complexity(code: str) -> int:
    """
    Calculate cyclomatic complexity (simplified)
    
    Args:
        code: Code string
        
    Returns:
        Complexity score
    """
    complexity = 1
    
    keywords = ['if', 'elif', 'else', 'for', 'while', 'try', 'except', 'and', 'or']
    
    for keyword in keywords:
        complexity += code.count(f' {keyword} ')
        complexity += code.count(f'\n{keyword} ')
    
    return complexity


def chunk_list(items: List, chunk_size: int) -> List[List]:
    """
    Split list into chunks
    
    Args:
        items: List to chunk
        chunk_size: Size of each chunk
        
    Returns:
        List of chunks
    """
    return [items[i:i + chunk_size] for i in range(0, len(items), chunk_size)]


def merge_dicts(*dicts: Dict) -> Dict:
    """
    Merge multiple dictionaries
    
    Args:
        *dicts: Dictionaries to merge
        
    Returns:
        Merged dictionary
    """
    result = {}
    for d in dicts:
        result.update(d)
    return result


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """
    Safely divide two numbers
    
    Args:
        numerator: Numerator
        denominator: Denominator
        default: Default value if division fails
        
    Returns:
        Division result or default
    """
    try:
        return numerator / denominator if denominator != 0 else default
    except (TypeError, ZeroDivisionError):
        return default


def truncate_string(text: str, max_length: int, suffix: str = '...') -> str:
    """
    Truncate string to max length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add
        
    Returns:
        Truncated string
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix
