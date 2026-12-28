"""Verify the complete QR/server protocol over two loopback ports without exposing a LAN listener."""
import http.client,threading,tempfile,json,base64,os,sys,socket,ipaddress
from pathlib import Path
from urllib.parse import urlsplit
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
def req(port,key='',op='home'):
    a=http.client.HTTPConnection('127.0.0.1',port,timeout=4)
    try:
        a.request('POST','/api/'+op,'{}',{'Origin':'http://127.0.0.1:'+str(port),'X-Key':key,'Content-Type':'application/json'})
        r=a.getresponse()
        return r.status,json.loads(r.read())
    finally:a.close()
with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
    os.environ['XINGJIAN_DATA']=tmp
    import start
    start.store.init()
    start.main=start.ThreadingHTTPServer(('127.0.0.1',0),start.Handler)
    start.PORT=port=start.main.server_address[1]
    threading.Thread(target=start.main.serve_forever,daemon=True).start()
    loop=ipaddress.ip_network('127.0.0.0/8')
    def pair():
        with patch.object(socket,'gethostbyname_ex',return_value=('test',[],['127.0.0.1'])),patch.object(ipaddress,'ip_network',return_value=loop):
            status,k=req(port,start.LOCAL,'pair')
            assert status==200 and b'<svg' in base64.b64decode(k['code'])
            parsed=urlsplit(k['url'])
            assert parsed.hostname=='127.0.0.1' and parsed.port==start.LAN.server_address[1]
            assert parsed.fragment
            return parsed.port,parsed.fragment
    try:
        mobile,token=pair()
        assert req(mobile)[0]==403
        assert req(mobile,start.LOCAL)[0]==403
        assert req(mobile,token)[1]['local']==False
        assert req(mobile,token,'backup')[0]==400
        same,token2=pair()
        assert same==mobile and token!=token2
        assert req(mobile,token)[0]==403
        assert req(mobile,token2)[0]==200
        assert req(port,start.LOCAL,'unpair')[0]==200 and start.LAN is None
        with socket.socket() as held:
            held.bind(('127.0.0.1',0));held.listen()
            busy=held.getsockname()[1]
            start.PORT=busy-1
            fallback,key=pair()
            assert fallback not in (port,busy)
            assert req(fallback,key)[1]['local']==False
            assert req(fallback,start.LOCAL)[0]==403
            assert req(port,start.LOCAL,'unpair')[0]==200 and start.LAN is None
        start.PORT=65535
        fallback,key=pair()
        assert req(fallback,key)[1]['local']==False
        start.EXPIRES=1
        assert req(fallback,key)[0]==403
        assert req(port,start.LOCAL,'unpair')[0]==200 and start.LAN is None
        print('PASS occupied and maximum port, loopback bind only, expiry')
        print('PASS QR, paired API, desktop-only gate, key rotation, revocation over loopback')
    finally:
        start.pairing(False);start.main.shutdown();start.main.server_close()

