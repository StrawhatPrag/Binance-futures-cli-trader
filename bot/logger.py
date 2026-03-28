import logging
import os

def setup_logger(name="trading_bot", level=logging.INFO):
    """
    Initializes and configures the standard Python logger for the trading bot.
    
    The logs are written to the 'logs/trading_bot.log' file situated in the 
    root of the project directory.
    
    Args:
        name (str): The name of the logger instance.
        level (int): The logging level (e.g., logging.INFO, logging.ERROR).
        
    Returns:
        logging.Logger: The configured Logger instance.
    """
    # Create the logger
    logger = logging.getLogger(name)
    logger.setLevel(level)

    # Resolve the 'logs' directory path relative to this file's location
    current_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(current_dir)
    logs_dir = os.path.join(project_root, 'logs')
    
    # Ensure the logs directory exists, create it if it doesn't
    os.makedirs(logs_dir, exist_ok=True)
    
    # Define the absolute path for the log file
    log_file_path = os.path.join(logs_dir, 'trading_bot.log')

    # Only add handlers if they haven't been added yet to prevent duplicate logging
    if not logger.handlers:
        # Create a file handler for logging output
        file_handler = logging.FileHandler(log_file_path)
        file_handler.setLevel(level)
        
        # Define the format: timestamp - log level - module name - message
        # %(name)s acts as the module/logger name
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(name)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        
        # Attach the configured handler to the logger
        logger.addHandler(file_handler)

    return logger

# We initialize a default logger instance here so it can simply be imported
logger = setup_logger()
