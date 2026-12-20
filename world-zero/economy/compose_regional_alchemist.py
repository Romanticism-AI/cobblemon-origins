"""Exact OFF 27-pack regional Alchemist review on residual Cistern V8."""
import argparse
import json
from pathlib import Path
import re

import compose_v8_economy as c
import moltres_residual_cistern as residual
from stormfern_usable_repair_reserve import bundle, js, need, read

OLD=residual.PRE
CURRENT='effaa479e360fad4cfdf804c159a512661d1d9e3c2ee8b9ab6565f8099c28f51'
SALVE='a2cce9207edb38e982b1c4b1f7435dec5df4ffaa26f88ecda2aa183daa6ff84d'
CHALK='907d077e9685f68e4ed3cd6af717ee3dacfd57eb98665013bb75f0a3d9a83c13'
SOOT='9bde4d63f3761ddd25d27b15db70f4a80e250b1536802830e15a2c3a484c90be'
FIELD='fbc4859902f0184677b00d6a9cdd1a483b6a9fb34365f5bcd924dce634f32ac7'
NAMES={
 'salve':'ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip',
 'chalk':'ORIGINS-Blackglass-Survey-Chalk-OFF.zip',
 'sootcap':'ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip',
 'field':'ORIGINS-Rushwater-Field-Poultice-OFF.zip',
}
SALVE_INFO='origins-meltwater-lantern-salve.json'
SALVE_Q2='origins-meltwater-lantern-salve-q2.json'
SOOT_INFO='origins-ember-scrape-sootcap-cook.json'
CHALK_INFO='origins-blackglass-survey-chalk.json'
FIELD_INFO='origins-rushwater-field-poultice.json'
OBJ=re.compile(rb'^scoreboard objectives add ([A-Za-z0-9_.+-]+) (?:\S+)',re.M)
CLEAN={'workshop','cook','kit'}
FIELDS=('data/minecraft/tags/function/load.json','data/minecraft/tags/function/tick.json')


def verify_base(old,current):
    a=read(old,OLD); b=read(current,CURRENT)
    ap=json.loads(a['Compatibility-Proof.json']); bp=json.loads(b['Compatibility-Proof.json'])
    am,bm=c.manifest(a),c.manifest(b)
    need(am==ap['members'] and bm==bp['members'] and len(bm)==len(am)==23,'base declaration changed')
    need(set(am)==set(bm) and {p for p in am if am[p]!=bm[p]}=={c.NAMES[k] for k in CLEAN},
         'unexpected residual core pack drift')
    need(c.sha(residual.build(old))==CURRENT,'pure residual core is no longer reproduced')
    need(ap['geometry']==bp['geometry'] and bp['predecessor']==OLD,'core geometry or predecessor relationship changed')
    # Verify the only peer whose commands changed, rather than inferring
    # compatibility from the outer seal. All paid Alchemist/field inputs
    # and output callers remain byte-identical to their exact predecessors.
    wn=c.NAMES['workshop']; w0=read(a[c.REVIEW+wn],am[wn]); w1=read(b[c.REVIEW+wn],bm[wn])
    root=c.fern.P
    must={root+f'{stem}/reedlock_poultice/{q}.mcfunction'
          for stem in ('craft','craft/check','conservation/deliver/craft','use')
          for q in (1,2,3)}
    must |= {root+x+'.mcfunction' for x in ('court/moltres','court/zapdos','court/articuno','craft_profession/commit/alch')}
    must.add('data/origins_professions/item_modifier/consume_one.json')
    for k in must:
        need(w0[k]==w1[k],'required peer function or existing ingredient/action changed: '+k)
    load=root+'load.mcfunction'
    need(w1[load].startswith(w0[load]) and b'owrp_leaves minecraft.custom:minecraft.leave_game' in w1[load],
         'workshop session ABI changed')
    for lane,keys in (('cook',{k for k,_ in c.COOK_INFOS}),('kit',{c.KIT_INFO})):
        n=c.NAMES[lane]
        src=read(a[c.REVIEW+n],am[n]);dst=read(b[c.REVIEW+n],bm[n])
        need(set(src)==set(dst) and {k for k in src if src[k]!=dst[k]}==keys,
             'paid delivery peer changed outside metadata')
    return b,am,bm,bp


def rewrite(raw,pin,edits):
    old=read(raw,pin); dst=dict(old)
    allowed={name for name,*_ in edits}
    for name,path,before,after in edits:
        obj=json.loads(dst[name]); item=obj
        for step in path[:-1]:item=item[step]
        need(item[path[-1]]==before,'unrecognized regional peer value')
        item[path[-1]]=after
        need(obj['active'] is False,'source availability no longer OFF')
        dst[name]=js(obj)
    need({k for k in old if old[k]!=dst[k]}==allowed,'unrecognized metadata write')
    return bundle(dst)


def verify_no_conflicts(base,extras):
    # Function and item modifier namespaces must be unique. Do not reject
    # canonical core-core duplicates already handled by the base pack audit.
    resources=set()
    objectives=set()
    def scan(raw,check):
        packets=read(raw,c.sha(raw))
        modules={k for k in packets if '/function/' in k and k.endswith('.mcfunction') or
                 '/item_modifier/' in k and k.endswith('.json')}
        seen=[obj for k in modules if k.endswith('.mcfunction') for obj in OBJ.findall(packets[k])]
        decl=set(seen)
        if check:
            need(len(decl)==len(seen) and not (resources&modules) and not (objectives&decl),
                 'new command/objective namespace collision')
            for path in FIELDS:
                if path in packets:
                    need(not json.loads(packets[path]).get('replace',False),'regional pack replaced shared hook')
        resources.update(modules);objectives.update(decl)
    for key,value in sorted(base.items()):
        if key.startswith(c.REVIEW):scan(value,False)
    for _,raw in sorted(extras.items()):scan(raw,True)


def verify_peer_graph(outer,added,bm):
    data=read(outer,c.sha(outer))
    proof=json.loads(data['Compatibility-Proof.json'])
    all_members=c.manifest(data)
    need(all_members==proof['members'] and len(all_members)==27,'final review does not attest all 27 members')
    need(all(all_members[key]==pin for key,pin in bm.items()),'core retained bytes changed')
    need({k for k in all_members if k not in bm}==set(NAMES.values()),'unexpected regional modules')
    def header(lane,key):
        pack=NAMES[lane]
        need(data[c.REVIEW+pack]==added[lane],'wrong regional archive substituted')
        result=json.loads(read(added[lane],all_members[pack])[key])
        need(result['active'] is False,'selection changed from OFF')
        return result
    wk,sh,bg=(bm[c.NAMES[k]] for k in ('workshop','cook','blackglass'))
    s0=header('salve',SALVE_INFO);s1=header('salve',SALVE_Q2)
    sc=header('sootcap',SOOT_INFO);ch=header('chalk',CHALK_INFO);fp=header('field',FIELD_INFO)
    need(s0['workshopSha256']==wk and s0['shoreSha256']==sh
         and s0['frostpineSha256']==bm['ORIGINS-Canonical-Frostpine-OFF.zip']
         and s1['integratedPeerSha256']==CURRENT,'Salve exact peers do not resolve')
    need(sc['sources']=={'articunoCookCurve':sh,'workshop':wk},'Sootcap exact peers do not resolve')
    need(ch['sootcapPeerSha256']==all_members[NAMES['sootcap']]
         and ch['blackglassPeerSha256']==bg and ch['economyPeerSha256']==CURRENT,'Chalk exact peers do not resolve')
    need(fp['workshopPeerSha256']==wk and fp['economyPeerSha256']==CURRENT
         and fp['geometrySha256']==proof['geometry'],'Field exact peers do not resolve')
    return proof


def build(old,current,salve,chalk,sootcap,field):
    base,am,bm,bp=verify_base(old,current)
    w0,s0=(am[c.NAMES[k]] for k in ('workshop','cook'))
    w1,s1=(bm[c.NAMES[k]] for k in ('workshop','cook'))
    addons={}
    addons['salve']=rewrite(salve,SALVE,[(SALVE_INFO,('workshopSha256',),w0,w1),
                (SALVE_INFO,('shoreSha256',),s0,s1),(SALVE_Q2,('integratedPeerSha256',),OLD,CURRENT)])
    addons['sootcap']=rewrite(sootcap,SOOT,[(SOOT_INFO,('sources','workshop'),w0,w1),
                                           (SOOT_INFO,('sources','articunoCookCurve'),s0,s1)])
    addons['chalk']=rewrite(chalk,CHALK,[(CHALK_INFO,('sootcapPeerSha256',),SOOT,c.sha(addons['sootcap'])),
                                        (CHALK_INFO,('economyPeerSha256',),OLD,CURRENT)])
    addons['field']=rewrite(field,FIELD,[(FIELD_INFO,('workshopPeerSha256',),w0,w1),
                                        (FIELD_INFO,('economyPeerSha256',),OLD,CURRENT)])
    verify_no_conflicts(base,addons)
    result=dict(base)
    for k,raw in addons.items():result[c.REVIEW+NAMES[k]]=raw
    result['Compatibility-Proof.json']=js({
        'schema':'origins/integrated-regional-alchemist-review/1','predecessor':CURRENT,
        'rebindingPriorCoreSha256':OLD,'members':c.manifest(result),'packCount':27,'unchangedMembers':23,
        'geometry':bp['geometry'],'defaultOff':True,'notAPlayableRelease':True,
        'sourceArchivesExact':{'salve':SALVE,'chalk':CHALK,'sootcap':SOOT,'field':FIELD},
        'peerSemanticsChanged':False,'nativeCombatVerified':False,
    })
    result['README.txt']=b'OFF 27-pack review only: exact residual V8 plus regional Alchemist artifacts, metadata-only rebinding. No mount.\n'
    archive=bundle(result)
    verify_peer_graph(archive,addons,bm)
    return archive


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('old','current','salve','chalk','sootcap','field','out'):p.add_argument(k,type=Path)
    a=p.parse_args();v=build(*(getattr(a,k).read_bytes() for k in ('old','current','salve','chalk','sootcap','field')))
    with a.out.open('xb') as fp:fp.write(v)
    print(c.sha(v),a.out)


if __name__=='__main__':main()
