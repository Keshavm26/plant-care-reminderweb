import os
import sys
import re

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from app import create_app

app = create_app()
client = app.test_client()

res = client.get('/login')
print('GET /login status:', res.status_code)
csrf_match = re.search(r'name="csrf_token" value="([^"]+)"', res.text)
if not csrf_match:
    csrf_match = re.search(r'content="([^"]+)"\s+name="csrf-token"', res.text)
if not csrf_match:
    csrf_match = re.search(r'name="csrf-token"\s+content="([^"]+)"', res.text)

assert csrf_match, 'CSRF token not found'
csrf_token = csrf_match.group(1)

# Post login with CSRF token
res = client.post('/login', data={'email': 'demo@plantcare.com', 'password': 'password123', 'csrf_token': csrf_token}, follow_redirects=True)
print('POST /login status:', res.status_code)
assert b'Dashboard' in res.data, 'Dashboard not in response'

endpoints = [
    '/dashboard',
    '/plants',
    '/plants/add',
    '/watering',
    '/fertilizer',
    '/library',
    '/calendar',
    '/health',
    '/health/reports',
    '/smart-watering',
    '/growth',
    '/history',
    '/notifications',
    '/settings',
    '/profile'
]

for endpoint in endpoints:
    r = client.get(endpoint)
    print(f'GET {endpoint} status: {r.status_code}')
    assert r.status_code == 200, f'Failed on {endpoint}: {r.status_code}'

print('--- ALL 15 APPLICATION PAGES AND ROUTES RETURN 200 OK! ---')
