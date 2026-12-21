"""Read-only release checks. Run with Python 3.11+ or the project's Python 3.10 + pip."""
import hashlib, io, json, math, re, shutil, subprocess, sys, zipfile
from collections import Counter
from graphlib import TopologicalSorter
from pathlib import Path
sys.dont_write_bytecode=True
from fetch_mods import ROOT, OVR, MODS, MAN, LOCK, digest, tomllib, client_config
from audit_keys import audit

JAR=MODS/'sincrown-0.4.0.jar'
SOURCE=ROOT.parent/'sincrown/build/libs'/JAR.name
PACK=OVR/'config/paxi/datapacks/sincrown_eclipse_pack'
Q=OVR/'config/ftbquests/quests'
JS=OVR/'kubejs'

def check(ok,detail):
    if not ok: raise ValueError(str(detail))

def unique(pairs):
    obj=dict(pairs)
    check(len(obj)==len(pairs),'duplicate JSON/SNBT key')
    return obj

def loads(text):
    return json.loads(text,object_pairs_hook=unique,parse_constant=lambda k:check(False,k))

def read(p):return p.read_text(encoding='utf8')

def javap(*classes):
    return subprocess.check_output(['javap','-classpath',str(JAR),'-p','-c',*classes],encoding='utf8',errors='replace')

def configs():
    # Decode the builder's actual constant arguments, including integer vs double overloads.
    body=javap('com.sincrown.config.SinCrownConfig').split('static {};')[-1]
    limits={'server':{},'client':{}}
    for m in re.finditer(r'Field (SERVER|CLIENT)_BUILDER:(?:(?!Field \w+_BUILDER).)*?// String (\w+)\r?\n(.*?)// Method .*?\$Builder\.(define\w*):\(Ljava/lang/String;([^)]*)\)',body,re.S):
        side,key,args,method,signature=m.groups()
        if method=='defineInRange':
            kind={'DDD':float,'III':int}[signature]
            vs=re.findall(r'(?:[di]const_|sipush\s+|bipush\s+|// double )([0-9.]+)',args)
            check(len(vs)==3,(key,vs));default,lo,hi=map(kind,vs)
            rule=(kind,lo,hi)
        elif method=='defineEnum':rule=(str,None,None)
        else:check(signature=='Z',key);rule=(bool,None,None)
        check(key not in limits[side.lower()],('duplicate config',side,key))
        limits[side.lower()][key]=rule
    count=sum(map(len,limits.values()))
    check(count==len(re.findall(r'\$Builder\.define\w*:',body)) and all(limits.values()),
          'unsupported SinCrownConfig builder call')
    modes=set(re.findall(r'StatPanelMode (\w+);',javap('com.sincrown.config.SinCrownConfig$StatPanelMode')))
    for side,rules in limits.items():
        p=OVR/'config'/('sincrown-'+side+'.toml');vals=tomllib.loads(read(p))
        check(vals.keys()==rules.keys(),(side,'missing',rules.keys()-vals.keys(),'extra',vals.keys()-rules.keys()))
        for key,(typ,lo,hi) in rules.items():
            v=vals[key];check(type(v) is typ,key+' type')
            if lo is not None:check(math.isfinite(v) and lo<=v<=hi,(key,v,lo,hi))
            if typ is str:check(v in modes,(v,modes))
        if side=='server':
            check(p.read_bytes()==(OVR/'defaultconfigs'/p.name).read_bytes(),'server config drift')
            target=dict(bossHealthMultiplier=1.6,bossDamageMultiplier=1.25,bossHealthCap=8192,
                        envyEssenceScale=1.0,greedWealthScale=1.0,wrathPowerScale=1.0)
            check(target.items()<=vals.items(),'pack balance drift')
        else:check(vals.get('procFeedEnabled') is True,'proc feed disabled')
    print(f"PASS config: {len(limits['server'])} server + {len(limits['client'])} client keys, bytecode types/ranges/enum, defaultconfigs identical")

def quests():
    # Project SNBT uses a strict subset: plain field names, quoted strings, decimal numbers and arrays.
    files=list(Q.rglob('*.snbt'));tables={}
    for f in files:
        raw=re.sub(r'^(\s*)([a-z_]+):',r'\1"\2":',read(f),flags=re.M)
        tables[f]=loads(raw)
    lang=tables[Q/'lang/zh_cn.snbt'];allids=[];deps={};adv=set();chapters=0;items=set()
    for f,ch in tables.items():
        if f.parent.name!='chapters':continue
        chapters+=1;allids.append(ch['id']);check(ch['filename']==f.stem and lang['chapter.'+ch['id']+'.title'],f)
        for q in ch['quests']:
            k=q['id'];deps[k]=q.get('dependencies',[]);allids.append(k)
            check(q['tasks'] and lang['quest.'+k+'.title'] and lang['quest.'+k+'.quest_desc'],k)
            for task in q['tasks']:
                allids.append(task['id']);check(task['type'] in ('checkmark','advancement','item'),task)
                if task['type']=='advancement':adv.add(task['advancement'])
                if task['type']=='item':items.add(task['item']['id'])
            allids.extend(r['id'] for r in q.get('rewards',[]))
    check(chapters==5 and len(allids)==len(set(allids)),Counter(allids).most_common(2))
    check(all(re.fullmatch('[0-7][0-9A-F]{15}',k) and int(k,16)>0 for k in allids),'invalid ID')
    for k,ds in deps.items():check(set(ds)<=deps.keys(),(k,ds))
    list(TopologicalSorter(deps).static_order())
    check({'sincrown:'+s for s in 'faceless_mimic gilded_sovereign blood_furnace_behemoth two_crowns three_crowns tri_sin_resonance'.split()}<=adv,'missing milestone')
    for res in adv:
        ns,name=res.split(':');resource='data/'+ns+'/advancement/'+name+'.json'
        if ns=='sincrown_pack':check((PACK/resource).is_file(),res)
        elif ns=='cataclysm':
            for path in MODS.glob('*Cataclysm*.jar'):
                with zipfile.ZipFile(path) as z:check(resource in z.namelist(),res)
    print(f'PASS FTB: {len(files)} SNBT, {chapters} chapters, {len(deps)} quests, {len(allids)} unique IDs, {sum(map(len,deps.values()))} valid edges, DAG')
    return adv,items

def scripts(z):
    files=list(JS.rglob('*.js'));node=shutil.which('node');check(node,'Node.js required for --check')
    calls=set();events={'SinDimensionClearEvent','SinTierChangeEvent','SinResonanceEvent'}
    for f in files:
        subprocess.run([node,'--check',str(f)],check=True)
        raw=read(f);calls.update(re.findall(r'Java\.loadClass\([\'\"]([\w.$]+)',raw))
        check(not re.search(r'\.hurt\s*\(',raw),f)
    required={'com.sincrown.data.SinWorldData','com.sincrown.sin.SinType'}|{'com.sincrown.api.event.'+e for e in events}
    check(required<=calls,required-calls)
    for cls in calls|{'com.sincrown.api.event.SinPathChangeEvent'}:
        if cls.startswith('com.sincrown.'): check(cls.replace('.','/')+'.class' in z.namelist(),cls)
    for cls,methods in {'SinResonanceEvent':['getPlayers','isTrinity','getPhase'],'SinDimensionClearEvent':['getServer','getOldTier'],'SinTierChangeEvent':['getOldTier','getServer']}.items():
        buf=z.read('com/sincrown/api/event/'+cls+'.class');check(all(m.encode() in buf for m in methods),cls)
    print(f'PASS KubeJS: Node syntax {len(files)}, {len(required)} SinCrown classes and event methods, no recursive hurt')

def assets(z,adv,items):
    files=set(z.namelist());prefix='data/sincrown/'
    reg=b''.join(z.read('com/sincrown/'+s+'.class') for s in (
        'registry/ModBlocks','registry/EnvyItems','registry/GreedItems','registry/WrathItems',
        'rift/MirrorRift','treasury/SunkenTreasury','fissure/CinderFissure'))
    entities=b''.join(z.read('com/sincrown/'+s+'.class') for s in ('envy/MirrorMob','treasury/TreasuryMob','fissure/FissureMob'))
    def literal(name,code):
        encoded=name.encode();return b'\x01'+len(encoded).to_bytes(2,'big')+encoded in code
    tags=0;entries=0
    for path in (PACK/'data').rglob('tags/**/*.json'):
        obj=loads(read(path));rel=path.relative_to(PACK).as_posix()
        if rel.startswith(prefix):
            check(rel in files and obj['replace'] is False,rel);loads(z.read(rel));tags+=1
        for v in obj['values']+obj.get('remove',[]):
            token=v if type(v)==str else v['id'];ns=token.lstrip('#').split(':')[0]
            if ns not in ('minecraft','sincrown','sincrown_pack'):
                check(isinstance(v,dict) and v.get('required') is False,(path,v));entries+=1
    check(tags==8,'expected 8 SinCrown tags')
    refs=set();typed=set()
    for lang in ('zh_cn','en_us'):
        loads(z.read(f'assets/sincrown/patchouli_books/apocalypse_book/{lang}/entries/glossary.json'))
    for f in [*PACK.rglob('*'),*JS.rglob('*.js'),*Q.rglob('*.snbt')]:
        if not f.is_file(): continue
        for match in re.finditer(r'(#?)sincrown:([a-z0-9_/.-]+)',read(f)):
            tag,name=match.groups();ref='sincrown:'+name;refs.add(ref)
            if f.name=='sincrown_glossary.js':
                check(name in ('apocalypse_book','glossary'),ref)
                typed.add(('book',ref))
            elif tag:check(any(i.endswith('/'+name+'.json') and i.startswith(prefix+'tags/') for i in files),ref)
            elif 'entity_type' in f.parts:check(literal(name,entities),ref);typed.add(('entity',ref))
            elif (ref in adv and f.suffix=='.snbt' and 'advancement' in match.string[match.start()-25:match.start()]) or f.suffix=='.mcfunction':
                check(prefix+'advancement/'+name+'.json' in files,ref);typed.add(('adv',ref))
            else:
                check(literal(name,reg) and 'assets/sincrown/models/item/'+name+'.json' in files,(f,ref));typed.add(('item',ref))
    for name in adv:
        if name.startswith('sincrown:'):check(('adv',name) in typed,name)
    for name in items:check(('item',name) in typed,name)
    check(loads(read(PACK/'pack.mcmeta'))['pack']['pack_format']==48,'pack format')
    check(loads(read(OVR/'config/paxi/datapack_load_order.json'))=={'loadOrder':[PACK.name]},'Paxi order')
    sync=read(PACK/'data/sincrown_pack/function/sync_tier.mcfunction')
    check('execute store result score #tier sc_world run sincrown tier get' in sync and all(f'{op} pack_tier_{n}' in sync for n in (2,3,4) for op in ('add','remove')),'tier sync')
    print(f'PASS data: {tags} matching tag paths, {entries} optional third-party entries, pack 48, tier 2/3/4')
    print('PASS SinCrown references:',dict(Counter(k for k,v in typed)), 'unique IDs',len(refs))

def dependencies():
    mods=[m for ms in MAN['groups'].values() for m in ms]
    check(len(MAN['groups'])==6 and len({m['mod_id'] for m in mods})==len(mods),'manifest')
    for m in mods:
        check(m['side'] in ('both','client','server') and m['source'] in ('local','modrinth','curseforge') and type(m['required'])==bool and m['slug'] and m['purpose'],m)
    check(LOCK.is_file(),'missing resolution lock')
    lock=loads(read(LOCK));rows=lock['rows'];check(lock['manifest']==digest(ROOT/'manifests/mods.json'),'stale manifest')
    rows_by_path={'mods/'+r['filename']:r for r in rows}
    check(len(rows_by_path)==len(rows),'duplicate locked JAR path')
    jars=list(MODS.glob('*.jar'));available={'minecraft','neoforge'};required=set()
    local={'mods/'+m['filename']:m for m in mods if m['source'] in ('local','curseforge') or m.get('maven')}
    all_paths=rows_by_path.keys() | local.keys()
    check(not (rows_by_path.keys() & local.keys()) and len(all_paths)==56+int(lock['beta'])
          and all_paths=={'mods/'+j.name for j in jars},'local JAR set differs from release manifest')
    def collect(z):
        if 'META-INF/neoforge.mods.toml' in z.namelist():
            data=tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode('utf-8-sig'))
            available.update(m['modId'] for m in data.get('mods',[]))
            required.update(d['modId'] for ds in data.get('dependencies',{}).values() for d in ds if d.get('type','required')=='required')
        for i in z.namelist():
            if i.startswith('META-INF/jarjar/') and i.endswith('.jar'):
                with zipfile.ZipFile(io.BytesIO(z.read(i))) as nested:collect(nested)
    for f in jars:
        with zipfile.ZipFile(f) as z:collect(z)
    for path,row in rows_by_path.items():
        f=OVR/path
        check(f.stat().st_size==row['size'] and all(digest(f,k)==row[k] for k in ('sha1','sha512')),f)
    for path,row in local.items():
        alg='sha512' if row.get('maven') else 'sha256'
        check(digest(OVR/path,alg)==row[alg],path)
    check(required<=available,required-available)
    for m in mods:
        if m['required']:check(m['mod_id'] in available,m['slug'])
    print('PASS manifest:',len(mods),'entries;',len(jars),'verified JARs incl. nested required mod IDs; absent:',sorted(set(m['mod_id'] for m in mods)-available))
    dist=ROOT/'dist'
    base='SinCrown-Eclipse-Pack-'+MAN['version']
    check((dist/(base+'-server.zip')).is_file() and (dist/(base+'.mrpack')).is_file(),'missing release archives')
    for server in dist.glob(base+'-server.zip'):
        excluded={r['filename'] for r in rows if r['side']=='client'}
        expected={f.relative_to(OVR).as_posix():f for f in OVR.rglob('*') if f.is_file() and f.name not in excluded and not client_config(f)}
        with zipfile.ZipFile(server) as z:
            check(len(z.infolist())==len(expected) and set(z.namelist())==set(expected),'server ZIP side mismatch')
            check(not any(Path(n).name in ('options.txt','sincrown_keys.json','sincrown_glossary.js') for n in z.namelist()),'client settings in server')
            for name,path in expected.items():
                check(hashlib.sha256(z.read(name)).hexdigest()==digest(path,'sha256'),name)
        print('PASS server:',sum(n.endswith('.jar') for n in expected),'JARs, verified server-only archive contents')
    for mr in dist.glob(base+'.mrpack'):
        with zipfile.ZipFile(mr) as z:
            names=set(z.namelist())
            check(len(names)==len(z.infolist()),'duplicate mrpack entry')
            check(z.testzip() is None,'CRC');idx=loads(z.read('modrinth.index.json'))
            check(idx==loads(read(ROOT/'modrinth.index.json')) and idx['formatVersion']==1 and idx['versionId']==MAN['version'] and idx['dependencies']=={'minecraft':'1.21.1','neoforge':'21.1.268'},'index')
            paths={r['path'] for r in idx['files']}
            jars_in_zip={n.removeprefix('overrides/') for n in names if n.startswith('overrides/mods/') and n.endswith('.jar')}
            check(not paths & jars_in_zip and paths | jars_in_zip==all_paths, 'CDN/embedded overlap or incomplete coverage')
            check('overrides/options.txt' in names,'missing client options')
            for path in jars_in_zip:
                row=local.get(path) or rows_by_path[path]
                alg='sha256' if 'sha256' in row else 'sha512'
                with z.open('overrides/'+path) as stream:
                    h=hashlib.new(alg)
                    while chunk:=stream.read(1048576):h.update(chunk)
                    check(h.hexdigest()==row[alg],('embedded digest',path))
            check(len(paths)==len(idx['files']),'index duplicates')
            check(paths<=rows_by_path.keys(),('unlocked index paths',paths-rows_by_path.keys()))
            for entry in idx['files']:
                row=rows_by_path[entry['path']]
                check(entry['fileSize']==row['size'] and all(entry['hashes'][k]==row[k] for k in ('sha1','sha512')),entry['path'])
                env={k:'required' if row['side'] in ('both',k) else 'unsupported' for k in ('client','server')}
                check(entry['downloads']==[row['url']] and entry['env']==env,entry['path'])
            expected={p.relative_to(ROOT).as_posix():p for p in OVR.rglob('*')
                      if p.is_file() and p.relative_to(OVR).as_posix() not in paths}
            expected['modrinth.index.json']=ROOT/'modrinth.index.json'
            check(names==expected.keys(),('missing',expected.keys()-names,'extra or also on CDN',names-expected.keys()))
            for name,p in expected.items():
                info=z.getinfo(name)
                method=zipfile.ZIP_STORED if p.suffix.lower()=='.jar' else zipfile.ZIP_DEFLATED
                check(info.compress_type==method and info.file_size==p.stat().st_size,name)
                with z.open(info) as archived,p.open('rb') as original:
                    while chunk:=original.read(1024*1024):
                        check(archived.read(len(chunk))==chunk,name)
            bundled=len(rows_by_path.keys()-paths)
            embedded=len(jars_in_zip)
            print(f'PASS mrpack: {len(paths)} CDN downloads; overrides/mods/: {embedded} JARs ({bundled} Modrinth + {embedded-bundled} local/CF/FTB)')
            print(f'PASS archive: {len(expected)-1} overrides, {len(all_paths)} unique JARs, CRC, ZIP_STORED JARs, SHA-1/256/512, client-only options')

def main():
    sha=digest(JAR,'sha256');check(sha==digest(SOURCE,'sha256')==MAN['groups']['core'][0]['sha256'],'main JAR drift')
    print('PASS SHA-256',sha)
    files=[p for p in ROOT.rglob('*') if p.is_file() and not {'.work','.git','__pycache__'}.intersection(p.relative_to(ROOT).parts)]
    jsfiles=[p for p in files if p.suffix in ('.json','.mcmeta')];tf=[p for p in files if p.suffix=='.toml']
    for p in jsfiles:loads(read(p))
    for p in tf:tomllib.loads(read(p))
    print('PASS JSON/mcmeta:',len(jsfiles),'TOML:',len(tf),tomllib.__name__)
    configs();audit();adv,items=quests()
    with zipfile.ZipFile(JAR) as z:
        meta=tomllib.loads(z.read('META-INF/neoforge.mods.toml').decode());check(meta['mods'][0]['version']=='0.4.0','main mod version')
        scripts(z);assets(z,adv,items)
    subprocess.run(['node',str(ROOT/'scripts/check_events.js')],check=True)
    dependencies();print('ALL STATIC CHECKS PASSED')
if __name__=='__main__':main()
