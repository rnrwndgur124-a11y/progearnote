"""쿠팡 파트너스 공식 API (키는 GitHub 비밀 COUPANG_ACCESS_KEY / COUPANG_SECRET_KEY에서만 읽는다. 키 값은 절대 출력하지 않는다)."""
import os, hmac, hashlib, json, time, urllib.request, urllib.parse, sys
HOST = 'https://api-gateway.coupang.com'
BASE = '/v2/providers/affiliate_open_api/apis/openapi/v1'
AK = os.environ.get('COUPANG_ACCESS_KEY', ''); SK = os.environ.get('COUPANG_SECRET_KEY', '')

def _auth(method, path, query=''):
    dt = time.strftime('%y%m%dT%H%M%SZ', time.gmtime())
    sig = hmac.new(SK.encode(), (dt + method + path + query).encode(), hashlib.sha256).hexdigest()
    return f'CEA algorithm=HmacSHA256, access-key={AK}, signed-date={dt}, signature={sig}'

def call(method, sub, params=None, body=None):
    path = BASE + sub; q = urllib.parse.urlencode(params or {})
    req = urllib.request.Request(HOST + path + ('?' + q if q else ''), method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={'Authorization': _auth(method, path, q), 'Content-Type': 'application/json;charset=UTF-8'})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())

def report(kind, start, end):
    return call('GET', f'/reports/{kind}', {'startDate': start, 'endDate': end})

if __name__ == '__main__':
    if not (AK and SK): print('키 없음'); sys.exit(1)
    s, e = sys.argv[1].replace('-', ''), sys.argv[2].replace('-', '')
    for k in ('clicks', 'orders', 'commission'):
        try:
            j = report(k, s, e); rows = j.get('data') or []
            if str(j.get('rCode')) != '0':
                print(k, 'rCode=', j.get('rCode'), str(j.get('rMessage'))[:150], '→ 60초 대기 후 재시도')
                time.sleep(60)
                j = report(k, s, e); rows = j.get('data') or []
            print(k, 'rCode=', j.get('rCode'), '행', len(rows))
            for r in rows[-20:]: print('  ', json.dumps(r, ensure_ascii=False))
        except Exception as ex:
            print(k, '오류', str(ex)[:200])
        time.sleep(5)
