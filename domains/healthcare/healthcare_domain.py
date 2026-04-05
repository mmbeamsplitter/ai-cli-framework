#!/usr/bin/env python3
"""
Healthcare Domain Plugin - Medical Research Command Automation
"""

from typing import Dict, List
from core.ai_engine import AIEngine


class HealthcareDomain:
    """Healthcare domain for medical research automation"""
    
    def __init__(self, config: Dict, ai_engine: AIEngine):
        """Initialize healthcare domain"""
        self.config = config
        self.ai_engine = ai_engine
        self.name = 'healthcare'
        
        # Database configurations
        self.database_urls = config.get('database_urls', [])
        
        # Domain-specific tools
        self.tools = {
            'ncbi': self._query_ncbi,
            'bioinf': self._run_bioinformatics,
            'report': self._generate_report
        }
    
    def parse_intent(self, text: str) -> Dict:
        """
        Parse healthcare-specific intent
        
        Args:
            text: Natural language input
            
        Returns:
            dict: Parsed intent
        """
        text_lower = text.lower()
        
        intent = {
            'domain': 'healthcare',
            'action': self._detect_action(text_lower),
            'target': self._detect_target(text_lower),
            'parameters': self._extract_parameters(text_lower)
        }
        
        return intent
    
    def execute_command(self, command: Dict) -> Dict:
        """
        Execute healthcare command
        
        Args:
            command: Command to execute
            
        Returns:
            dict: Execution result
        """
        cmd_string = command.get('command', '')
        
        # Parse command: tool_name --option=value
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
            'query': 'query',
            'analyze': 'analyze',
            'run': 'run',
            'search': 'search',
            'find': 'find',
            'export': 'export',
            'report': 'report'
        }
        
        for keyword, action in action_map.items():
            if keyword in text:
                return action
        
        return 'unknown'
    
    def _detect_target(self, text: str) -> str:
        """Detect target (gene, protein, etc.)"""
        if 'gene' in text:
            return 'gene'
        elif 'protein' in text:
            return 'protein'
        elif 'sequence' in text:
            return 'sequence'
        elif 'rnaseq' in text or 'rna-seq' in text:
            return 'rna_seq'
        elif 'variant' in text:
            return 'variant'
        
        return 'unknown'
    
    def _extract_parameters(self, text: str) -> Dict:
        """Extract domain-specific parameters"""
        params = {}
        
        if 'brca1' in text or 'brca' in text:
            params['gene'] = 'BRCA1'
        if 'human' in text:
            params['organism'] = 'human'
        if 'mouse' in text:
            params['organism'] = 'mouse'
        
        return params
    
    def _query_ncbi(self, command: Dict) -> str:
        """Query NCBI database"""
        # Mock implementation
        params = self._parse_command_params(command.get('command', ''))
        
        if 'gene' in params:
            return f"Queried NCBI for gene {params.get('gene')} in {params.get('taxon', 'human')}. Found 15 entries."
        else:
            return "Queried NCBI database successfully."
    
    def _run_bioinformatics(self, command: Dict) -> str:
        """Run bioinformatics analysis"""
        params = self._parse_command_params(command.get('command', ''))
        
        method = params.get('method', 'standard')
        target = params.get('target', 'data')
        
        return f"Ran {method} analysis on {target}. Results exported to output/."
    
    def _generate_report(self, command: Dict) -> str:
        """Generate analysis report"""
        params = self._parse_command_params(command.get('command', ''))
        
        format_type = params.get('format', 'pdf')
        output_file = params.get('output', 'report.pdf')
        
        return f"Generated {format_type} report: {output_file}"
    
    def _parse_command_params(self, command_str: str) -> Dict:
        """Parse parameters from command string"""
        params = {}
        
        # Simple --option=value parsing
        parts = command_str.split()
        for part in parts:
            if part.startswith('--'):
                if '=' in part:
                    key, value = part[2:].split('=', 1)
                    params[key] = value
        
        return params
    
    def validate_command(self, command: Dict) -> bool:
        """
        Validate command before execution
        
        Args:
            command: Command to validate
            
        Returns:
            bool: True if valid
        """
        cmd_string = command.get('command', '')
        tool_name = cmd_string.split()[0] if cmd_string else None
        
        return tool_name in self.tools
    
    def get_capabilities(self) -> List[str]:
        """Return list of domain capabilities"""
        return [
            'Query biological databases (NCBI, EMBL)',
            'Run bioinformatics analysis pipelines',
            'Gene and protein sequence analysis',
            'RNA-seq data processing',
            'Variant calling and annotation',
            'Automated report generation',
            'Data visualization'
        ]