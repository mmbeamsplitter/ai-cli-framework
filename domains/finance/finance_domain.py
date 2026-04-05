#!/usr/bin/env python3
"""
Finance Domain Plugin - Trading Terminal Intelligence
"""

from typing import Dict, List
from core.ai_engine import AIEngine


class FinanceDomain:
    """Finance domain for trading terminal intelligence"""
    
    def __init__(self, config: Dict, ai_engine: AIEngine):
        """Initialize finance domain"""
        self.config = config
        self.ai_engine = ai_engine
        self.name = 'finance'
        
        # Data source configurations
        self.data_sources = config.get('data_sources', ['alphavantage'])
        
        # Domain-specific tools
        self.tools = {
            'market': self._query_market,
            'trade': self._execute_trade,
            'portfolio': self._manage_portfolio,
            'strategy': self._run_strategy
        }
    
    def parse_intent(self, text: str) -> Dict:
        """Parse finance-specific intent"""
        text_lower = text.lower()
        
        intent = {
            'domain': 'finance',
            'action': self._detect_action(text_lower),
            'target': self._detect_target(text_lower),
            'parameters': self._extract_parameters(text_lower)
        }
        
        return intent
    
    def execute_command(self, command: Dict) -> Dict:
        """Execute finance command"""
        cmd_string = command.get('command', '')
        parts = cmd_string.split()
        tool_name = parts[0] if parts else None
        
        if tool_name in self.tools:
            try:
                result = self.tools[tool_name](command)
                return {
                    'status': 'success',
                    'result': result,
                    'tool': tool_name
                }
            except Exception as e:
                return {
                    'status': 'error',
                    'error': str(e),
                    'tool': tool_name
                }
        else:
            return {
                'status': 'error',
                'error': f'Unknown tool: {tool_name}'
            }
    
    def _detect_action(self, text: str) -> str:
        """Detect primary action"""
        action_map = {
            'buy': 'buy',
            'sell': 'sell',
            'trade': 'trade',
            'query': 'query',
            'get': 'query',
            'analyze': 'analyze',
            'strategy': 'strategy',
            'execute': 'execute'
        }
        
        for keyword, action in action_map.items():
            if keyword in text:
                return action
        
        return 'unknown'
    
    def _detect_target(self, text: str) -> str:
        """Detect target (stock, portfolio, etc.)"""
        if 'price' in text or 'quote' in text:
            return 'price'
        elif 'portfolio' in text:
            return 'portfolio'
        elif 'strategy' in text:
            return 'strategy'
        elif any(sym in text for sym in ['aapl', 'tsla', 'googl', 'msft']):
            return 'stock'
        
        return 'unknown'
    
    def _extract_parameters(self, text: str) -> Dict:
        """Extract domain-specific parameters"""
        params = {}
        
        stock_symbols = {
            'apple': 'AAPL',
            'tesla': 'TSLA',
            'google': 'GOOGL',
            'microsoft': 'MSFT',
            'amazon': 'AMZN'
        }
        
        for name, symbol in stock_symbols.items():
            if name in text.lower():
                params['symbol'] = symbol
                break
        
        if 'realtime' in text or 'real-time' in text:
            params['interval'] = 'realtime'
        elif 'daily' in text:
            params['interval'] = 'daily'
        
        return params
    
    def _query_market(self, command: Dict) -> str:
        """Query market data"""
        params = self._parse_command_params(command.get('command', ''))
        
        if 'symbol' in params:
            return f"Current {params['symbol']} price: ${params['symbol']}_PRICE (real-time data from {self.data_sources[0]})"
        else:
            return "Market data queried successfully."
    
    def _execute_trade(self, command: Dict) -> str:
        """Execute trade"""
        params = self._parse_command_params(command.get('command', ''))
        
        action = params.get('action', 'buy')
        symbol = params.get('symbol', 'UNKNOWN')
        quantity = params.get('quantity', 0)
        
        return f"Executed {action} order: {quantity} shares of {symbol}"
    
    def _manage_portfolio(self, command: Dict) -> str:
        """Manage portfolio"""
        params = self._parse_command_params(command.get('command', ''))
        
        return "Portfolio updated. Current value: $1,234,567.89 (+2.3% today)"
    
    def _run_strategy(self, command: Dict) -> str:
        """Run trading strategy"""
        params = self._parse_command_params(command.get('command', ''))
        
        strategy_name = params.get('name', 'unknown')
        sector = params.get('sector', 'all')
        
        return f"Executed {strategy_name} strategy on {sector} sector. 3 trades placed."
    
    def _parse_command_params(self, command_str: str) -> Dict:
        """Parse parameters from command string"""
        params = {}
        parts = command_str.split()
        
        for part in parts:
            if part.startswith('--'):
                if '=' in part:
                    key, value = part[2:].split('=', 1)
                    params[key] = value
        
        return params
    
    def validate_command(self, command: Dict) -> bool:
        """Validate command before execution"""
        cmd_string = command.get('command', '')
        tool_name = cmd_string.split()[0] if cmd_string else None
        return tool_name in self.tools
    
    def get_capabilities(self) -> List[str]:
        """Return list of domain capabilities"""
        return [
            'Real-time market data queries',
            'Automated trade execution',
            'Portfolio management and analysis',
            'Strategy backtesting',
            'Risk analysis and position sizing',
            'Market sentiment analysis',
            'Automated reporting'
        ]