#!/usr/bin/env python3
"""
Context Manager - Manage command context and state
"""

from typing import Dict, Any
from utils.config import Config


class ContextManager:
    """Manage command-line context and user state"""
    
    def __init__(self, config: Config):
        """Initialize context manager"""
        self.config = config
        self.context = {}
        self.history = []
        self.max_history = 100
    
    def update(self, new_context: Dict) -> None:
        """Update context with new information"""
        if isinstance(new_context, dict):
            self.context.update(new_context)
    
    def get_current_context(self) -> Dict:
        """Get current context"""
        return self.context.copy()
    
    def add_to_history(self, event: Dict) -> None:
        """Add event to history"""
        self.history.append(event)
        
        # Trim history if needed
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
    
    def get_history(self, limit: int = 10) -> list:
        """Get recent history"""
        return self.history[-limit:]
    
    def clear_context(self) -> None:
        """Clear all context"""
        self.context = {}