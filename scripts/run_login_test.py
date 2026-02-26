import urllib.request, json, sys
url='http://localhost:8000/api/auth/login/'
payload={'login':'official.dronatandi','password':'12345678'}
req=urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type':'application/json'})
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        print('STATUS', r.getcode())
        print(r.read().decode())
except urllib.error.HTTPError as e:
    print('STATUS', e.code)
    try:
        print(e.read().decode())
    except Exception:
        pass
except Exception as e:
    print('ERROR', repr(e))
    sys.exit(1)
