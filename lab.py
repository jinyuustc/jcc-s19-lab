import json,subprocess,tempfile,webbrowser,os
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from setup import ROOT,ENGINE
HOST='127.0.0.1:8919'
exe=next((ENGINE/'target'/m/'s19sim' for m in ['release','debug'] if (ENGINE/'target'/m/'s19sim').exists()),None)
if not exe: raise SystemExit('请先执行 python3 setup.py')
def read(p):return json.loads((ENGINE/p).read_bytes())
labels=read('viewer/items.data')
items={x['gear']:labels[x['id']-1][1] for x in read('src/season/items.data') if x.get('gear')}
units=[[n[1],u['cost']] for n,u in zip(read('viewer/units.data'),read('src/client.data')['units'],strict=True)]
augments=json.loads((ROOT/'augments.data').read_bytes())
def simulate(d):
    doc=json.loads((ROOT/'example.json').read_bytes())
    b=doc['openings'][0]
    b['gear']=[]
    b['round']=d.get('round','4-1')
    b['augments']=[]
    for team in ('left','right'):
        tags=d.get(team+'_augments',[])
        if not isinstance(tags,list) or len(tags)>3 or any(t not in augments for t in tags):
            raise ValueError('强化符文不受支持')
        b['augments'].append([augments[t][0]+' ('+t+')' for t in tags])
        b[team+'_augments']=[t for t in tags if augments[t][1] not in ('economy','gift')]
        if d.get(team+'_mix') is not None:
            b[team+'_history']={'mix':d[team+'_mix']}
    for side in ['left','right']:
        b[side]=[]
        for c,(k,s,g) in d[side].items():
            assert 0<=int(c)<28 and type(k)==int and 0<=k<len(units) and type(s)==int and 1<=s<=3
            assert isinstance(g,list) and len(g)<=3 and all(i in items for i in g)
            b[side].append([k,s,int(c)])
            b['gear'] += [dict(side=side,cell=int(c),item=i) for i in g]
        assert b[side]
    for field,side,key,gear in [('plate_tick','left',0,'stoneplate'),
                                ('book_tick','right',22,'morello'),
                                ('drink_tick','right',61,'bloodthirster')]:
        tick=d.get(field,0)
        if not tick: continue
        if type(tick)!=int or not 1<=tick<=120:raise ValueError('补装时间超出范围')
        for item in b['gear']:
            if item['side']==side and item['item']==gear and d[side][str(item['cell'])][0]==key:
                b['gear'].remove(item)
                b.setdefault('gear_events',[]).append(dict(item,tick=tick))
                break
    with tempfile.TemporaryDirectory() as td:
        p=Path(td)/'case.json'
        p.write_text(json.dumps(doc))
        r=subprocess.run([exe,'measure','calibrated',p],capture_output=True,timeout=12)
        if r.returncode: raise ValueError(r.stderr.decode()[:180])
        return json.loads(r.stdout)
class Handler(BaseHTTPRequestHandler):
    def send(self,data,kind='application/json',code=200):
        self.send_response(code)
        self.send_header('Content-Type',kind+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.headers.get('Host')!=HOST:return self.send_error(403)
        if self.path=='/augments':return self.send(json.dumps(augments).encode())
        if self.path=='/icons' :return self.send((ROOT/'icons.data').read_bytes())
        if self.path.startswith('/unit/') and self.path[6:].isdigit() and len(self.path)<10:
            f=ENGINE/'viewer/portraits'/(self.path[6:]+'.png')
            if f.is_file():return self.send(f.read_bytes(),'image/png')
        if self.path=='/':return self.send((ROOT/'index.html').read_bytes(),'text/html')
        if self.path=='/data':return self.send(json.dumps([units,items]).encode())
        self.send_error(404)
    def do_POST(self):
        if self.path!='/run' or self.headers.get('Host')!=HOST or self.headers.get('Origin')!='http://'+HOST:return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<16000:raise ValueError()
            result=simulate(json.loads(self.rfile.read(n)))
        except Exception as e:return self.send(json.dumps(str(e) or '请检查双方阵容').encode(),code=400)
        self.send(json.dumps(result).encode())
if __name__=='__main__':
    with ThreadingHTTPServer(('127.0.0.1',8919),Handler) as srv:
        if not os.getenv('NO_OPEN'):webbrowser.open('http://'+HOST)
        srv.serve_forever()
