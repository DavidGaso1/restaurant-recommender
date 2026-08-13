"""
Nutridine AI Health Advisor - Utility Functions
Enhanced utilities for configuration, data loading, and file management
with comprehensive error handling and logging
"""

import os
import yaml
import json
import logging
from dotenv import load_dotenv
from pathlib import Path
from typing import Union, Optional, Dict, Any, List
from datetime import datetime
import hashlib


# ============================================================================
# LOGGING SETUP
# ============================================================================

logger = logging.getLogger(__name__)


# ============================================================================
# PATH CONSTANTS (Update these based on your project structure)
# ============================================================================

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent
CODE_DIR = Path(__file__).parent
DATA_DIR = CODE_DIR / "data"
CONFIG_DIR = CODE_DIR / "config"  # Config files are in Code/config/
LOGS_DIR = PROJECT_ROOT / "logs"
CACHE_DIR = DATA_DIR / "cache"

# Specific file paths
PROMPT_CONFIG_PATH = CONFIG_DIR / "prompt_config.yaml"
APP_CONFIG_PATH = CONFIG_DIR / "config.yaml"
INGESTION_CONFIG_PATH = CONFIG_DIR / "ingestion_config.yaml"
ENV_FPATH = PROJECT_ROOT / ".env"
NUTRITION_DB_PATH = DATA_DIR / "nutrition_database.json"
RAG_COLLECTION_PATH = DATA_DIR / "vector_db"

# Create directories if they don't exist
for directory in [DATA_DIR, CONFIG_DIR, LOGS_DIR, CACHE_DIR]:
    directory.mkdir(parents=True, exist_ok=True)


# ============================================================================
# ENVIRONMENT VARIABLE LOADING
# ============================================================================

def load_env(required_keys: Optional[List[str]] = None, 
             env_path: Optional[Path] = None,
             strict: bool = True) -> Dict[str, str]:
    """
    Load environment variables from .env file with validation.
    
    Args:
        required_keys: List of required environment variable keys
        env_path: Path to .env file (defaults to ENV_FPATH)
        strict: If True, raise error when required keys missing
    
    Returns:
        Dictionary of loaded environment variables
    
    Raises:
        FileNotFoundError: If .env file not found
        ValueError: If required keys are missing (when strict=True)
    
    Example:
        >>> load_env(['GROQ_API_KEY', 'GEMINI_API_KEY'], strict=False)
        {'GROQ_API_KEY': 'xxx', 'GEMINI_API_KEY': None}
    """
    env_path = env_path or ENV_FPATH
    
    if not env_path.exists():
        logger.warning(f"Environment file not found: {env_path}")
        if strict:
            raise FileNotFoundError(f"Required .env file not found: {env_path}")
        return {}
    
    # Load environment variables
    load_dotenv(env_path, override=True)
    logger.info(f"Loaded environment variables from: {env_path}")
    
    # Validate required keys
    loaded_vars = {}
    missing_keys = []
    
    if required_keys:
        for key in required_keys:
            value = os.getenv(key)
            loaded_vars[key] = value
            
            if not value:
                missing_keys.append(key)
                logger.warning(f"Required environment variable '{key}' is missing")
        
        if missing_keys and strict:
            raise ValueError(
                f"Missing required environment variables: {', '.join(missing_keys)}. "
                f"Please set them in {env_path}"
            )
    
    return loaded_vars


def get_api_key(provider: str, fallback: Optional[str] = None) -> Optional[str]:
    """
    Get API key for a specific provider.
    
    Args:
        provider: Provider name (groq, gemini, openai, etc.)
        fallback: Fallback value if key not found
    
    Returns:
        API key or None
    
    Example:
        >>> key = get_api_key('groq')
        >>> if key:
        >>>     print("Groq API available")
    """
    key_map = {
        'groq': 'GROQ_API_KEY',
        'gemini': 'GEMINI_API_KEY',
        'openai': 'OPENAI_API_KEY',
        'anthropic': 'ANTHROPIC_API_KEY'
    }
    
    env_key = key_map.get(provider.lower())
    if not env_key:
        logger.error(f"Unknown provider: {provider}")
        return fallback
    
    api_key = os.getenv(env_key)
    
    if not api_key:
        logger.warning(f"API key for {provider} not found in environment")
        return fallback
    
    # Mask key for logging (show only first/last 4 chars)
    masked_key = f"{api_key[:4]}...{api_key[-4:]}" if len(api_key) > 8 else "****"
    logger.debug(f"Loaded API key for {provider}: {masked_key}")
    
    return api_key


# ============================================================================
# YAML CONFIGURATION LOADING
# ============================================================================

def load_yaml_config(file_path: Union[str, Path], 
                     validate_schema: bool = False,
                     cache: bool = True) -> Dict[str, Any]:
    """
    Load a YAML configuration file with validation and caching.
    
    Args:
        file_path: Path to the YAML file
        validate_schema: Whether to validate config structure
        cache: Whether to cache the loaded config
    
    Returns:
        Parsed YAML content as a dictionary
    
    Raises:
        FileNotFoundError: If the file does not exist
        yaml.YAMLError: If there's an error parsing YAML
        IOError: If there's an error reading the file
    
    Example:
        >>> config = load_yaml_config('prompt_config.yaml')
        >>> basic_prompt = config['nutrition_advisor_basic']
    """
    file_path = Path(file_path)
    
    # Check cache first
    if cache and hasattr(load_yaml_config, '_cache'):
        if file_path in load_yaml_config._cache:
            logger.debug(f"Loading config from cache: {file_path}")
            return load_yaml_config._cache[file_path]
    
    # Check if file exists
    if not file_path.exists():
        logger.error(f"YAML config file not found: {file_path}")
        raise FileNotFoundError(f"YAML config file not found: {file_path}")
    
    # Read and parse the YAML file
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            config = yaml.safe_load(file)
        
        logger.info(f"Loaded YAML config: {file_path} ({len(config)} entries)")
        
        # Validate schema if requested
        if validate_schema:
            _validate_prompt_config(config, file_path)
        
        # Cache the result
        if cache:
            if not hasattr(load_yaml_config, '_cache'):
                load_yaml_config._cache = {}
            load_yaml_config._cache[file_path] = config
        
        return config
        
    except yaml.YAMLError as e:
        logger.error(f"Error parsing YAML file {file_path}: {e}")
        raise yaml.YAMLError(f"Error parsing YAML file: {e}") from e
    except IOError as e:
        logger.error(f"Error reading YAML file {file_path}: {e}")
        raise IOError(f"Error reading YAML file: {e}") from e


def _validate_prompt_config(config: Dict[str, Any], file_path: Path) -> None:
    """
    Validate prompt configuration structure.
    
    Args:
        config: Configuration dictionary to validate
        file_path: Path to config file (for error messages)
    
    Raises:
        ValueError: If config structure is invalid
    """
    required_fields = ['role', 'output_constraints', 'output_format']
    
    for prompt_name, prompt_config in config.items():
        if not isinstance(prompt_config, dict):
            raise ValueError(
                f"Invalid config structure in {file_path}: "
                f"'{prompt_name}' must be a dictionary"
            )
        
        # Check for required fields (relaxed - only warn)
        missing_fields = [field for field in required_fields if field not in prompt_config]
        if missing_fields:
            logger.warning(
                f"Prompt '{prompt_name}' missing recommended fields: {missing_fields}"
            )


def save_yaml_config(config: Dict[str, Any], 
                     file_path: Union[str, Path],
                     add_timestamp: bool = True) -> None:
    """
    Save configuration to YAML file.
    
    Args:
        config: Configuration dictionary to save
        file_path: Destination path
        add_timestamp: Whether to add timestamp comment
    
    Raises:
        IOError: If file cannot be written
    """
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            if add_timestamp:
                f.write(f"# Generated: {datetime.utcnow().isoformat()}\n")
                f.write(f"# Nutridine Prompt Configuration\n\n")
            yaml.dump(config, f, default_flow_style=False, sort_keys=False, allow_unicode=True)
        
        logger.info(f"Saved YAML config to: {file_path}")
    except IOError as e:
        logger.error(f"Error writing YAML file {file_path}: {e}")
        raise IOError(f"Error writing YAML file: {e}") from e


# ============================================================================
# JSON DATA LOADING (for nutrition databases, food items, etc.)
# ============================================================================

def load_json_data(file_path: Union[str, Path], 
                   default: Optional[Any] = None) -> Any:
    """
    Load JSON data file with error handling.
    
    Args:
        file_path: Path to JSON file
        default: Default value if file not found or invalid
    
    Returns:
        Parsed JSON data or default value
    
    Example:
        >>> nutrition_db = load_json_data('nutrition_database.json', default={})
    """
    file_path = Path(file_path)
    
    if not file_path.exists():
        logger.warning(f"JSON file not found: {file_path}. Using default.")
        return default if default is not None else {}
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        logger.info(f"Loaded JSON data from: {file_path}")
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in {file_path}: {e}")
        return default if default is not None else {}
    except IOError as e:
        logger.error(f"Error reading JSON file {file_path}: {e}")
        return default if default is not None else {}


def save_json_data(data: Any, 
                   file_path: Union[str, Path],
                   indent: int = 2,
                   backup: bool = True) -> None:
    """
    Save data to JSON file with backup option.
    
    Args:
        data: Data to save
        file_path: Destination path
        indent: JSON indentation level
        backup: Whether to backup existing file
    
    Raises:
        IOError: If file cannot be written
    """
    file_path = Path(file_path)
    file_path.parent.mkdir(parents=True, exist_ok=True)
    
    # Backup existing file
    if backup and file_path.exists():
        backup_path = file_path.with_suffix(f'.{datetime.now().strftime("%Y%m%d_%H%M%S")}.bak')
        try:
            file_path.rename(backup_path)
            logger.info(f"Backed up existing file to: {backup_path}")
        except Exception as e:
            logger.warning(f"Could not backup file: {e}")
    
    try:
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=indent, ensure_ascii=False)
        logger.info(f"Saved JSON data to: {file_path}")
    except IOError as e:
        logger.error(f"Error writing JSON file {file_path}: {e}")
        raise IOError(f"Error writing JSON file: {e}") from e


# ============================================================================
# NUTRITION DATABASE LOADING
# ============================================================================

def load_nutrition_database(db_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    Load the nutrition knowledge database.
    
    Args:
        db_path: Path to nutrition database (defaults to NUTRITION_DB_PATH)
    
    Returns:
        Nutrition database dictionary
    
    Example:
        >>> db = load_nutrition_database()
        >>> protein_info = db['nutrients']['protein']
    """
    db_path = db_path or NUTRITION_DB_PATH
    
    nutrition_db = load_json_data(db_path, default={
        'nutrients': {},
        'food_items': {},
        'dietary_patterns': {},
        'allergens': {},
        'health_conditions': {}
    })
    
    logger.info(f"Loaded nutrition database with {len(nutrition_db.get('food_items', {}))} food items")
    return nutrition_db


def load_food_items_batch(food_ids: List[str], 
                          db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    """
    Load multiple food items from database.
    
    Args:
        food_ids: List of food item IDs
        db_path: Path to nutrition database
    
    Returns:
        List of food item dictionaries
    """
    db = load_nutrition_database(db_path)
    food_items = db.get('food_items', {})
    
    results = []
    for food_id in food_ids:
        if food_id in food_items:
            results.append(food_items[food_id])
        else:
            logger.warning(f"Food item not found: {food_id}")
    
    logger.info(f"Loaded {len(results)}/{len(food_ids)} food items")
    return results


# ============================================================================
# FILE I/O UTILITIES
# ============================================================================

def save_text_to_file(text: str, 
                      filepath: Union[str, Path], 
                      header: Optional[str] = None,
                      add_timestamp: bool = True,
                      encoding: str = 'utf-8') -> None:
    """
    Save text content to a file with optional header and timestamp.
    
    Args:
        text: The content to write
        filepath: Destination path for the file
        header: Optional header text to include at the top
        add_timestamp: Whether to add timestamp to header
        encoding: File encoding
    
    Raises:
        IOError: If the file cannot be written
    
    Example:
        >>> save_text_to_file(
        >>>     "Analysis results...", 
        >>>     "results.txt", 
        >>>     header="Food Analysis Report"
        >>> )
    """
    try:
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)

        with open(filepath, "w", encoding=encoding) as f:
            if header:
                f.write(f"# {header}\n")
                if add_timestamp:
                    f.write(f"# Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("# " + "=" * 60 + "\n\n")
            f.write(text)
        
        logger.info(f"Saved text to file: {filepath}")

    except IOError as e:
        logger.error(f"Error writing to file {filepath}: {e}")
        raise IOError(f"Error writing to file {filepath}: {e}") from e


def read_text_file(filepath: Union[str, Path], 
                   encoding: str = 'utf-8',
                   strip: bool = True) -> str:
    """
    Read text file with error handling.
    
    Args:
        filepath: Path to file
        encoding: File encoding
        strip: Whether to strip whitespace
    
    Returns:
        File contents as string
    
    Raises:
        FileNotFoundError: If file doesn't exist
        IOError: If file cannot be read
    """
    filepath = Path(filepath)
    
    if not filepath.exists():
        raise FileNotFoundError(f"File not found: {filepath}")
    
    try:
        with open(filepath, 'r', encoding=encoding) as f:
            content = f.read()
        
        if strip:
            content = content.strip()
        
        logger.debug(f"Read {len(content)} characters from: {filepath}")
        return content
    except IOError as e:
        logger.error(f"Error reading file {filepath}: {e}")
        raise IOError(f"Error reading file: {e}") from e


# ============================================================================
# CACHING UTILITIES
# ============================================================================

def get_cache_key(data: Union[str, Dict, List]) -> str:
    """
    Generate cache key from data.
    
    Args:
        data: Data to generate key from
    
    Returns:
        MD5 hash as cache key
    """
    if isinstance(data, (dict, list)):
        data = json.dumps(data, sort_keys=True)
    
    return hashlib.md5(data.encode()).hexdigest()


def load_from_cache(cache_key: str, 
                    cache_dir: Optional[Path] = None,
                    max_age_seconds: Optional[int] = None) -> Optional[Any]:
    """
    Load data from cache if available and not expired.
    
    Args:
        cache_key: Cache key
        cache_dir: Cache directory (defaults to CACHE_DIR)
        max_age_seconds: Maximum age in seconds (None = no expiry)
    
    Returns:
        Cached data or None if not found/expired
    """
    cache_dir = cache_dir or CACHE_DIR
    cache_file = cache_dir / f"{cache_key}.json"
    
    if not cache_file.exists():
        return None
    
    # Check age if max_age specified
    if max_age_seconds:
        file_age = datetime.now().timestamp() - cache_file.stat().st_mtime
        if file_age > max_age_seconds:
            logger.debug(f"Cache expired: {cache_key}")
            return None
    
    try:
        data = load_json_data(cache_file)
        logger.debug(f"Loaded from cache: {cache_key}")
        return data
    except Exception as e:
        logger.warning(f"Error loading cache {cache_key}: {e}")
        return None


def save_to_cache(data: Any, 
                  cache_key: str,
                  cache_dir: Optional[Path] = None) -> None:
    """
    Save data to cache.
    
    Args:
        data: Data to cache
        cache_key: Cache key
        cache_dir: Cache directory (defaults to CACHE_DIR)
    """
    cache_dir = cache_dir or CACHE_DIR
    cache_file = cache_dir / f"{cache_key}.json"
    
    try:
        save_json_data(data, cache_file, backup=False)
        logger.debug(f"Saved to cache: {cache_key}")
    except Exception as e:
        logger.warning(f"Error saving to cache {cache_key}: {e}")


def clear_cache(cache_dir: Optional[Path] = None, 
                older_than_seconds: Optional[int] = None) -> int:
    """
    Clear cache files.
    
    Args:
        cache_dir: Cache directory (defaults to CACHE_DIR)
        older_than_seconds: Only clear files older than this (None = clear all)
    
    Returns:
        Number of files deleted
    """
    cache_dir = cache_dir or CACHE_DIR
    deleted_count = 0
    
    if not cache_dir.exists():
        return 0
    
    current_time = datetime.now().timestamp()
    
    for cache_file in cache_dir.glob("*.json"):
        try:
            if older_than_seconds:
                file_age = current_time - cache_file.stat().st_mtime
                if file_age < older_than_seconds:
                    continue
            
            cache_file.unlink()
            deleted_count += 1
        except Exception as e:
            logger.warning(f"Error deleting cache file {cache_file}: {e}")
    
    logger.info(f"Cleared {deleted_count} cache files")
    return deleted_count


# ============================================================================
# VALIDATION UTILITIES
# ============================================================================

def validate_food_item(food_item: Dict[str, Any]) -> bool:
    """
    Validate food item structure.
    
    Args:
        food_item: Food item dictionary
    
    Returns:
        True if valid, False otherwise
    """
    required_fields = ['name']
    recommended_fields = ['nutrition', 'dietary_tags']
    
    # Check required fields
    for field in required_fields:
        if field not in food_item:
            logger.error(f"Food item missing required field: {field}")
            return False
    
    # Warn about missing recommended fields
    for field in recommended_fields:
        if field not in food_item:
            logger.warning(f"Food item missing recommended field: {field}")
    
    # Validate nutrition structure if present
    if 'nutrition' in food_item:
        nutrition = food_item['nutrition']
        if not isinstance(nutrition, dict):
            logger.error("Nutrition field must be a dictionary")
            return False
    
    return True


def validate_user_profile(profile: Dict[str, Any]) -> bool:
    """
    Validate user profile structure.
    
    Args:
        profile: User profile dictionary
    
    Returns:
        True if valid, False otherwise
    """
    valid_activity_levels = ['sedentary', 'light', 'moderate', 'active', 'very_active']
    
    # Validate activity level if present
    if 'activity_level' in profile:
        if profile['activity_level'] not in valid_activity_levels:
            logger.warning(f"Invalid activity level: {profile['activity_level']}")
    
    # Validate allergies is a list
    if 'allergies' in profile and not isinstance(profile['allergies'], list):
        logger.error("Allergies must be a list")
        return False
    
    # Validate dietary restrictions is a list
    if 'dietary_restrictions' in profile and not isinstance(profile['dietary_restrictions'], list):
        logger.error("Dietary restrictions must be a list")
        return False
    
    return True


# ============================================================================
# DEBUGGING & LOGGING UTILITIES
# ============================================================================

def setup_logging(log_level: str = "INFO",
                  log_file: Optional[Path] = None,
                  format_string: Optional[str] = None) -> None:
    """
    Setup logging configuration for the application.
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR)
        log_file: Optional log file path
        format_string: Custom format string
    """
    if format_string is None:
        format_string = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    handlers = [logging.StreamHandler()]
    
    if log_file:
        log_file = Path(log_file)
        log_file.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))
    
    logging.basicConfig(
        level=getattr(logging, log_level.upper()),
        format=format_string,
        handlers=handlers
    )
    
    logger.info(f"Logging configured: level={log_level}, file={log_file}")


def log_function_call(func_name: str, **kwargs) -> None:
    """
    Log function call with parameters for debugging.
    
    Args:
        func_name: Name of function being called
        **kwargs: Function parameters
    """
    params_str = ", ".join(f"{k}={v}" for k, v in kwargs.items())
    logger.debug(f"Function call: {func_name}({params_str})")


# ============================================================================
# INITIALIZATION
# ============================================================================

def initialize_nutridine_environment(debug: bool = False) -> Dict[str, Any]:
    """
    Initialize Nutridine environment: load configs, setup logging, etc.
    
    Args:
        debug: Enable debug mode
    
    Returns:
        Dictionary with loaded configurations and status
    """
    # Setup logging
    log_level = "DEBUG" if debug else "INFO"
    log_file = LOGS_DIR / f"nutridine_{datetime.now().strftime('%Y%m%d')}.log"
    setup_logging(log_level=log_level, log_file=log_file)
    
    logger.info("Initializing Nutridine AI Health Advisor environment...")
    
    # Load environment variables
    try:
        env_vars = load_env(
            required_keys=['GROQ_API_KEY', 'GEMINI_API_KEY'],
            strict=False
        )
    except Exception as e:
        logger.warning(f"Error loading environment: {e}")
        env_vars = {}
    
    # Load prompt configuration
    try:
        prompt_config = load_yaml_config(PROMPT_CONFIG_PATH, validate_schema=True)
    except Exception as e:
        logger.warning(f"Error loading prompt config: {e}")
        prompt_config = {}
    
    # Load nutrition database
    try:
        nutrition_db = load_nutrition_database()
    except Exception as e:
        logger.warning(f"Error loading nutrition database: {e}")
        nutrition_db = {}
    
    status = {
        'initialized': True,
        'debug_mode': debug,
        'env_loaded': bool(env_vars),
        'prompt_config_loaded': bool(prompt_config),
        'nutrition_db_loaded': bool(nutrition_db),
        'groq_available': bool(env_vars.get('GROQ_API_KEY')),
        'gemini_available': bool(env_vars.get('GEMINI_API_KEY'))
    }
    
    logger.info(f"Initialization complete: {status}")
    return status