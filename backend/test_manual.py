import json
import uuid
import urllib.request
import urllib.parse
import urllib.error
import http.cookiejar

base = 'http://127.0.0.1:8001/api'

cookie_jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(cookie_jar))

def post(path, payload):
    request = urllib.request.Request(
        base + path,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type':'application/json'},
    )
    with opener.open(request) as response:
        return json.load(response)

profile = post('/profile/', {
    'name':'Synthetic Candidate',
    'email':'candidate@example.com',
    'skills':['Python','Machine Learning'],
    'projects':'Built a healthcare data project',
    'preferred_roles':['Software Intern'],
    'preferred_locations':['Bengaluru'],
})

boundary = uuid.uuid4().hex
from pathlib import Path
with open(Path(__file__).resolve().parent.parent / 'synthetic_resume.pdf', 'rb') as handle:
    pdf = handle.read()
body = (
    ('--'+boundary+'\r\n'
     'Content-Disposition: form-data; name="resume"; filename="synthetic_resume.pdf"\r\n'
     'Content-Type: application/pdf\r\n\r\n').encode('utf-8')
    + pdf
    + ('\r\n--'+boundary+'--\r\n').encode('utf-8')
)
request = urllib.request.Request(
    base + '/profile/parse-resume/',
    data=body,
    headers={'Content-Type':'multipart/form-data; boundary='+boundary},
)
with opener.open(request) as response:
    parsed = json.load(response)

outreach = post('/outreach/', {
    'founder_id':1,
    'subject':'Test outreach',
    'email_body':'Hello Founder',
    'status':'Draft',
    'match_score':75,
})

preview = post('/emails/test-send/', {
    'recipient':'test@example.com',
    'subject':'Test',
    'email_body':'Preview',
})

print(json.dumps({
    'profile': profile['name'],
    'pdf_name': parsed['extracted']['name'],
    'pdf_email': parsed['extracted']['email'],
    'outreach_status': outreach['status'],
    'test_send_status': preview['status'],
}, indent=2))
