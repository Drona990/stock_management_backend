import urllib.request, json, sys
url='http://localhost:8000/authentication/superuser/create/'
payload={'email':'official.dronatandi@gmail.com','password':'12345678'}
req=urllib.request.Request(url, data=json.dumps(payload).encode('utf-8'), headers={'Content-Type':'application/json'})
try:
    with urllib.request.urlopen(req, timeout=10) as r:
        print('STATUS', r.getcode())
        print(r.read().decode())
except Exception as e:
    print('ERROR', repr(e))
    try:
        import traceback
        traceback.print_exc()
    except Exception:
        pass
    sys.exit(1)
