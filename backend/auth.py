"""
Standalone script to generate token.json for Google Calendar API access.
Run this once manually before starting the backend server.
"""

from google_auth_oauthlib.flow import InstalledAppFlow
from dotenv import load_dotenv
import json
import os

load_dotenv()

SCOPES = ['https://www.googleapis.com/auth/calendar']


def main():
    credentials_path = os.getenv('GOOGLE_CREDENTIALS_PATH', './credentials.json')
    token_path = os.getenv('GOOGLE_TOKEN_PATH', './token.json')
    
    if not os.path.exists(credentials_path):
        print(f"Error: {credentials_path} not found.")
        print("Please download your Google OAuth credentials from Google Cloud Console.")
        return
    
    print("Starting Google OAuth flow...")
    print("A browser window will open. Please sign in with your Google account.")
    
    flow = InstalledAppFlow.from_client_secrets_file(credentials_path, SCOPES)
    creds = flow.run_local_server(port=8080)
    
    with open(token_path, 'w') as f:
        f.write(creds.to_json())
    
    print(f"\nSuccess! Token saved to {token_path}")
    print("You can now start the backend server.")


if __name__ == '__main__':
    main()