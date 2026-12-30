"""Shared storage without an account: every node serves its files by sha256, and its address is its on-chain axon.
Content is checked against the hash, so it does not matter who sent it."""
import hashlib, http.client, http.server, ipaddress, os, pathlib, re, threading, time
CAP = 4 << 20
SHA = re.compile(r'[0-9a-f]{64}')

class Store:
    def __init__(self, folder): self.dir = pathlib.Path(folder); self.dir.mkdir(parents=True, exist_ok=True)
    def put(self, b: bytes) -> str:
        sha = hashlib.sha256(b).hexdigest(); tmp = self.dir/f'{sha}.{threading.get_ident()}.tmp'
        tmp.write_bytes(b); os.replace(tmp, self.dir/sha); return sha
    def get(self, sha: str):
        if not SHA.fullmatch(sha) or not (self.dir/sha).exists(): return None
        b = (self.dir/sha).read_bytes(); return b if hashlib.sha256(b).hexdigest() == sha else None

def serve(store: Store, port: int, host='0.0.0.0'):
    class H(http.server.BaseHTTPRequestHandler):
        timeout = 10
        def do_GET(self):
            b = store.get(self.path[1:])
            self.send_response(200 if b else 404); self.send_header('Content-Length', str(len(b or b''))); self.end_headers(); self.wfile.write(b or b'')
        def log_message(self, *a): pass
    s = http.server.ThreadingHTTPServer((host, port), H); s.daemon_threads = True
    threading.Thread(target=s.serve_forever, daemon=True).start(); return s

def download(ip: str, port: int, sha: str, cap=CAP, seconds=15, local=''):
    """The address comes from a stranger: public addresses only (and `local`, our own machine), no redirects, limited size and total time."""
    if not SHA.fullmatch(sha) or not (ip == local or ipaddress.ip_address(ip).is_global): return None
    end = time.monotonic() + seconds; c = http.client.HTTPConnection(ip, port, timeout=5)
    # closing the socket ends any read in progress, also one fed a byte at a time
    t = threading.Timer(seconds, lambda: c.sock and c.sock.shutdown(2)); t.daemon = True; t.start()
    try:
        c.request('GET', '/' + sha); r = c.getresponse(); out = b''
        if r.status != 200: return None
        while len(out) <= cap and time.monotonic() < end and (b := r.read1(65536)): out += b
        return out if len(out) <= cap and hashlib.sha256(out).hexdigest() == sha else None
    except (OSError, http.client.HTTPException): return None
    finally: t.cancel(); c.close()
