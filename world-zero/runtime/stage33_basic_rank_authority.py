"""Independent earned rank proof for ordinary gear work, using exact combined Workshop/basic XP.
No new rank grant, no recipe mutation or game-side key creation."""
from hashlib import sha256
from hmac import digest
from pathlib import Path
import sys
sys.path[:0]=[str(Path(__file__).resolve().parents[1]/'economy'),str(Path(__file__).resolve().parents[1])]
from stage33_workshop_paid import Journal
from stage33_basic_craft_bridge import BasicCraftBridge
from stage33_owner_fence import Plan,canonical,need,tick
from stage33_basic_profession_progress import CURVE,PROFESSIONS
DOMAIN=b'origins/stage33-basic-craft-earn-rank/1\0'
def rank_for(level):
    need(type(level) is int and 1<=level<=10,'exact profession level')
    return 1 if level<4 else 2 if level<7 else 3
def payload(bridge,workshop,p,m,observed):
    need(type(bridge) is BasicCraftBridge and type(workshop) is Journal and workshop.shared is bridge.shared and workshop.basic_bridge is bridge,'exact combined workshop/basic authority')
    bridge._plan(p,m);need(tick(observed) and p.observed<=observed<=p.expires and p.lane=='GEAR_CRAFT','wrong current rank proof clock')
    xp,levels=workshop.levels(p.owner);i=PROFESSIONS.index(m['profession'])
    level=sum(xp[i]>=t for t in CURVE);rank=rank_for(level)
    need(level==levels[i] and m['rank']==rank,'basic work requires independently earned profession tier')
    basic,proof=workshop.basic(p.owner);account=workshop.current(p.owner)
    source=sha256(b'origins/stage33-earned-craft-rank-source/1\0'+canonical({'owner':p.owner,'basic':list(basic),'basicEvidence':proof,'workshopRevision':account[0],'workshopLastNonce':account[1],'combined':list(xp),'levels':list(levels)})).hexdigest()
    return {'schema':'origins/stage33-basic-craft-earn-rank/1','owner':p.owner,'world':p.world,'deployment':p.deployment,'session':p.session,'nonce':p.nonce,'intent':p.intent,'item':m['item'],'profession':m['profession'],'professionXp':xp[i],'professionLevel':level,'rank':rank,'observed':observed,'expires':min(p.expires,observed+40),'sourceSha':source}
def issue(bridge,workshop,p,m,observed,key):
    need(type(key) is bytes and len(key)==32 and any(key) and key not in (*bridge.shared.keys.values(),bridge.shared._coordinator,bridge.journal._key),'separate rank authority key')
    raw=canonical(payload(bridge,workshop,p,m,observed));return raw,digest(key,DOMAIN+raw,'sha256')
