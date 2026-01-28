"""
Orchestrator script for running MCP servers in the Personal AI Employee (Digital FTE) project.

This script provides a centralized way to run and manage different MCP server processes.
"""

import sys
import argparse
import logging
from pathlib import Path
import threading
import time
import json
from typing import Dict, Any, List

# Add the parent directory to the path so we can import MCP server modules
sys.path.append(str(Path(__file__).parent.parent))

from mcp_servers.email_mcp_server import EmailMCP
from mcp_servers.social_media_mcp_server import SocialMediaMCP


def run_email_mcp_server(smtp_server: str, smtp_port: int, email_address: str, password: str, use_tls: bool = True):
    """
    Run the email MCP server.

    Args:
        smtp_server: SMTP server address
        smtp_port: SMTP port
        email_address: Email address to send from
        password: Password or app token
        use_tls: Whether to use TLS encryption
    """
    email_mcp = EmailMCP(
        smtp_server=smtp_server,
        smtp_port=smtp_port,
        email_address=email_address,
        password=password,
        use_tls=use_tls
    )

    # Keep the server running
    try:
        while True:
            time.sleep(10)  # Placeholder - actual implementation would listen for actions
    except KeyboardInterrupt:
        print("\nEmail MCP server stopped by user.")
    except Exception as e:
        logging.error(f"Error in email MCP server: {e}")


def run_social_media_mcp_server(platforms_config: Dict[str, Dict[str, str]]):
    """
    Run the social media MCP server.

    Args:
        platforms_config: Configuration for social media platforms
    """
    social_media_mcp = SocialMediaMCP(platforms_config)

    # Keep the server running
    try:
        while True:
            time.sleep(10)  # Placeholder - actual implementation would listen for actions
    except KeyboardInterrupt:
        print("\nSocial media MCP server stopped by user.")
    except Exception as e:
        logging.error(f"Error in social media MCP server: {e}")


def run_mcp_servers(servers_config: List[Dict[str, Any]]):
    """
    Run multiple MCP servers simultaneously based on configuration.

    Args:
        servers_config: List of server configurations
    """
    threads = []

    for config in servers_config:
        server_type = config['type']

        if server_type == 'email':
            thread = threading.Thread(
                target=run_email_mcp_server,
                args=(
                    config['smtp_server'],
                    config['smtp_port'],
                    config['email_address'],
                    config['password'],
                    config.get('use_tls', True)
                )
            )
        elif server_type == 'social_media':
            thread = threading.Thread(
                target=run_social_media_mcp_server,
                args=(config['platforms_config'],)
            )
        else:
            print(f"Unknown MCP server type: {server_type}")
            continue

        thread.daemon = True
        threads.append(thread)
        thread.start()
        print(f"Started {server_type} MCP server in thread")

    # Keep the main thread alive
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\nMCP servers stopped by user.")


def main():
    parser = argparse.ArgumentParser(description='MCP Server Orchestrator for AI Employee')
    parser.add_argument(
        '--server-type',
        type=str,
        required=False,  # Made optional to support multi-server
        choices=['email', 'social_media'],
        help='Type of MCP server to run: email or social_media'
    )
    parser.add_argument(
        '--smtp-server',
        type=str,
        help='SMTP server address (for email MCP server)'
    )
    parser.add_argument(
        '--smtp-port',
        type=int,
        help='SMTP port (for email MCP server)'
    )
    parser.add_argument(
        '--email-address',
        type=str,
        help='Email address to send from (for email MCP server)'
    )
    parser.add_argument(
        '--password',
        type=str,
        help='Password or app token (for email MCP server)'
    )
    parser.add_argument(
        '--use-tls',
        action='store_true',
        help='Use TLS encryption (for email MCP server)'
    )
    parser.add_argument(
        '--config-file',
        type=str,
        help='Path to MCP server configuration file (JSON format)'
    )
    parser.add_argument(
        '--verbose',
        action='store_true',
        help='Enable verbose logging'
    )

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    # Check if multi-server configuration is provided
    if args.config_file:
        with open(args.config_file, 'r') as f:
            config = json.load(f)
        run_mcp_servers(config.get('servers', []))
    elif args.server_type == 'email':
        if not all([args.smtp_server, args.smtp_port, args.email_address, args.password]):
            print("Error: --smtp-server, --smtp-port, --email-address, and --password are required for email MCP server")
            sys.exit(1)

        run_email_mcp_server(
            smtp_server=args.smtp_server,
            smtp_port=args.smtp_port,
            email_address=args.email_address,
            password=args.password,
            use_tls=args.use_tls or True
        )
    elif args.server_type == 'social_media':
        if not args.config_file:
            print("Error: --config-file is required for social media MCP server")
            sys.exit(1)

        # Load platforms configuration from the config file
        with open(args.config_file, 'r') as f:
            config = json.load(f)
            platforms_config = config.get('social_media', {}).get('platforms_config', {})

        run_social_media_mcp_server(platforms_config)
    else:
        # If no specific server type is specified, show help
        parser.print_help()


if __name__ == "__main__":
    main()