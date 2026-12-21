"""Rebuild exact 02c geometry + all-disabled 29 review from signed component sources."""
from argparse import ArgumentParser
from pathlib import Path
from hashlib import sha256
import os,subprocess,sys

WORLD=Path(__file__).resolve().parents[1];REPO=WORLD.parent

def check(path,pin):
    if sha256(path.read_bytes()).hexdigest()!=pin:raise ValueError('exact intermediate differs: '+str(path))

def main():
    p=ArgumentParser(description=__doc__)
    names=('standard','scoped','qualified','build','windfold','habitat','progression','final_broad','linked','current','v1','v3','leegrass','split_weir','expanded_v3','signed','server','out')
    for k in names:p.add_argument('--'+k.replace('_','-'),type=Path,required=True)
    p.add_argument('--proof-dir',type=Path,default=WORLD/'qa/evidence');p.add_argument('--java',required=True)
    p.add_argument('--starter-composer',type=Path,default=WORLD/'qa/compose_physical_starter_habitats.py')
    p.add_argument('--qa-search',type=Path,help='Supplemental QA source path only for detached historical checkout; normal repository does not need this.')
    p.add_argument('--recheck-02c-native',action='store_true',help='Also independently rerun official native region codec and current route verifier over exact 02c geometry.')
    a=p.parse_args()
    for k in (*names,'proof_dir','starter_composer'):
        setattr(a,k,getattr(a,k).resolve())
    a.out.mkdir(mode=0o700);o=a.out;env=os.environ.copy()
    env['PYTHONPATH']=os.pathsep.join(map(str,([a.qa_search.resolve()] if a.qa_search else [])+[WORLD,WORLD/'economy',WORLD/'qa',WORLD/'platform',WORLD/'continental',WORLD/'zapdos']))
    def run(path,*args):
        subprocess.run([sys.executable,str(path),*map(str,args)],cwd=REPO,env=env,check=True)
    def econ(name,*args):run(WORLD/'economy'/name,*args)
    check(a.v3,'f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a');check(a.leegrass,'a15f9af3e6057a825393a6b7847829b346c21881a5ae8fd90dfa29741b640301');check(a.split_weir,'eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c')
    historical=o/'historic-v8'
    subprocess.run(['bash',str(WORLD/'economy/rebuild_regional_cook_v8.sh'),*map(str,(a.standard,a.scoped,a.qualified,a.build,a.windfold,a.habitat,a.progression,a.final_broad,a.linked,historical))],cwd=REPO,env=env,check=True)
    current=o/'current-regional-29.zip';econ('compose_current_regional_cook.py',historical/'regional-29.zip',a.current,a.standard,current);check(current,'def6adb9c6c41e7c9e140634b2f1d3ed16f85b102e5f2d9e5025f3d2812f8967')
    nook_exp=o/'nook-expansion.zip';econ('regional_cook_expansion.py','--root',a.build,'--dc8',a.habitat,'--progression',a.progression,'--out',nook_exp,'--proof',o/'nook-expansion-proof.json','--relocated');check(nook_exp,'70ac330b5d5fd4388191be525df99697c6a62169d9d1de1b7735187ad1e95c84')
    relocated=o/'relocated-29.zip';econ('compose_cinder_nook_review.py',current,nook_exp,relocated);check(relocated,'911ec3a8538c33ddd59457353513f263d9326c0d8831822be959afbfa3ec7a63')
    safe=o/'v1-safe-six.zip';econ('author_regional_cook_footprints.py',a.v1,a.progression,current,safe,o/'v1-safe-six.json','--safe-subset');check(safe,'3d61e2778228e37bfd2e14a4e039383a4159c890277bbf55037029d1035ce0e6')
    v1nook=o/'v1-nook-seven.zip';econ('author_cinder_nook_footprint.py',safe,relocated,v1nook,o/'v1-nook-seven.json');check(v1nook,'da082914d2df388e4997d63293037c849df42f477a9ed57218cf052b1850acc7')
    v1route=o/'v1-nook-global.json';econ('verify_regional_cook_footprint_routes.py',v1nook,a.signed,v1route);check(v1route,'fc01cf81d8c1bf8a61af516cd1edc91d2b8667d6e683329d6bf733385e2c6c6a')
    v3nook=o/'v3-nook-seven.zip';econ('author_cinder_nook_v3.py',a.v3,a.v1,v1nook,relocated,v1route,v3nook,o/'v3-nook-seven.json');check(v3nook,'9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b')
    geom=o/'physical-starters-combined.zip';run(a.starter_composer,v3nook,a.leegrass,a.split_weir,geom);check(geom,'02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7')
    if a.recheck_02c_native:
        run(WORLD/'qa/verify_anvil_with_minecraft.py',geom,'--java',a.java,'--server-jar',a.server)
        econ('verify_regional_cook_footprint_routes.py',geom,a.signed,o/'physical-starters-global-recheck.json');check(o/'physical-starters-global-recheck.json','45c97641fe185f591eabac75f35515686494c7505f268f4e47e597ec159fcdde')
    sequential=o/'sequential-29.zip';econ('staged_cook_site_certification.py',relocated,sequential);check(sequential,'d41a9092a4abf7d3d6967cadd1c4fddda9df5bd9a6ed898bf8effbf19babb3ba')
    atomic=o/'atomic-29.zip';econ('atomic_regional_cook_exchange.py',sequential,atomic);check(atomic,'f3337de19f6841df17c07d0374fac279e5f13123aa2f74cc9aaadbbc56daa197')
    stage=o/'ORIGINS-Staged-Physical-Starters-Cook-OFF.zip';econ('build_staged_starters_atomic_world.py',geom,atomic,relocated,a.expanded_v3,a.current,a.proof_dir/'Dec21-Physical-Starters-Global-Routes-Offline.json',a.proof_dir/'Dec21-Physical-Starters-Regional-Guards-Offline.json',a.proof_dir/'Dec21-Physical-Starters-Native-Codec-Offline.json',a.server,stage,'--java',a.java)
    check(stage,'30111886fb87eea54820a5fc4384c31924dbfa1663a88ba08013f749a0912b75')
    print('Exact physical starters staged 29-disabled archive:',stage)

if __name__=='__main__':main()
