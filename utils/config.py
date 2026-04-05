#!/usr/bin/env python3
"""
Configuration Management
"""

import yaml
from pathlib import Path
from typing import Any, Dict, Optional


class Config:
    """Configuration manager for AI-CLI"""
    
    def __init__(self, config_path: str = None):
        """Initialize configuration"""
        self.config_path = config_path or 'config.yaml'
        self.config = self._load_config()
    
    def _load_config(self) -> Dict:
        """Load configuration from file"""
        config_file = Path(self.config_path)
        
        if config_file.exists():
            try:
                with open(config_file, 'r') as f:
                    return yaml.safe_load(f) or {}
            except Exception as e:
                print(f"Warning: Could not load config file: {e}")
                return {}
        else:
            # Use default config
            return self._get_default_config()
    
    def _get_default_config(self) -> Dict:
        """Get default configuration"""
        return {
            'ai_provider': 'anthropic',
            'model': 'claude-3-5-sonnet-20241022',
            'api_key_env': 'ANTHROPIC_API_KEY',
            'domains': {
                'healthcare': {
                    'enabled': True,
                    'database_urls': ['https://api.ncbi.nlm.nih.gov']
                },
                'finance': {
                    'enabled': True,
                    'data_sources': ['alphavantage']
                },
                'devops': {
                    'enabled': True,
                    'cloud_providers': ['aws', 'gcp']
                }
            },
            'safety': {
                'command_preview': True,
                'cost_limit_per_hour': 10.0,
                'require_confirmation': True
            },
            'learning': {
                'enabled': True,
                'min_samples': 10,
                'update_interval': 'daily'
            }
        }
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get configuration value
        
        Args:
            key: Configuration key (supports dot notation)
            default: Default value if key not found
            
        Returns:
            Configuration value
        """
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any) -> None:
        """
        Set configuration value
        
        Args:
            key: Configuration key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        config = self.config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self, path: str = None) -> bool:
        """
        Save configuration to file
        
        Args:
            path: Path to save to (default: self.config_path)
            
        Returns:
            bool: True if successful
        """
        save_path = path or self.config_path
        try:
            with open(save_path, 'w') as f:
                yaml.dump(self.config, f, default_flow_style=False)
            return True
        except Exception as e:
            print(f"Warning: Could not save config: {e}")
            return False