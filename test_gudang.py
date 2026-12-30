"""Storage attacks. Run: python test_gudang.py"""
import hashlib, socket, tempfile, threading, time
from gudang import *
def raw_server(feed):
    s = socket.create_server(('127.0.0.1', 0))
    def go():
        k, _ = s.accept(); k.recv(4096)
        try: feed(k)
        except OSError: pass
        k.close()
    threading.Thread(target=go, daemon=True).start(); return s.getsockname()[1]
st = Store(tempfile.mkdtemp()); sha = st.put(b'codec'); srv = serve(st, 0, '127.0.0.1'); p = srv.server_address[1]
get = lambda port, h=sha, **k: download('127.0.0.1', port, h, local='127.0.0.1', **k)
assert get(p) == b'codec' and get(p, '0' * 64) is None and get(p, '../HEAD') is None
assert download('127.0.0.1', p, sha) is None and download('169.254.169.254', 80, sha) is None  # private addresses
assert download('127.0.0.1', p, sha, local='192.168.1.5') is None  # one allowed private address does not open the others
c = http.client.HTTPConnection('127.0.0.1', p); c.request('GET', '/../gudang.py'); assert c.getresponse().status == 404
assert get(raw_server(lambda k: k.sendall(b'HTTP/1.1 200 OK\r\nContent-Length: 5\r\n\r\nwrong'))) is None
assert get(raw_server(lambda k: k.sendall(b'HTTP/1.1 302 Found\r\nLocation: http://127.0.0.1:%d/%s\r\nContent-Length: 0\r\n\r\n' % (p, sha.encode())))) is None
assert get(raw_server(lambda k: [k.sendall(b'HTTP/1.1 200 OK\r\n\r\n')] + [k.sendall(b'x' * 65536) for _ in range(99)]), cap=1000) is None
def drip(k):
    for ch in b'HTTP/1.1 200 OK\r\n' + b'x' * 99: k.sendall(bytes([ch])); time.sleep(.2)
t = time.time(); assert get(raw_server(drip), seconds=2) is None and time.time() - t < 4
(st.dir/sha).write_bytes(b'damaged'); assert st.get(sha) is None
print('ok')
