import http.server,gzip,os,sys
os.chdir(sys.argv[1]);C={}
class H(http.server.SimpleHTTPRequestHandler):
    protocol_version='HTTP/1.1'
    def log_message(s,*a):pass
    def do_GET(s):
        p=s.translate_path(s.path)
        if not os.path.isfile(p): s.send_response(404);s.send_header('Content-Length','0');s.end_headers();return
        k=(p,os.path.getmtime(p));b=C.get(k)
        z=p.endswith(('.html','.json','.js'))
        if b is None: b=open(p,'rb').read(); b=gzip.compress(b,6) if z else b; C[k]=b
        s.send_response(200);s.send_header('Content-Type',s.guess_type(p));s.send_header('Content-Length',str(len(b)));s.send_header('Cache-Control','no-cache')
        if z:s.send_header('Content-Encoding','gzip')
        s.end_headers();s.wfile.write(b)
http.server.ThreadingHTTPServer(('',int(sys.argv[2])),H).serve_forever()
