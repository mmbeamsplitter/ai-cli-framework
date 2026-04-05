#!/usr/bin/env python3
"""
Command Parser - Natural Language to Command Translation
"""

from typing import Dict, List, Optional
from core.ai_engine import AIEngine
from utils.config import Config


class CommandParser:
    """Parse natural language into executable commands"""
    
    def __init__(self, config: Config, ai_engine: AIEngine):
        """Initialize command parser"""
        self.config = config
        self.ai_engine = ai_engine
        self.domain_parsers = {}
    
    def parse_intent(self, text: str, domain: str = None, context: dict = None) -> Dict:
        """
        Parse user intent from natural language
        
        Args:
            text: Natural language input
            domain: Active domain
            context: Context information
            
        Returns:
            dict: Parsed intent with metadata
        """
        # Build parsing prompt
        prompt = f"""
Parse the following user command into a structured intent:

User command: "{text}"
Context: {context}
Domain: {domain}

Extract:
1. Primary action (what user wants to do)
2. Target (what the action applies to)
3. Parameters (any specific values or options)
4. Confidence score (0-1)

Return as JSON format.
"""
        
        response = self.ai_engine.generate(prompt)
        
        # For demo, return mock parsed intent
        return {
            'action': self._extract_action(text),
            'target': self._extract_target(text),
            'parameters': self._extract_parameters(text),
            'confidence': 0.85,
            'raw_text': text
        }
    
    def generate_commands(self, intent: Dict, domain: str = None) -> List[Dict]:
        """
        Generate executable commands from intent
        
        Args:
            intent: Parsed intent
            domain: Active domain
            
        Returns:
            list: Generated commands
        """
        # Build generation prompt
        prompt = f"""
Generate executable commands for this intent:

Intent: {intent}
Domain: {domain}

Generate step-by-step commands that accomplish the user's goal.
Focus on best practices and safety.
"""
        
        response = self.ai_engine.generate(prompt)
        
        # For demo, return mock commands
        commands = self._mock_generate_commands(intent, domain)
        
        return commands
    
    def suggest(self, text: str, context: str = None) -> List[str]:
        """
        Suggest commands based on partial input
        
        Args:
            text: Partial user input
            context: Context hint
            
        Returns:
            list: Suggested commands
        """
        # Simple keyword-based suggestions for demo
        suggestions = []
        text_lower = text.lower()
        
        if 'deploy' in text_lower:
            suggestions.extend([
                "deploy to production environment",
                "deploy to staging environment",
                "deploy with blue-green strategy"
            ])
        elif 'backup' in text_lower:
            suggestions.extend([
                "backup production database",
                "backup user data and configurations",
                "create full system backup"
            ])
        elif 'check' in text_lower:
            suggestions.extend([
                "check server status and health",
                "check database connection",
                "check application logs for errors"
            ])
        
        return suggestions[:5]
    
    def _extract_action(self, text: str) -> str:
        """Extract primary action from text"""
        action_keywords = {
            'deploy': 'deploy',
            'query': 'query', 
            'analyze': 'analyze',
            'check': 'check',
            'run': 'run',
            'execute': 'execute',
            'create': 'create',
            'delete': 'delete',
            'update': 'update'
        }
        
        text_lower = text.lower()
        for keyword, action in action_keywords.items():
            if keyword in text_lower:
                return action
        
        return 'unknown'
    
    def _extract_target(self, text: str) -> str:
        """Extract target from text"""
        # Simple extraction for demo
        if 'database' in text.lower():
            return 'database'
        elif 'server' in text.lower():
            return 'server'
        elif 'stock' in text.lower():
            return 'stock_data'
        elif 'gene' in text.lower():
            return 'gene_data'
        
        return 'unknown'
    
    def _extract_parameters(self, text: str) -> Dict:
        """Extract parameters from text"""
        params = {}
        
        # Extract simple key-value patterns
        if 'production' in text.lower():
            params['environment'] = 'production'
        if 'staging' in text.lower():
            params['environment'] = 'staging'
        
        return params
    
    def _mock_generate_commands(self, intent: Dict, domain: str = None) -> List[Dict]:
        """Mock command generation for demo"""
        action = intent.get('action', 'unknown')
        target = intent.get('target', 'unknown')
        
        commands = []
        
        if domain == 'healthcare':
            if action == 'analyze':
                commands.append({
                    'command': 'bioinf analyze --target=genes --method=rnaseq',
                    'description': 'Run RNA-seq gene expression analysis',
                    'domain': 'healthcare'
                })
                commands.append({
                    'command': 'bioinf report --format=pdf --output=analysis_report.pdf',
                    'description': 'Generate analysis report',
                    'domain': 'healthcare'
                })
            elif action == 'query':
                commands.append({
                    'command': 'ncbi query --type=gene --taxon=human --gene=BRCA1',
                    'description': 'Query NCBI gene database',
                    'domain': 'healthcare'
                })
        
        elif domain == 'finance':
            if action == 'query':
                commands.append({
                    'command': 'market get-price --symbol=AAPL --interval=realtime',
                    'description': 'Fetch current AAPL stock price',
                    'domain': 'finance'
                })
            elif action == 'execute':
                commands.append({
                    'command': 'trade strategy --name=momentum --sector=tech',
                    'description': 'Execute momentum trading strategy on tech sector',
                    'domain': 'finance'
                })
        
        elif domain == 'devops':
            if action == 'deploy':
                commands.append({
                    'command': 'docker build -t app:latest .',
                    'description': 'Build Docker image',
                    'domain': 'devops'
                })
                commands.append({
                    'command': 'kubectl apply -f k8s/deployment.yaml',
                    'description': 'Deploy to Kubernetes',
                    'domain': 'devops'
                })
                commands.append({
                    'command': 'kubectl rollout status deployment/app',
                    'description': 'Verify deployment status',
                    'domain': 'devops'
                })
            elif action == 'check':
                commands.append({
                    'command': 'kubectl get nodes -o wide',
                    'description': 'Get cluster node status',
                    'domain': 'devops'
                })
                commands.append({
                    'command': 'kubectl top nodes',
                    'description': 'Get node resource usage',
                    'domain': 'devops'
                })
        
        return commands