package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F020 Diving Rescue. Single consenting recipient; no displacement, root breaking, or passive proc. */
final class SeelDivingRescue {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int WINDUP=7,COOLDOWN=300;
    enum Step { AIM, FINISH }
    enum Status { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, EMPTY, RESCUED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    enum Kind { SLOW, ROOT, BOSS_MECHANIC, OTHER }
    record Priest(Read root,PlayerClass role,boolean water,UUID seel,Object bond,Object life,Object profile,
                  Object group,Object room,V eye,boolean groupKnown,boolean hasAllies,boolean alive) {}
    record Recipient(UUID owner,Object actor,Object session,Object life,Object group,Object room,Object consentRevision,
                     V contact,boolean alive,boolean authenticated,boolean consent) {}
    record Frame(Priest priest,Recipient target) {}
    record Ray(Object evaluator,Object world,Object room,Object from,Object to,int tick,V eye,V contact,boolean loaded,boolean clear) {}
    record Health(Object evaluator,Object caster,Object target,Object life,int tick,int hp,int max,int powerH) {}
    record Effect(UUID id,Object nativeInstance,Object owner,Object life,Kind kind,int until,
                  boolean debuff,boolean removable,boolean scripted) {}
    record Effects(Object evaluator,Object owner,Object life,int tick,boolean complete,List<Effect> statuses) {}
    record Plan(UUID actor,UUID recipient,Frame scope,Health before,int heal,Effect remove) {}
    record Result(Status status,UUID recipient,int heal,boolean removed) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Ray ray(Frame exact,int tick);
        Health nativeHealth(Frame exact,int tick);
        Effects nativeEffects(Frame exact,int tick);
        /** Atomically compare recipient/session, capped heal and optionally remove that exact removable instance.
         * No root/status sweeping, boss script mutation, displacement or passive output.
         */
        Commit rescueOnce(Plan exact);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Frame pending;
    private long sequence=-1;
    private int lastTick=-1,due,ready;
    private boolean stopped,busy;

    private SeelDivingRescue(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static SeelDivingRescue candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                        Path catalog)throws IOException {
        if(!on)return new SeelDivingRescue(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing F020 private scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F020");
        return new SeelDivingRescue(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean self(Frame f){return f.priest.root.player()==f.target.actor;}
    private boolean valid(Frame f,int tick){
        if(f==null||f.priest==null||f.priest.root==null||f.priest.root.server()!=server||!owner.equals(f.priest.root.account()))
            return false;
        var p=f.priest;var r=f.target;
        if(p.role!=PlayerClass.PRIEST||!p.water||!id(p.seel)||p.bond==null||p.life==null||p.profile==null||p.room==null
            ||p.eye==null||!p.eye.valid()||!p.groupKnown||!p.alive||!"cobblemon:seel".equals(p.root.species())
            ||r==null||!id(r.owner)||r.actor==null||r.session==null||r.life==null||r.room!=p.room||!r.alive
            ||!r.authenticated||r.contact==null||!r.contact.valid()||p.eye.distance2(r.contact)>64)return false;
        if(self(f)){
            if(!owner.equals(r.owner)||r.session!=p.root.session()||r.life!=p.life||p.hasAllies||r.group!=p.group)return false;
        }else if(owner.equals(r.owner)||r.actor==p.root.pokemon()||r.owner.equals(p.seel)||!p.hasAllies||p.group==null
            ||r.group!=p.group||r.consentRevision==null||!r.consent)return false;
        var result=roots.assess(p.role,tick,p.seel,p.root,p.root);
        return result.reason()==Reason.BASE_ELIGIBLE&&"F020".equals(result.family());
    }
    private static boolean scope(Frame a,Frame b){
        var x=a.priest;var y=b.priest;var r=a.target;var s=b.target;
        return x.root.world()==y.root.world()&&x.root.player()==y.root.player()&&x.root.session()==y.root.session()
            &&x.root.party()==y.root.party()&&x.root.pokemon()==y.root.pokemon()&&x.seel.equals(y.seel)&&x.bond==y.bond
            &&x.life==y.life&&x.profile==y.profile&&x.group==y.group&&x.room==y.room&&x.hasAllies==y.hasAllies
            &&r.owner.equals(s.owner)&&r.actor==s.actor&&r.session==s.session&&r.life==s.life
            &&r.room==s.room&&r.group==s.group&&r.consentRevision==s.consentRevision;
    }
    private static boolean exact(Frame a,Frame b){
        return a.priest.root.same(b.priest.root)&&scope(a,b)&&a.priest.eye.equals(b.priest.eye)
            &&a.target.contact.equals(b.target.contact);
    }
    private static boolean ray(Ray r,Frame f,int tick){
        return r!=null&&r.evaluator!=null&&r.world==f.priest.root.world()&&r.room==f.priest.room&&r.from==f.priest.root.player()
            &&r.to==f.target.actor&&r.tick==tick&&f.priest.eye.equals(r.eye)&&f.target.contact.equals(r.contact)&&r.loaded&&r.clear;
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room&&a.from==b.from&&a.to==b.to;
    }
    private static boolean health(Health h,Frame f,int tick){
        return h!=null&&h.evaluator!=null&&h.caster==f.priest.root.player()&&h.target==f.target.actor&&h.life==f.target.life
            &&h.tick==tick&&h.hp>0&&h.hp<=h.max&&h.powerH>0;
    }
    private static boolean sameHealth(Health a,Health b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.caster==b.caster&&a.target==b.target&&a.life==b.life;
    }
    private static boolean sameEffect(Effect a,Effect b){
        return a.equals(b)&&a.nativeInstance==b.nativeInstance&&a.owner==b.owner&&a.life==b.life;
    }
    private record SlowRead(Object evaluator,TreeMap<UUID,Effect> candidates) {}
    private static SlowRead slows(Effects e,Frame f,int tick){
        if(e==null||e.evaluator==null||e.owner!=f.target.actor||e.life!=f.target.life||e.tick!=tick||!e.complete||e.statuses==null)
            return null;
        var result=new TreeMap<UUID,Effect>();
        for(var s:List.copyOf(e.statuses)){
            if(s==null||!id(s.id)||s.nativeInstance==null||s.owner!=e.owner||s.life!=e.life)return null;
            var prior=result.putIfAbsent(s.id,s);
            if(prior!=null&&!sameEffect(prior,s))return null;
        }
        result.values().removeIf(s->s.kind!=Kind.SLOW||s.until<=tick||!s.debuff||!s.removable||s.scripted);
        return new SlowRead(e.evaluator,result);
    }
    private static boolean sameSlows(SlowRead a,SlowRead b){
        if(a==null||b==null||a.evaluator!=b.evaluator||!a.candidates.keySet().equals(b.candidates.keySet()))return false;
        for(var kv:a.candidates.entrySet())if(!sameEffect(kv.getValue(),b.candidates.get(kv.getKey())))return false;
        return true;
    }
    private static Effect choose(SlowRead r){
        Effect best=null;
        for(var s:r.candidates.values())if(best==null||s.until>best.until)best=s;
        return best;
    }
    private static Result no(Status s){return new Result(s,null,0,false);}
    Result rescue(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return no(Status.INVALID);
        if(id<0||id<=sequence)return no(Status.REPLAY);
        sequence=id;lastTick=tick;
        if(pending!=null&&tick>due)pending=null;
        if(step==Step.AIM&&(tick<ready||pending!=null))return no(Status.NOT_READY);
        if(step==Step.FINISH&&(pending==null||tick!=due))return no(Status.NOT_READY);
        var start=pending;if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(!valid(a,tick)||(start!=null&&!scope(start,a)))return no(Status.STALE);
            var first=host.ray(a,tick);
            var hp=step==Step.FINISH?host.nativeHealth(a,tick):null;
            var slow=step==Step.FINISH?slows(host.nativeEffects(a,tick),a,tick):null;
            var b=host.current(owner,tick,step);
            if(!valid(b,tick)||!exact(a,b))return no(Status.STALE);
            var second=host.ray(b,tick);
            if(!ray(first,a,tick)||!ray(second,b,tick)||!sameRay(first,second))return no(Status.STALE);
            if(stopped)return no(Status.OFF);
            if(step==Step.AIM){pending=b;due=tick+WINDUP;return no(Status.WINDUP);}
            var now=host.nativeHealth(b,tick);var effects=slows(host.nativeEffects(b,tick),b,tick);
            if(stopped)return no(Status.OFF);
            if(!health(hp,a,tick)||!health(now,b,tick)||!sameHealth(hp,now)||!sameSlows(slow,effects)
                ||now.evaluator==effects.evaluator||now.evaluator==second.evaluator||effects.evaluator==second.evaluator)
                return no(Status.STALE);
            int heal=(int)Math.min((long)now.powerH*(self(b)?55:78)/100L,now.max-now.hp);
            var effect=choose(effects); // one most persistent removable slow, stable UUID tie-break
            if(heal==0&&effect==null)return no(Status.EMPTY);
            try{
                var result=host.rescueOnce(new Plan(owner,b.target.owner,b,now,heal,effect));
                if(result==Commit.REFUSED)return no(Status.STALE);
                if(result==Commit.APPLIED){
                    ready=tick+COOLDOWN;return new Result(Status.RESCUED,b.target.owner,heal,effect!=null);
                }
            }catch(RuntimeException ambiguous){/* Stop rather than retry a possibly committed heal or cleanse. */}
            stopped=true;
            return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){pending=null;stopped=true;}}
}
