package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F046 Guardbreaker and verified Quarry Knuckles. No boss state writes or global damage immunity. */
final class MachopGuardbreaker {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String KNUCKLES="origins_signature:f046/quarry_knuckles";
    static final int CAST=7,COOLDOWN=280,GRIP_LIFE=40,GRIP_CD=280;
    enum TargetKind { NORMAL, ELITE, BOSS, OTHER }
    enum GuardKind { ORDINARY, SCRIPTED, NONE }
    enum Step { AIM, CUT, PROTECT }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, WINDUP, HIT, MISS, BASE, REDUCED, UNKNOWN }
    enum Commit { HIT, MISS, APPLIED, REFUSED }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object handle,boolean verified) {}
    record Warrior(Read root,PlayerClass role,boolean fighting,UUID machop,Object bond,Object life,Object profile,Object room,
                   V eye,boolean alive,boolean slotKnown,Weapon hand) {}
    record Enemy(UUID id,Object actor,Object room,V contact,TargetKind type,boolean living,boolean controlledHostile,
                 boolean firstVisibleFrontal,boolean loaded) {}
    record Guard(UUID id,Object instance,Object subject,Object room,int tick,int expires,GuardKind kind) {}
    record Impact(UUID id,Object action,Object attacker,Object victim,Object room,int tick,int finalLoss,
                  boolean ordinaryDirectHostile,boolean frontal,boolean pending) {}
    record Frame(Warrior warrior,Enemy target,Impact incoming) {}
    record Cut(UUID owner,long cast,Frame exact,Guard ordinary,int capAt) {}
    record Grip(UUID owner,Frame exact,Impact expected,int reduce,int remaining) {}
    record Result(State state,int due,int gripUntil,int amount) {}
    interface Host {
        Frame current(UUID owner,int tick,Step s);
        /** Authoritative current encounter guard; not a client indicator or a guessed vanilla shield. */
        Guard exactGuard(Frame target,int tick);
        Commit executeCutOnce(Cut exact);
        Commit applyGripOnce(Grip exact);
    }
    private record Pending(Frame aim,long cast,int due) {}
    private record Protected(Warrior scope,Weapon item,int expires) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> seenIncoming=new HashSet<>();
    private Pending pending;
    private Protected grip;
    private long serial=-1;
    private int lastTick=-1,ready,gripReady;
    private boolean stopped,busy;

    private MachopGuardbreaker(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static MachopGuardbreaker candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                           Path catalog)throws IOException{
        if(!on)return new MachopGuardbreaker(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F046 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F046");
        return new MachopGuardbreaker(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Warrior w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.WARRIOR
            ||!w.fighting||!id(w.machop)||w.bond==null||w.life==null||w.profile==null||w.room==null||w.eye==null||!w.eye.valid()
            ||!w.alive||!w.slotKnown||!"cobblemon:machop".equals(w.root.species()))return false;
        var d=roots.assess(w.role,tick,w.machop,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F046".equals(d.family());
    }
    private boolean gear(Weapon w){return w!=null&&KNUCKLES.equals(w.key)&&id(w.instance)&&id(w.generation)
        &&owner.equals(w.owner)&&w.handle!=null&&w.verified;}
    private static boolean sameGear(Weapon a,Weapon b){return a==null||b==null?a==b:a.equals(b)&&a.handle==b.handle;}
    private static boolean scope(Warrior a,Warrior b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.machop.equals(b.machop)&&a.bond==b.bond
            &&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean same(Warrior a,Warrior b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&sameGear(a.hand,b.hand);}
    private boolean eligible(Enemy e,Warrior w){
        return e!=null&&id(e.id)&&e.actor!=null&&e.actor!=w.root.player()&&e.actor!=w.root.pokemon()&&!owner.equals(e.id)
            &&!w.machop.equals(e.id)&&e.room==w.room&&e.contact!=null&&e.contact.valid()&&w.eye.distance2(e.contact)<=9
            &&e.type!=null&&e.living&&e.controlledHostile&&e.firstVisibleFrontal&&e.loaded;
    }
    private static boolean target(Enemy a,Enemy b){return a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private static boolean sameEnemy(Enemy a,Enemy b){return target(a,b)&&a.equals(b);}
    private static boolean guard(Guard g,Enemy t,int tick){
        return g!=null&&g.subject==t.actor&&g.room==t.room&&g.tick==tick&&g.kind!=null
            &&(g.kind==GuardKind.NONE?g.id==null&&g.instance==null:g.instance!=null&&id(g.id)&&g.expires>tick);
    }
    private static boolean sameGuard(Guard a,Guard b){
        return a.equals(b)&&a.instance==b.instance&&a.subject==b.subject&&a.room==b.room;
    }
    private static boolean packet(Impact h,Warrior w,int tick){
        return h!=null&&id(h.id)&&h.action!=null&&h.attacker!=null&&h.attacker!=w.root.player()&&h.attacker!=w.root.pokemon()
            &&h.victim==w.root.player()&&h.room==w.room&&h.tick==tick&&h.finalLoss>0&&h.ordinaryDirectHostile&&h.frontal&&h.pending;
    }
    private static boolean sameHit(Impact a,Impact b){
        return a.equals(b)&&a.action==b.action&&a.attacker==b.attacker&&a.victim==b.victim&&a.room==b.room;
    }
    private Result out(State s){return new Result(s,pending==null?-1:pending.due,grip==null?-1:grip.expires,0);}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,-1,-1,0);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;
        if(grip!=null&&tick>=grip.expires)grip=null;
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        var saved=pending;
        if(step==Step.CUT&&(saved==null||saved.due!=tick))return out(State.NOT_READY);
        if(step==Step.CUT)pending=null;
        if(step==Step.PROTECT&&grip==null)return out(State.BASE);
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.warrior,tick)){grip=null;pending=null;return out(State.STALE);}
            if(grip!=null&&(!scope(grip.scope,a.warrior)||!sameGear(grip.item,a.warrior.hand)))grip=null;
            if(step==Step.PROTECT)return protect(a,tick);
            if(!eligible(a.target,a.warrior)||(step==Step.CUT&&(!scope(saved.aim.warrior,a.warrior)||!target(saved.aim.target,a.target))))
                return out(State.STALE);
            var g=step==Step.CUT?host.exactGuard(a,tick):null;
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.warrior,tick)||!same(a.warrior,b.warrior)||!eligible(b.target,b.warrior)||!sameEnemy(a.target,b.target))
                return out(State.STALE);
            if(stopped)return out(State.OFF);
            if(step==Step.AIM){pending=new Pending(b,id,tick+CAST);return out(State.WINDUP);}
            var k=host.exactGuard(b,tick);
            if(stopped)return out(State.OFF);
            if(!guard(g,a.target,tick)||!guard(k,b.target,tick)||!sameGuard(g,k))return out(State.STALE);
            boolean mod=k.kind==GuardKind.ORDINARY&&(b.target.type==TargetKind.NORMAL||b.target.type==TargetKind.ELITE);
            int cap=mod?Math.min(k.expires,tick+(b.target.type==TargetKind.ELITE?10:20)):-1;
            try{
                var c=host.executeCutOnce(new Cut(owner,saved.cast,b,mod?k:null,cap));
                if(c==Commit.REFUSED)return out(State.STALE);
                if(c==Commit.HIT||c==Commit.MISS){
                    ready=tick+COOLDOWN;
                    if(c==Commit.MISS)return out(State.MISS);
                    if(mod&&tick>=gripReady&&gear(b.warrior.hand)&&sameGear(saved.aim.warrior.hand,b.warrior.hand)){
                        grip=new Protected(b.warrior,b.warrior.hand,tick+GRIP_LIFE);gripReady=tick+GRIP_CD;
                    }
                    return out(State.HIT);
                }
            }catch(RuntimeException ambiguous){/* no second swing if first may have applied */}
            grip=null;stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){grip=null;pending=null;return out(State.STALE);}
        finally{busy=false;}
    }
    private Result protect(Frame a,int tick){
        if(grip==null||!packet(a.incoming,a.warrior,tick))return out(State.BASE);
        if(seenIncoming.contains(a.incoming.id))return out(State.REPLAY);
        if(seenIncoming.size()>=65536){stopped=true;grip=null;return out(State.OFF);}
        seenIncoming.add(a.incoming.id);
        var b=host.current(owner,tick,Step.PROTECT);
        if(b==null||!valid(b.warrior,tick)||!same(a.warrior,b.warrior)){grip=null;return out(State.STALE);}
        if(!packet(b.incoming,b.warrior,tick)||!sameHit(a.incoming,b.incoming))return out(State.STALE);
        if(stopped)return out(State.OFF);
        int prevented=(int)((long)b.incoming.finalLoss*18/100L);
        if(prevented<=0)return out(State.BASE);
        try{
            var c=host.applyGripOnce(new Grip(owner,b,b.incoming,prevented,b.incoming.finalLoss-prevented));
            if(c==Commit.REFUSED)return out(State.BASE);
            if(c==Commit.APPLIED){grip=null;return new Result(State.REDUCED,-1,-1,prevented);}
        }catch(RuntimeException ambiguous){/* no retry of possibly committed defense */}
        grip=null;stopped=true;return out(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){grip=null;pending=null;stopped=true;}}
}
