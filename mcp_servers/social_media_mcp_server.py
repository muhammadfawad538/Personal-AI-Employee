"""
Social Media MCP server for the Personal AI Employee (Digital FTE) project.

This MCP server handles posting on social media platforms as part of the
perception → reasoning → action loop, executing actions based on completed Plan.md files.
"""

import logging
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import requests
import tweepy  # For Twitter/X
import facebook  # For Facebook
import asyncio
import aiohttp

# Add the parent directory to the path so we can import the base MCP server
import sys
sys.path.append(str(Path(__file__).parent.parent))

from mcp_servers.base_mcp_server import BaseMCP
from processors.audit_trail import audit_trail


class SocialMediaMCP(BaseMCP):
    """
    Social media MCP server implementation that posts to social media platforms.
    """

    def __init__(self, platforms_config: Dict[str, Dict[str, str]]):
        """
        Initialize the social media MCP server.

        Args:
            platforms_config: Dictionary with configuration for each social media platform
                             Example: {
                               'twitter': {'api_key': '...', 'api_secret': '...', 'access_token': '...', 'access_token_secret': '...'},
                               'facebook': {'page_id': '...', 'access_token': '...'},
                               'linkedin': {'access_token': '...'}
                             }
        """
        super().__init__(
            name="social_media",
            capabilities=["post_twitter", "post_facebook", "post_linkedin", "schedule_post"],
            credentials=platforms_config
        )

        self.platforms_config = platforms_config
        self.clients = {}

        # Initialize clients for each platform
        self._initialize_clients()

        self.logger.info(f"SocialMediaMCP initialized - ready to post on configured platforms")

    def _initialize_clients(self):
        """
        Initialize API clients for each configured social media platform.
        """
        # Initialize Twitter client if configured
        if 'twitter' in self.platforms_config:
            twitter_config = self.platforms_config['twitter']
            try:
                # Using tweepy for Twitter API v2
                bearer_token = twitter_config.get('bearer_token')
                if bearer_token:
                    self.clients['twitter'] = tweepy.Client(bearer_token=bearer_token)
                    self.logger.info("Twitter client initialized")
                else:
                    # Fallback to OAuth 1.0a
                    consumer_key = twitter_config['api_key']
                    consumer_secret = twitter_config['api_secret']
                    access_token = twitter_config['access_token']
                    access_token_secret = twitter_config['access_token_secret']

                    auth = tweepy.OAuthHandler(consumer_key, consumer_secret)
                    auth.set_access_token(access_token, access_token_secret)
                    self.clients['twitter'] = tweepy.API(auth)
                    self.logger.info("Twitter client initialized with OAuth 1.0a")
            except Exception as e:
                self.logger.error(f"Error initializing Twitter client: {e}")
                self.update_status('error')

        # Initialize Facebook client if configured
        if 'facebook' in self.platforms_config:
            facebook_config = self.platforms_config['facebook']
            try:
                page_id = facebook_config['page_id']
                access_token = facebook_config['access_token']

                # Store configuration for later use
                self.clients['facebook'] = {
                    'page_id': page_id,
                    'access_token': access_token
                }
                self.logger.info("Facebook client configured")
            except Exception as e:
                self.logger.error(f"Error configuring Facebook client: {e}")
                self.update_status('error')

        # Initialize LinkedIn client if configured
        if 'linkedin' in self.platforms_config:
            linkedin_config = self.platforms_config['linkedin']
            try:
                access_token = linkedin_config['access_token']
                self.clients['linkedin'] = {
                    'access_token': access_token
                }
                self.logger.info("LinkedIn client configured")
            except Exception as e:
                self.logger.error(f"Error configuring LinkedIn client: {e}")
                self.update_status('error')

    def execute_action(self, action_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a social media action based on the provided action data.

        Args:
            action_data: Dictionary containing social media action details
                Required keys: 'platform', 'content', 'target'
                Optional keys: 'media_attachments', 'scheduled_time', 'hashtags'

        Returns:
            Dictionary with action execution results
        """
        try:
            # Validate required fields
            required_fields = ['platform', 'content', 'target']
            missing_fields = [field for field in required_fields if field not in action_data]

            if missing_fields:
                raise ValueError(f"Missing required fields: {missing_fields}")

            platform = action_data['platform'].lower()
            content = action_data['content']
            target = action_data['target']

            # Execute action based on platform
            if platform == 'twitter':
                success = self._post_to_twitter(content, action_data.get('media_attachments'), action_data.get('hashtags'))
            elif platform == 'facebook':
                success = self._post_to_facebook(content, target, action_data.get('media_attachments'))
            elif platform == 'linkedin':
                success = self._post_to_linkedin(content, action_data.get('media_attachments'))
            else:
                raise ValueError(f"Unsupported platform: {platform}")

            if success:
                result = {
                    'success': True,
                    'message': f"Successfully posted to {platform}",
                    'timestamp': datetime.now().isoformat()
                }

                # Log successful action in audit trail
                audit_trail.log_action(
                    action_type=f"{platform}_post",
                    initiator="social_media_mcp_server",
                    result="success",
                    details=f"Posted to {platform} with content: {content[:100]}...",
                    approved_by=action_data.get('approved_by', 'automated')
                )

                # Update last action
                self.log_action_execution(f"{platform}_post", "success", f"Posted to {platform}")

            else:
                result = {
                    'success': False,
                    'message': f"Failed to post to {platform}",
                    'timestamp': datetime.now().isoformat()
                }

                # Log failed action in audit trail
                audit_trail.log_action(
                    action_type=f"{platform}_post",
                    initiator="social_media_mcp_server",
                    result="failure",
                    details=f"Failed to post to {platform} with content: {content[:100]}...",
                    approved_by=action_data.get('approved_by', 'automated')
                )

                # Update last action
                self.log_action_execution(f"{platform}_post", "failure", f"Failed to post to {platform}")

            return result

        except Exception as e:
            self.logger.error(f"Error executing social media action: {e}")

            # Log error in audit trail
            audit_trail.log_action(
                action_type="social_media_post",
                initiator="social_media_mcp_server",
                result="failure",
                details=f"Exception occurred while posting to social media: {str(e)}",
                approved_by=action_data.get('approved_by', 'automated')
            )

            return {
                'success': False,
                'message': f"Error posting to social media: {str(e)}",
                'timestamp': datetime.now().isoformat()
            }

    def _post_to_twitter(self, content: str, media_attachments: Optional[list] = None, hashtags: Optional[list] = None) -> bool:
        """
        Post content to Twitter/X.

        Args:
            content: Text content to post
            media_attachments: List of media file paths to attach
            hashtags: List of hashtags to include

        Returns:
            True if post was successful, False otherwise
        """
        try:
            if 'twitter' not in self.clients:
                self.logger.error("Twitter client not configured")
                return False

            # Add hashtags if provided
            if hashtags:
                hashtag_str = " ".join([f"#{tag.strip('#')}" for tag in hashtags])
                content = f"{content} {hashtag_str}"

            # Check content length (Twitter's limit is 280 characters)
            if len(content) > 280:
                self.logger.warning(f"Twitter content truncated from {len(content)} to 280 characters")
                content = content[:277] + "..."

            # Post tweet
            client = self.clients['twitter']

            # If using Twitter API v2 Client
            if hasattr(client, 'create_tweet'):
                response = client.create_tweet(text=content)
            # If using older API
            else:
                response = client.update_status(content)

            self.logger.info(f"Successfully posted to Twitter: {content[:50]}...")
            return True

        except Exception as e:
            self.logger.error(f"Error posting to Twitter: {e}")
            return False

    def _post_to_facebook(self, content: str, page_id: str, media_attachments: Optional[list] = None) -> bool:
        """
        Post content to Facebook.

        Args:
            content: Text content to post
            page_id: Facebook page ID to post to
            media_attachments: List of media file paths to attach

        Returns:
            True if post was successful, False otherwise
        """
        try:
            if 'facebook' not in self.clients:
                self.logger.error("Facebook client not configured")
                return False

            facebook_config = self.clients['facebook']

            # Use page access token if provided, otherwise use the main access token
            access_token = facebook_config.get('access_token')

            # Prepare the post data
            post_data = {
                'message': content,
                'access_token': access_token
            }

            # Make the API request to post to Facebook
            url = f"https://graph.facebook.com/v18.0/{page_id}/feed"
            response = requests.post(url, data=post_data)

            if response.status_code == 200:
                post_id = response.json().get('id')
                self.logger.info(f"Successfully posted to Facebook: {post_id}")
                return True
            else:
                self.logger.error(f"Failed to post to Facebook: {response.text}")
                return False

        except Exception as e:
            self.logger.error(f"Error posting to Facebook: {e}")
            return False

    def _post_to_linkedin(self, content: str, media_attachments: Optional[list] = None) -> bool:
        """
        Post content to LinkedIn.

        Args:
            content: Text content to post
            media_attachments: List of media file paths to attach

        Returns:
            True if post was successful, False otherwise
        """
        try:
            if 'linkedin' not in self.clients:
                self.logger.error("LinkedIn client not configured")
                return False

            access_token = self.clients['linkedin']['access_token']

            # Prepare the post data for LinkedIn
            post_data = {
                "author": f"urn:li:person:{self._get_current_user_urn(access_token)}",  # Would need to get actual user URN
                "lifecycleState": "PUBLISHED",
                "specificContent": {
                    "com.linkedin.ugc.ShareContent": {
                        "shareCommentary": {
                            "text": content
                        },
                        "shareMediaCategory": "NONE"
                    }
                },
                "visibility": {
                    "com.linkedin.ugc.MemberNetworkVisibility": "PUBLIC"
                }
            }

            # Make the API request to post to LinkedIn
            headers = {
                'Authorization': f'Bearer {access_token}',
                'Content-Type': 'application/json',
                'X-Restli-Protocol-Version': '2.0.0'
            }

            url = "https://api.linkedin.com/v2/ugcPosts"
            response = requests.post(url, json=post_data, headers=headers)

            if response.status_code == 201:
                post_id = response.json().get('id')
                self.logger.info(f"Successfully posted to LinkedIn")
                return True
            else:
                self.logger.error(f"Failed to post to LinkedIn: {response.text}")
                return False

        except Exception as e:
            self.logger.error(f"Error posting to LinkedIn: {e}")
            return False

    def _get_current_user_urn(self, access_token: str) -> str:
        """
        Helper method to get the current user's URN for LinkedIn.

        Args:
            access_token: LinkedIn access token

        Returns:
            User URN string
        """
        # This would typically make an API call to get the user's profile
        # For now, returning a placeholder - in a real implementation this would call LinkedIn's API
        return "ACoAABC_aBc1234567890"

    def post_to_platform(self, platform: str, content: str, target: str = None, hashtags: Optional[list] = None) -> Dict[str, Any]:
        """
        Convenience method to post to a specific platform.

        Args:
            platform: Target platform ('twitter', 'facebook', 'linkedin')
            content: Content to post
            target: Target identifier (e.g., page ID for Facebook)
            hashtags: List of hashtags to include (Twitter only)

        Returns:
            Dictionary with action execution results
        """
        action_data = {
            'platform': platform,
            'content': content,
            'target': target or '',
            'hashtags': hashtags
        }
        return self.execute_action(action_data)


def main():
    """Command line interface for testing the social media MCP server."""
    import argparse

    parser = argparse.ArgumentParser(description='Social Media MCP Server for AI Employee')
    parser.add_argument('--platform', required=True, help='Social media platform (twitter, facebook, linkedin)')
    parser.add_argument('--content', required=True, help='Content to post')
    parser.add_argument('--target', help='Target identifier (e.g., page ID for Facebook)')
    parser.add_argument('--hashtags', nargs='*', help='Hashtags to include (Twitter only)')
    parser.add_argument('--verbose', action='store_true', help='Enable verbose logging')

    args = parser.parse_args()

    # Set up logging
    log_level = logging.DEBUG if args.verbose else logging.INFO
    logging.basicConfig(
        level=log_level,
        format='%(asctime)s [%(levelname)s] %(name)s: %(message)s'
    )

    # Create social media MCP server (configuration would come from config file in real use)
    platforms_config = {}  # This would be loaded from a configuration file
    social_media_mcp = SocialMediaMCP(platforms_config)

    # Execute the social media action
    action_data = {
        'platform': args.platform,
        'content': args.content,
        'target': args.target or '',
        'hashtags': args.hashtags
    }

    result = social_media_mcp.execute_action(action_data)
    print(result['message'])


if __name__ == "__main__":
    main()