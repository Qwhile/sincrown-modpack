"""Resolve stable NeoForge releases, verify bytes, and export an importable local pack."""
import argparse, hashlib, json, math, os, shutil, sys, time, zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen
from urllib.error import HTTPError
try:
    import tomllib
except ImportError:
    from pip._vendor import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
OVR = ROOT/'overrides'
MODS = OVR/'mods'
MAN = json.loads((ROOT/'manifests/mods.json').read_text('utf8'))
MC = MAN['minecraft']
API = 'https://api.modrinth.com/v2/'
QUERY = '?loaders=%5B%22neoforge%22%5D&game_versions=%5B%22'+MC+'%22%5D'
UA = f"SinCrown-Eclipse-Pack/{MAN['version']} (github.com/yemingchenxin/sincrown-modpack)"
LOCK = ROOT/'manifests/resolved.json'

def client_config(path):
    return path.relative_to(OVR).as_posix() in {
        'options.txt', 'config/sincrown-client.toml', 'kubejs/config/sincrown_keys.json'
    } or OVR/'kubejs/client_scripts' in path.parents or OVR/'kubejs/assets' in path.parents

def request(url, dest=None):
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers={'User-Agent':UA}),timeout=60) as r:
                if dest is None:
                    return json.load(r)
                with dest.open('wb') as out:
                    shutil.copyfileobj(r,out)
                return
        except OSError as ex:
            if attempt==2 or isinstance(ex,HTTPError) and ex.code in (403,404):
                raise
            time.sleep(2**attempt)

def digest(p,alg='sha512'):
    h=hashlib.new(alg)
    with p.open('rb') as f:
        for block in iter(lambda:f.read(1048576),b''): h.update(block)
    return h.hexdigest()

def put(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')

def resolve(spec):
    slug=spec['slug']
    url=API+'version/'+spec['pin'] if spec.get('pin') else API+'project/'+slug+'/version'+QUERY
    versions=request(url)
    if isinstance(versions,dict): versions=[versions]
    types=['release','beta'] if spec.get('opt_in_beta') or slug in MAN['dependency_beta_fallback'] else ['release']
    versions=[v for v in versions if v['version_type'] in types and MC in v['game_versions'] and 'neoforge' in v['loaders'] and v['version_number'].startswith(spec.get('version_prefix',''))]
    if not versions: raise ValueError('no compatible stable release')
    v=max(versions,key=lambda v:(v['version_type']=='release',v['date_published']))
    if v['version_type']!='release':print('BETA (no stable release)',slug,v['version_number'])
    files=[f for f in v['files'] if f['filename'].endswith('.jar') and not f['filename'].endswith(('-sources.jar','-dev.jar'))]
    f=max(files,key=lambda x:x['primary'])
    if urlsplit(f['url']).hostname!='cdn.modrinth.com' or urlsplit(f['url']).scheme!='https': raise ValueError('unexpected CDN')
    return dict(project=v['project_id'],version=v['id'],slug=slug,side=spec['side'],filename=f['filename'],url=f['url'],size=f['size'],sha1=f['hashes']['sha1'],sha512=f['hashes']['sha512'],deps=[dict(project=d['project_id'],pin=d['version_id']) for d in v['dependencies'] if d['dependency_type']=='required'])

def tree(specs):
    found={}; errors=[]
    pending={s['slug']:s for s in specs}
    with ThreadPoolExecutor(5) as pool:
        while pending:
            jobs=[(s,pool.submit(resolve,s)) for s in pending.values()]
            pending={}
            for s,job in jobs:
                try:
                    row=job.result(); found[row['project']]=row
                    print('OK',s['slug'],row['filename'],flush=True)
                except Exception as ex: errors.append(f"{s['slug']}: {ex}")
            for row in list(found.values()):
                for dep in row['deps']:
                    key=dep['project'] or dep['pin']
                    if not key: raise ValueError('unresolved dependency '+row['filename'])
                    if key in found or any(v['version']==key for v in found.values()): continue
                    if errors and any(e.startswith(key+':') for e in errors): continue
                    if key not in pending or row['side']=='both': pending[key]=dict(slug=key,pin=dep['pin'],side=row['side'])
    if errors: raise ValueError('Resolution failed: '+'; '.join(errors))
    # An indirectly shared library must also exist on the dedicated server.
    changed=True
    while changed:
        changed=False
        for row in found.values():
            for dep in row['deps']:
                child=found.get(dep['project'])
                if child and child['side']!='both' and child['side']!=row['side']:
                    child['side']='both';changed=True
    for row in found.values():
        for dep in row['deps']:
            if dep['pin'] and dep['project'] and found[dep['project']]['version']!=dep['pin']:
                raise ValueError('conflicting version pin: '+row['filename']+' -> '+dep['pin'])
    return list(found.values())

def download(row):
    name=row['filename']
    if Path(name).name!=name or ':' in name or not name.endswith('.jar'): raise ValueError(name)
    target=MODS/name
    if target.exists():
        if digest(target)!=row['sha512']: raise ValueError('modified jar: '+name)
        return
    tmp=target.with_suffix('.jar.part')
    try:
        request(row.get('url_download') or row.get('maven') or row['url'],tmp)
        if digest(tmp)!=row['sha512'] or not zipfile.is_zipfile(tmp): raise ValueError('hash/zip error: '+name)
        tmp.replace(target)
        print('saved',name,flush=True)
    finally: tmp.unlink(missing_ok=True)

def ids(path):
    with zipfile.ZipFile(path) as z:
        if 'META-INF/neoforge.mods.toml' not in z.namelist():return set()
        return {m['modId'] for m in tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode('utf-8-sig'))['mods']}

def export(rows,local,bundle_over_mb=10.0):
    dist=ROOT/'dist';dist.mkdir(exist_ok=True)
    threshold=None if bundle_over_mb is None else bundle_over_mb*1024*1024
    cdn_rows=[];bundled_rows=[]
    for r in rows:
        size=(MODS/r['filename']).stat().st_size
        if size!=r['size']:raise ValueError('size mismatch: '+r['filename'])
        if threshold is not None and size>threshold:
            bundled_rows.append(r)
        else:
            cdn_rows.append(r)
    embedded=local|{MODS/r['filename'] for r in bundled_rows}
    cdn_paths={MODS/r['filename'] for r in cdn_rows}
    if len(embedded)+len(cdn_paths)!=len(local)+len(rows) or embedded & cdn_paths:
        raise ValueError('duplicate or overlapping JAR paths')
    index=dict(formatVersion=1,game='minecraft',versionId=MAN['version'],name=MAN['name'],dependencies={'minecraft':MC,'neoforge':MAN['neoforge']},files=[])
    for r in sorted(cdn_rows,key=lambda a:a['filename']):
        index['files'].append(dict(path='mods/'+r['filename'],hashes={k:r[k] for k in ('sha1','sha512')},fileSize=r['size'],downloads=[r['url']],env={k:'required' if r['side'] in ('both',k) else 'unsupported' for k in ('client','server')}))
    idx=ROOT/'modrinth.index.json';put(idx,index)
    base='SinCrown-Eclipse-Pack-'+MAN['version']
    out=dist/(base+'.mrpack')
    with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
        z.write(idx,idx.name)
        for path in sorted(OVR.rglob('*')):
            if not path.is_file() or path in cdn_paths:continue
            jar=path.suffix.lower()=='.jar'
            if jar and MODS in path.parents and path not in embedded:
                raise ValueError('unmanaged JAR: '+str(path))
            z.write(path,path.relative_to(ROOT).as_posix(),compress_type=zipfile.ZIP_STORED if jar else zipfile.ZIP_DEFLATED)
    print(f'{len(cdn_rows)} CDN downloads; overrides/mods/: {len(embedded)} JARs ({len(bundled_rows)} Modrinth + {len(local)} local/CF/FTB)')
    for r in sorted(bundled_rows,key=lambda r:r['size'],reverse=True):
        print(f"  BUNDLED {r['filename']} ({r['size']/1024**2:.2f} MiB)")
    print('EXPORTED',out,f'({out.stat().st_size/1024**2:.2f} MiB, {out.stat().st_size} bytes)')
    server=dist/(base+'-server.zip')
    client_only={r['filename'] for r in rows if r['side']=='client'}
    with zipfile.ZipFile(server,'w',zipfile.ZIP_DEFLATED,compresslevel=1) as z:
        for path in sorted(OVR.rglob('*')):
            if path.is_file() and path.name not in client_only and not client_config(path):
                z.write(path,path.relative_to(OVR).as_posix())
    print('SERVER',server,f'({server.stat().st_size/1024**2:.2f} MiB, {server.stat().st_size} bytes)')

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dry-run',action='store_true',help='plan only; no network or writes unless --online')
    p.add_argument('--online',action='store_true',help='also resolve all API metadata in dry-run')
    p.add_argument('--export-mrpack',action='store_true')
    mode=p.add_mutually_exclusive_group()
    mode.add_argument('--bundle-over-mb',type=float,default=10.0,metavar='FLOAT',
                      help='embed Modrinth JARs strictly larger than this size in MiB (default: 10; 0: all)')
    mode.add_argument('--cdn-only',action='store_true',help='download all Modrinth JARs via the index')
    p.add_argument('--with-beta',action='store_true',help='allow Sound Physics pre-release')
    p.add_argument('--locked',action='store_true',help='reuse verified resolution')
    p.add_argument('--require-twilight',action='store_true')
    a=p.parse_args()
    if not math.isfinite(a.bundle_over_mb) or a.bundle_over_mb<0:
        p.error('--bundle-over-mb must be a finite non-negative number')
    if a.dry_run and a.export_mrpack:p.error('dry-run cannot write archives')
    specs=[m for ms in MAN['groups'].values() for m in ms]
    if len({m['mod_id'] for m in specs})!=len(specs):raise ValueError('duplicate mod ID')
    targets=[];maven=[];local=set()
    for m in specs:
        if m['source']=='local':
            j=MODS/m['filename']
            if digest(j,'sha256')!=m['sha256']:raise ValueError(j)
            local.add(j)
        elif m.get('maven'):
            print('FTB',m['filename']);maven.append(m);local.add(MODS/m['filename'])
        elif m['source']=='curseforge':
            jars=[j for j in MODS.glob('*.jar') if m['mod_id'] in j.name.lower() and m['mod_id'] in ids(j)]
            if len(jars)>1:raise ValueError('duplicate '+m['mod_id'])
            if jars:
                if jars[0].name!=m['filename']:raise ValueError('expected '+m['filename'])
                if digest(jars[0],'sha256')!=m['sha256']:raise ValueError('modified jar: '+m['filename'])
                local.add(jars[0])
            else:
                print('MANUAL',m['slug'],m['url'],'-> overrides/mods/')
                if m['required'] or a.require_twilight:raise ValueError('missing '+m['slug'])
        elif m.get('opt_in_beta') and not a.with_beta:print('SKIP beta only:',m['slug'])
        else:targets.append(m)
    print('PLAN',len(specs),'mods;',len(targets),'Modrinth roots;',len(maven),'FTB Maven; Minecraft',MC,'NeoForge',MAN['neoforge'])
    if a.dry_run and not a.online and not a.locked:
        for s in targets:print(s['slug'],s['side'])
        return
    if a.locked:
        lock=json.loads(LOCK.read_text('utf8'))
        if lock['manifest']!=digest(ROOT/'manifests/mods.json') or lock['beta']!=a.with_beta:raise ValueError('manifest/profile changed, resolve again')
        rows=lock['rows']
    else:rows=tree(targets)
    print('RESOLVED',len(rows),'including required dependencies')
    if a.dry_run:return
    MODS.mkdir(exist_ok=True)
    with ThreadPoolExecutor(5) as pool:list(pool.map(download,maven+rows))
    managed=local|{MODS/r['filename'] for r in rows}
    extra=set(MODS.glob('*.jar'))-managed
    if extra:raise ValueError('move stale/unmanaged jars outside mods first: '+str([i.name for i in extra]))
    if not a.locked:put(LOCK,dict(manifest=digest(ROOT/'manifests/mods.json'),beta=a.with_beta,rows=rows))
    if a.export_mrpack:export(rows,local,None if a.cdn_only else a.bundle_over_mb)

if __name__=='__main__':
    try:main()
    except Exception as exc:sys.exit('ERROR: '+str(exc))
