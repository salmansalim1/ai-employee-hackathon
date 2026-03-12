# linkedin_auth.py — One-time LinkedIn authentication
import os, requests
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs, urlencode
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

CLIENT_ID = os.getenv('LINKEDIN_CLIENT_ID')
CLIENT_SECRET = os.getenv('LINKEDIN_CLIENT_SECRET')
REDIRECT_URI = os.getenv('LINKEDIN_REDIRECT_URI')
SCOPES = 'openid profile w_member_social'

auth_code = None

class CallbackHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        global auth_code
        params = parse_qs(urlparse(self.path).query)
        if 'code' in params:
            auth_code = params['code'][0]
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b'<h1>Authentication successful! You can close this tab.</h1>')
        else:
            self.send_response(400)
            self.end_headers()
    def log_message(self, format, *args):
        pass

def get_auth_url():
    params = {
        'response_type': 'code',
        'client_id': CLIENT_ID,
        'redirect_uri': REDIRECT_URI,
        'scope': SCOPES,
        'state': 'ai_employee_123'
    }
    return f'https://www.linkedin.com/oauth/v2/authorization?{urlencode(params)}'

def get_access_token(code):
    resp = requests.post('https://www.linkedin.com/oauth/v2/accessToken', data={
        'grant_type': 'authorization_code',
        'code': code,
        'redirect_uri': REDIRECT_URI,
        'client_id': CLIENT_ID,
        'client_secret': CLIENT_SECRET,
    })
    return resp.json()

if __name__ == '__main__':
    auth_url = get_auth_url()
    print(f'\n=== OPEN THIS URL IN YOUR WINDOWS BROWSER ===\n{auth_url}\n')
    print('Waiting for authentication on 0.0.0.0:8080...')
    server = HTTPServer(('0.0.0.0', 8080), CallbackHandler)
    server.handle_request()
    if auth_code:
        token_data = get_access_token(auth_code)
        if 'access_token' in token_data:
            Path('linkedin_token.txt').write_text(token_data['access_token'])
            print(f'\n✅ LinkedIn authentication successful! Token saved.')
        else:
            print(f'\n❌ Error: {token_data}')
    else:
        print('\n❌ No auth code received')
