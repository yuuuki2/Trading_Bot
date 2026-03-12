"""
Logger Setup - Configures logging for the trading system
Provides structured logging with different levels and file outputs
"""

import os
import logging
import logging.handlers
from datetime import datetime


def setup_logger(name: str, level: str = None) -> logging.Logger:
    """
    Setzt einen Logger für das Trading System auf
    """
    
    # Get log level from environment or default
    if level is None:
        level = os.getenv('LOG_LEVEL', 'INFO')
    
    # Create logs directory
    log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
    os.makedirs(log_dir, exist_ok=True)
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper()))
    
    # Avoid duplicate handlers
    if logger.handlers:
        return logger
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s'
    )
    
    simple_formatter = logging.Formatter(
        '%(asctime)s - %(levelname)s - %(message)s'
    )
    
    # File handler for all logs
    today = datetime.now().strftime('%Y-%m-%d')
    file_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, f'trading_ai_{today}.log'),
        maxBytes=10*1024*1024,  # 10MB
        backupCount=5
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # File handler for errors only
    error_handler = logging.handlers.RotatingFileHandler(
        os.path.join(log_dir, f'errors_{today}.log'),
        maxBytes=5*1024*1024,  # 5MB
        backupCount=3
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(detailed_formatter)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)
    logger.addHandler(console_handler)
    
    return logger


def log_trade_signal(logger: logging.Logger, signal: dict):
    """
    Protokolliert ein Trading-Signal
    """
    logger.info(f"TRADE_SIGNAL: {signal['action'].upper()} {signal['symbol']} "
               f"at {signal['price']:.2f} (confidence: {signal['confidence']:.3f}, "
               f"module: {signal.get('ai_module', 'unknown')})")


def log_execution_result(logger: logging.Logger, result: dict):
    """
    Protokolliert ein Ausführungsergebnis
    """
    if result.get('success'):
        logger.info(f"EXECUTION_SUCCESS: Order {result.get('order_id', 'unknown')} "
                   f"executed at {result.get('execution_price', 'unknown')}")
    else:
        logger.error(f"EXECUTION_FAILED: {result.get('error', 'Unknown error')}")


def log_portfolio_update(logger: logging.Logger, portfolio: dict):
    """
    Protokolliert Portfolio-Updates
    """
    logger.info(f"PORTFOLIO_UPDATE: Total value: {portfolio.get('total_value', 0):.2f}, "
               f"Return: {portfolio.get('total_return_pct', 0)*100:.2f}%, "
               f"Positions: {portfolio.get('positions_count', 0)}")


if __name__ == "__main__":
    # Test the logger
    test_logger = setup_logger('test_logger')
    
    test_logger.info("This is an info message")
    test_logger.warning("This is a warning message")
    test_logger.error("This is an error message")
    
    # Test signal logging
    test_signal = {
        'symbol': 'AAPL',
        'action': 'buy',
        'price': 150.0,
        'confidence': 0.85,
        'ai_module': 'high_risk'
    }
    
    log_trade_signal(test_logger, test_signal)