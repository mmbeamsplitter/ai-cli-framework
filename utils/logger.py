#!/usr/bin/env python3
"""
Logging Utilities
"""

import logging
import sys
from pathlib import Path
from typing import Optional
from utils.config import Config


class Logger:
    """Custom logger for AI-CLI"""
    
    def __init__(self, config: Config):
        """Initialize logger"""
        self.config = config
        self.logger = logging.getLogger('ai-cli')
        
        # Configure logger
        self.logger.setLevel(logging.INFO)
        
        # Prevent duplicate handlers
        if not self.logger.handlers:
            # Console handler
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.INFO)
            
            # Formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(console_handler)
            
            # File handler (optional)
            log_dir = Path.home() / '.hermes' / 'logs'
            log_dir.mkdir(parents=True, exist_ok=True)
            log_file = log_dir / 'ai-cli.log'
            
            file_handler = logging.FileHandler(log_file)
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
    
    def info(self, message: str) -> None:
        """Log info message"""
        self.logger.info(message)
    
    def debug(self, message: str) -> None:
        """Log debug message"""
        self.logger.debug(message)
    
    def warning(self, message: str) -> None:
        """Log warning message"""
        self.logger.warning(message)
    
    def error(self, message: str) -> None:
        """Log error message"""
        self.logger.error(message)
    
    def command(self, command: str, status: str = 'executed') -> None:
        """Log command execution"""
        self.info(f"Command [{status}]: {command}")