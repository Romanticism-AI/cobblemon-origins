package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F025 Pack Shelter. No damage transfer, collisions, speed changes, or Guardian class unlock. */
final class SphealPackShelter {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=7,LIFE=80,COOLDOWN=280,REDUCTION=6;
    enum Affinity { WATER, ICE, OTHER }
    enum Phase { AIM, FINISH, DEFEND }
    enum Status { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, COVERED, NO_EFFECT, REDUCED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Guardian(UUID owner,Object session,Object revision,Object reservedGrant) {}
    record Caster(Read root,Guardian guardian,Affinity affinity,UUID spheal,Object bond,Object life,Object room,
                  Object party,V feet,boolean living) {}
    record Roll(UUID id,Object evaluator,Object owner,Object session,Object bond,Object room,V landing,int settledTick,
                boolean matchingPredecessor,boolean safeSupported) {}
    record Ally(UUID owner,Object actor,Object session,Object life,Object group,Object room,
               Object consentRevision,V feet,boolean authenticated,boolean alive,boolean consent) {}
    record Impact(UUID id,Object event,Object attacker,Object victim,Object room,int tick,int units,
                  int strongerProtection,boolean ordinaryDirectHostile,boolean pendingLoss) {}
    record View(Caster caster,Roll roll,boolean complete,List<Ally> party,Ally recipient,Impact impact) {}
    record Center(Object evaluator,Object world,Object room,V at,int tick,boolean loaded,boolean grounded,boolean legal) {}
    record Plan(UUID owner,Ally target,Impact impact,int percentage,int unmodifiedBase,int reduction,int remaining) {}
    record Result(Status status,int enrolled,int until) {}
    interface Host {
        View current(UUID owner,int tick,Phase phase);
        boolean provisionalGuardian(Guardian exact);
        Center center(Caster exact,V at,int tick);
        /** Compare native protection from all sources; replace with 6% if strictly strongest, never sum. */
        Commit reduceStrongestOnce(View exact,Plan plan);
    }
    private record Pending(Caster caster,Roll roll,V center,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> decisions=new HashSet<>(),usedRoll=new HashSet<>();
    private final Map<UUID,Ally> covered=new TreeMap<>();
    private Pending pending;
    private Caster active;
    private V center;
    private int until,ready,lastTick=-1;
    private long sequence=-1;
    private boolean stopped,busy;

    private SphealPackShelter(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static SphealPackShelter candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                         Path catalog)throws IOException{
        if(!on)return new SphealPackShelter(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F025 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F025");
        return new SphealPackShelter(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Caster x,int tick) {
        if(x==null||x.root==null||x.root.server()!=server||!owner.equals(x.root.account())||x.guardian==null
            ||!owner.equals(x.guardian.owner)||x.guardian.session!=x.root.session()||x.guardian.revision==null
            ||x.guardian.reservedGrant==null||!host.provisionalGuardian(x.guardian)
            ||(x.affinity!=Affinity.ICE&&x.affinity!=Affinity.WATER)||!id(x.spheal)||x.bond==null||x.life==null
            ||x.room==null||x.party==null||x.feet==null||!x.feet.valid()||!x.living
            ||!"cobblemon:spheal".equals(x.root.species()))return false;
        var root=roots.assess(null,tick,x.spheal,x.root,x.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F025".equals(root.family());
    }
    private static boolean scope(Caster a,Caster b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.spheal.equals(b.spheal)
            &&a.guardian.revision==b.guardian.revision&&a.guardian.reservedGrant==b.guardian.reservedGrant
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.life==b.life&&a.room==b.room&&a.party==b.party;
    }
    private static boolean exact(Caster a,Caster b){return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet);}
    private boolean goodRoll(Roll r,Caster c,int tick){
        return r!=null&&id(r.id)&&r.evaluator!=null&&!usedRoll.contains(r.id)&&r.owner==c.root.player()
            &&r.session==c.root.session()&&r.bond==c.bond&&r.room==c.room&&r.landing!=null&&r.landing.valid()
            &&r.settledTick>=0&&r.settledTick<=tick&&r.matchingPredecessor&&r.safeSupported;
    }
    private static boolean sameRoll(Roll a,Roll b){
        return a==null||b==null?a==b:a.equals(b)&&a.evaluator==b.evaluator&&a.owner==b.owner
            &&a.session==b.session&&a.bond==b.bond&&a.room==b.room;
    }
    private boolean ally(Caster c,Ally y,V p){
        return y!=null&&id(y.owner)&&!owner.equals(y.owner)&&!c.spheal.equals(y.owner)&&y.actor!=null
            &&y.actor!=c.root.player()&&y.actor!=c.root.pokemon()&&y.session!=null&&y.life!=null&&y.group==c.party
            &&y.room==c.room&&y.consentRevision!=null&&y.feet!=null&&y.feet.valid()&&y.feet.distance2(p)<=9
            &&y.authenticated&&y.alive&&y.consent;
    }
    private static boolean sameAlly(Ally a,Ally b){
        return a.owner.equals(b.owner)&&a.actor==b.actor&&a.session==b.session&&a.life==b.life
            &&a.group==b.group&&a.room==b.room&&a.consentRevision==b.consentRevision;
    }
    private Map<UUID,Ally> enroll(View v,V p){
        if(!v.complete||v.party==null)return null;
        var result=new TreeMap<UUID,Ally>();var actors=new IdentityHashMap<Object,UUID>();
        for(var a:new ArrayList<>(v.party)){
            if(!ally(v.caster,a,p))continue;
            var old=result.putIfAbsent(a.owner,a);var prior=actors.putIfAbsent(a.actor,a.owner);
            if((old!=null&&(!old.equals(a)||!sameAlly(old,a)))||(prior!=null&&!prior.equals(a.owner)))return null;
        }
        return result;
    }
    private static boolean sameParty(Map<UUID,Ally> a,Map<UUID,Ally> b){
        if(a==null||b==null||!a.equals(b))return false;
        for(var x:a.entrySet())if(!sameAlly(x.getValue(),b.get(x.getKey())))return false;
        return true;
    }
    private static boolean center(Center p,Caster c,V at,int tick){
        return p!=null&&p.evaluator!=null&&p.world==c.root.world()&&p.room==c.room&&at.equals(p.at)&&tick==p.tick
            &&p.loaded&&p.grounded&&p.legal;
    }
    private static boolean sameCenter(Center a,Center b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room;
    }
    private static boolean validHit(View v,int tick){
        var i=v.impact;var a=v.recipient;
        return i!=null&&id(i.id)&&i.event!=null&&i.attacker!=null&&i.attacker!=a.actor&&i.attacker!=v.caster.root.player()
            &&i.victim==a.actor&&i.room==a.room&&i.tick==tick&&i.units>0&&i.strongerProtection>=0&&i.strongerProtection<=100
            &&i.ordinaryDirectHostile&&i.pendingLoss;
    }
    private static boolean sameHit(Impact a,Impact b){
        return a.equals(b)&&a.event==b.event&&a.attacker==b.attacker&&a.victim==b.victim&&a.room==b.room;
    }
    private void clear(){active=null;center=null;until=0;covered.clear();}
    private Result out(Status s){return new Result(s,covered.size(),active==null?-1:until);}
    Result cast(long id,int tick,Phase phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(Status.OFF,0,-1);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||phase==null)return out(Status.INVALID);
        if(id<0||id<=sequence)return out(Status.REPLAY);
        lastTick=tick;sequence=id;
        if(active!=null&&tick>=until)clear();
        if(pending!=null&&tick>pending.due)pending=null;
        if(phase==Phase.AIM&&(pending!=null||tick<ready))return out(Status.NOT_READY);
        if(phase==Phase.FINISH&&(pending==null||tick!=pending.due))return out(Status.NOT_READY);
        if(phase==Phase.DEFEND&&active==null)return out(Status.NO_EFFECT);
        var start=pending;if(phase==Phase.FINISH)pending=null;
        busy=true;
        try {
            var a=host.current(owner,tick,phase);
            if(a==null||!valid(a.caster,tick)){clear();pending=null;return out(Status.STALE);}
            if(active!=null&&!scope(active,a.caster))clear();
            if(start!=null&&!scope(start.caster,a.caster))return out(Status.STALE);
            if(phase==Phase.DEFEND&&active==null)return out(Status.NO_EFFECT);
            if(phase==Phase.AIM&&a.roll!=null&&!goodRoll(a.roll,a.caster,tick))return out(Status.STALE);
            if(phase==Phase.FINISH&&(!sameRoll(start.roll,a.roll)||(a.roll!=null&&!goodRoll(a.roll,a.caster,tick))))
                return out(Status.STALE);
            var at=phase==Phase.DEFEND?center:phase==Phase.FINISH?start.center:a.roll==null?a.caster.feet:a.roll.landing;
            var first=host.center(a.caster,at,tick);
            var roster=phase==Phase.AIM?null:enroll(a,at);
            var b=host.current(owner,tick,phase);
            if(b==null||!valid(b.caster,tick)||!exact(a.caster,b.caster)){clear();return out(Status.STALE);}
            var second=host.center(b.caster,at,tick);
            if(stopped)return out(Status.OFF);
            if(!center(first,a.caster,at,tick)||!center(second,b.caster,at,tick)||!sameCenter(first,second)){
                if(phase==Phase.DEFEND)clear();
                return out(Status.STALE);
            }
            if(phase==Phase.AIM){
                if(!sameRoll(a.roll,b.roll))return out(Status.STALE);
                pending=new Pending(b.caster,b.roll,at,tick+CAST);return out(Status.WINDUP);
            }
            var current=enroll(b,at);
            if(!sameParty(roster,current)){clear();return out(Status.STALE);}
            if(phase==Phase.FINISH){
                if(!sameRoll(start.roll,b.roll)||(b.roll!=null&&!goodRoll(b.roll,b.caster,tick)))return out(Status.STALE);
                if(b.roll!=null){
                    if(usedRoll.size()>=65536){stopped=true;clear();return out(Status.OFF);}
                    usedRoll.add(b.roll.id);
                }
                clear();active=b.caster;center=at;until=tick+LIFE;ready=tick+COOLDOWN;covered.putAll(current);
                return out(Status.COVERED);
            }
            // Passing through any verified out-of-range, withdrawn or displaced state retires that original recipient.
            covered.entrySet().removeIf(x->!current.containsKey(x.getKey())||!sameAlly(x.getValue(),current.get(x.getKey())));
            return defend(a,b,current);
        }catch(RuntimeException unavailable){clear();return out(Status.STALE);}
        finally{busy=false;}
    }
    private Result defend(View a,View b,Map<UUID,Ally> current){
        if(a.recipient==null||b.recipient==null||!id(a.recipient.owner)||!covered.containsKey(a.recipient.owner))
            return out(Status.NO_EFFECT);
        var y=current.get(a.recipient.owner);
        if(!a.recipient.equals(y)||!b.recipient.equals(y)||!sameAlly(a.recipient,y)||!sameAlly(b.recipient,y)
            ||!validHit(a,lastTick)||!validHit(b,lastTick)||!sameHit(a.impact,b.impact))return out(Status.STALE);
        if(decisions.contains(b.impact.id))return out(Status.REPLAY);
        if(decisions.size()>=65536){stopped=true;clear();return out(Status.OFF);}
        decisions.add(b.impact.id);
        var h=b.impact;
        if(h.strongerProtection>=REDUCTION)return out(Status.NO_EFFECT);
        int attenuation=(int)((long)h.units*REDUCTION/100L);
        if(attenuation<=0)return out(Status.NO_EFFECT);
        try {
            var c=host.reduceStrongestOnce(b,new Plan(owner,y,h,REDUCTION,h.units,attenuation,h.units-attenuation));
            if(c==Commit.REFUSED)return out(Status.NO_EFFECT);
            if(c==Commit.APPLIED)return out(Status.REDUCED);
        }catch(RuntimeException ambiguous){/* no further writes after ambiguity */}
        stopped=true;clear();return out(Status.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){stopped=true;pending=null;clear();}}
}
