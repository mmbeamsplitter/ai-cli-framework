#!/usr/bin/env python3
"""
AI-CLI Framework - Main CLI Entry Point
"""

import argparse
import sys
from pathlib import Path
from core.ai_engine import AIEngine
from core.context_manager import ContextManager
from core.command_parser import CommandParser
from core.workflow_engine import WorkflowEngine
from utils.config import Config
from utils.logger import Logger


class AICLI:
    """Main AI-CLI application"""
    
    def __init__(self, config_path: str = None):
        """Initialize AI-CLI"""
        self.config = Config(config_path)
        self.logger = Logger(self.config)
        self.ai_engine = AIEngine(self.config)
        self.context_manager = ContextManager(self.config)
        self.command_parser = CommandParser(self.config, self.ai_engine)
        self.workflow_engine = WorkflowEngine(self.config, self.ai_engine)
        
        # Load enabled domains
        self.domains = {}
        self._load_domains()
    
    def _load_domains(self):
        """Load enabled domain plugins"""
        from domains.healthcare.healthcare_domain import HealthcareDomain
        from domains.finance.finance_domain import FinanceDomain
        from domains.devops.devops_domain import DevOpsDomain
        
        domain_classes = {
            'healthcare': HealthcareDomain,
            'finance': FinanceDomain,
            'devops': DevOpsDomain
        }
        
        for domain_name, domain_class in domain_classes.items():
            if self.config.get(f'domains.{domain_name}.enabled', False):
                self.domains[domain_name] = domain_class(
                    self.config.get(f'domains.{domain_name}', {}),
                    self.ai_engine
                )
                self.logger.info(f"Loaded domain: {domain_name}")
    
    def process_natural_language(self, text: str, context: dict = None) -> dict:
        """
        Process natural language command
        
        Args:
            text: Natural language input
            context: Additional context
            
        Returns:
            dict: Parsed intent and generated commands
        """
        # Update context
        if context:
            self.context_manager.update(context)
        
        # Get current context
        current_context = self.context_manager.get_current_context()
        
        # Determine active domain
        active_domain = self._determine_domain(text, current_context)
        
        # Parse intent
        intent = self.command_parser.parse_intent(
            text,
            domain=active_domain,
            context=current_context
        )
        
        # Generate commands
        commands = self.command_parser.generate_commands(intent, domain=active_domain)
        
        return {
            'intent': intent,
            'commands': commands,
            'domain': active_domain,
            'context': current_context
        }
    
    def execute_commands(self, commands: list, dry_run: bool = False) -> list:
        """
        Execute generated commands
        
        Args:
            commands: List of commands to execute
            dry_run: If True, show but don't execute
            
        Returns:
            list: Execution results
        """
        results = []
        
        for i, cmd in enumerate(commands):
            self.logger.info(f"Command {i+1}/{len(commands)}: {cmd}")
            
            if dry_run:
                results.append({
                    'command': cmd,
                    'status': 'dry_run',
                    'output': 'Dry run - command not executed'
                })
            else:
                # Execute via domain-specific handler
                domain = cmd.get('domain')
                if domain in self.domains:
                    result = self.domains[domain].execute_command(cmd)
                    results.append(result)
                else:
                    # Generic execution
                    raise NotImplementedError(f"Domain {domain} not loaded")
        
        return results
    
    def suggest_commands(self, text: str, context: str = None) -> list:
        """
        Suggest commands based on partial input
        
        Args:
            text: Partial input
            context: Context hint
            
        Returns:
            list: Suggested commands
        """
        return self.command_parser.suggest(text, context)
    
    def run_workflow(self, workflow_name: str, params: dict) -> dict:
        """
        Run a predefined workflow
        
        Args:
            workflow_name: Name of workflow
            params: Workflow parameters
            
        Returns:
            dict: Workflow results
        """
        return self.workflow_engine.run(workflow_name, params)
    
    def _determine_domain(self, text: str, context: dict) -> str:
        """Determine which domain to use based on input"""
        # Simple keyword matching for demo
        text_lower = text.lower()
        
        healthcare_keywords = ['gene', 'protein', 'sequence', 'analysis', 'bioinformatics', 'medical']
        finance_keywords = ['trade', 'stock', 'price', 'portfolio', 'market', 'finance']
        devops_keywords = ['deploy', 'server', 'cloud', 'infrastructure', 'kubernetes', 'aws']
        
        if any(kw in text_lower for kw in healthcare_keywords):
            return 'healthcare'
        elif any(kw in text_lower for kw in finance_keywords):
            return 'finance'
        elif any(kw in text_lower for kw in devops_keywords):
            return 'devops'
        
        # Default to first enabled domain
        if self.domains:
            return list(self.domains.keys())[0]
        
        return None


def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='AI-CLI: AI-Powered Command-Line Interface Framework',
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        'command',
        nargs='*',
        help='Natural language command or workflow'
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Show commands without executing'
    )
    parser.add_argument(
        '--suggest',
        action='store_true',
        help='Suggest commands based on input'
    )
    parser.add_argument(
        '--domain',
        type=str,
        help='Force specific domain'
    )
    parser.add_argument(
        '--config',
        type=str,
        default='config.yaml',
        help='Config file path'
    )
    parser.add_argument(
        '--init',
        action='store_true',
        help='Initialize AI-CLI framework'
    )
    
    args = parser.parse_args()
    
    # Initialize mode
    if args.init:
        initialize_framework()
        return 0
    
    # Create CLI instance
    cli = AICLI(args.config)
    
    # Process input
    if not args.command:
        # Interactive mode
        run_interactive(cli)
    else:
        # Single command
        text = ' '.join(args.command)
        
        if args.suggest:
            suggestions = cli.suggest_commands(text)
            for i, suggestion in enumerate(suggestions, 1):
                print(f"{i}. {suggestion}")
        else:
            result = cli.process_natural_language(text)
            
            print(f"\n📋 Intent: {result['intent']}")
            print(f"🧠 Domain: {result['domain']}")
            print(f"\n💡 Commands to execute:")
            for i, cmd in enumerate(result['commands'], 1):
                print(f"  {i}. {cmd.get('description', cmd)}")
            
            if not args.dry_run:
                confirmation = input("\nExecute commands? [y/N] ")
                if confirmation.lower() == 'y':
                    results = cli.execute_commands(result['commands'])
                    print("\n✅ Execution Results:")
                    for i, res in enumerate(results, 1):
                        print(f"  {i}. {res}")
    
    return 0


def run_interactive(cli: AICLI):
    """Run in interactive mode"""
    import readline
    
    print("🤖 AI-CLI Framework - Interactive Mode")
    print("Type 'exit' or 'quit' to exit\n")
    
    while True:
        try:
            user_input = input("ai-cli> ").strip()
            
            if user_input.lower() in ['exit', 'quit']:
                print("Goodbye! 👋")
                break
            
            if not user_input:
                continue
            
            result = cli.process_natural_language(user_input)
            
            print(f"\n📋 Intent: {result['intent']}")
            print(f"🧠 Domain: {result['domain']}")
            print(f"\n💡 Suggested commands:")
            for i, cmd in enumerate(result['commands'][:3], 1):
                print(f"  {i}. {cmd.get('description', cmd)}")
            
            print()
            
        except KeyboardInterrupt:
            print("\nUse 'exit' or 'quit' to exit")
        except Exception as e:
            print(f"Error: {e}")


def initialize_framework():
    """Initialize the framework"""
    print("🚀 Initializing AI-CLI Framework...")
    
    # Create default config
    config_template = """
ai_provider: anthropic
model: claude-3-5-sonnet-20241022
api_key_env: ANTHROPIC_API_KEY

domains:
  healthcare:
    enabled: true
    database_urls:
      - https://api.ncbi.nlm.nih.gov
  finance:
    enabled: true
    data_sources:
      - alphavantage
  devops:
    enabled: true
    cloud_providers:
      - aws
      - gcp

safety:
  command_preview: true
  cost_limit_per_hour: 10.0
  require_confirmation: true

learning:
  enabled: true
  min_samples: 10
  update_interval: daily
"""
    
    config_path = Path('config.example.yaml')
    if not config_path.exists():
        config_path.write_text(config_template)
        print(f"✓ Created config.example.yaml")
    
    print("✓ Framework initialized!")
    print("\nNext steps:")
    print("  1. Copy config.example.yaml to config.yaml")
    print("  2. Edit config.yaml with your API keys")
    print("  3. Run: ai-cli 'Your command here'")


if __name__ == '__main__':
    sys.exit(main())