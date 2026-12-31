"""Build the pinned upstream CLI locally. No credentials required."""
import hashlib,json,os,subprocess,shutil,tarfile,tempfile,urllib.request
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ENGINE=ROOT/'.engine'
REV='c2856c45a23456cce6ed61591aa67625d52704ae'
def patch(p):
    raw=p.read_bytes()
    if hashlib.sha256(raw).hexdigest()!='be68175e46d1d9474e238e993ac149af47e0d7fc8290722608c7f9a4d49cfdf3':
        raise ValueError('Upstream data changed')
    data=json.loads(raw)
    for key,fields in [(11,dict(cap=65)),(73,dict(ad=[65,97,145])),(74,dict(armor=65,resist=65)),(78,dict(ad=[85,127,190]))]:
        data['units'][key].update(fields)
    p.write_text(json.dumps(data))
if __name__=='__main__':
    if not shutil.which('cargo'): raise SystemExit('请先安装 Rust stable / Cargo')
    with tempfile.TemporaryDirectory() as tmp:
        archive=Path(tmp)/'source.tgz'
        urllib.request.urlretrieve('https://api.github.com/repos/HayatoKanee/tft-s19-sim/tarball/'+REV,archive)
        with tarfile.open(archive) as t:
            t.extractall(tmp,filter='data')
        src=next(Path(tmp).glob('*/Cargo.toml')).parent
        patch(src/'src/client.data')
        from health_patch import apply
        apply(src)
        from timing_patch import apply as apply_timing
        apply_timing(src)
        subprocess.run(['cargo','build','--locked','--release','-p','s19sim'],cwd=src,check=True)
        ENGINE.mkdir(exist_ok=True)
        shutil.copytree(src/'viewer/portraits',ENGINE/'viewer/portraits',dirs_exist_ok=True)
        shutil.copy2(src/'viewer/NOTICE.md',ENGINE/'viewer/')
        for f in ['viewer/items.data','viewer/units.data','src/season/items.data','src/client.data','LICENSE','target/release/s19sim']:
            dest=ENGINE/f
            dest.parent.mkdir(exist_ok=True,parents=True)
            shutil.copy2(src/f,dest)
