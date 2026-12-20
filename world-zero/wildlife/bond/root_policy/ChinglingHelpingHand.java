package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** Private F010 Helping Hand (group offense only); no Heal Bell, Ward, balance percentage, or native hook. */
final class ChinglingHelpingHand {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Affinity { PSYCHIC, OTHER }
    enum State { OFF, INVALID, REPLAY, STALE, EMPTY, COOLDOWN, ARMED, NO_GRANT, APPLIED, REFUSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Rules(double radius,int window,int cooldown) {
        boolean valid(){return Double.isFinite(radius)&&radius>=1&&radius<=24&&window>=1&&window<=400&&cooldown>=1&&cooldown<=400;}
    }
    record Caster(Read root,PlayerClass role,Affinity affinity,UUID chingling,Object bond,Object group,Object room,
                  Object profileRevision,V eye,boolean living) {}
    record Ally(UUID account,Object actor,Object session,Object group,Object room,Object consentRevision,
               V aim,boolean authenticated,boolean conscious,boolean consent,boolean loaded,boolean visible) {}
    record Pulse(Caster caster,boolean complete,List<Ally> allies) {}
    /** Independently verified native action; never from commands or client declarations. */
    record Attack(UUID id,Object identity,UUID owner,Object attacker,Object target,UUID targetId,Object room,
                  int tick,boolean pendingDirect,boolean controlledPveHostile,boolean loaded,boolean visible) {}
    record Use(Caster caster,Ally ally,Attack attack) {}
    record Result(State state,int allies,int expires) {}
    interface Host {
        Pulse readPulse(UUID owner,int tick);
        Use readUse(UUID owner,int tick);
        /** Atomic native-action claim shared across all Helping Hand sources; no heals, PvP, or second damage event. */
        Commit settleGroupOffenseOnce(Use exact);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final Map<UUID,Ally> grants=new HashMap<>();
    private final HashSet<UUID> terminal=new HashSet<>();
    private Caster original;
    private int tickBefore=-1,expires,readyAt;
    private long sequence=-1;
    private boolean stopped,busy;

    private ChinglingHelpingHand(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static ChinglingHelpingHand candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Rules rules,
                                            Host host,Path source)throws IOException{
        if(!on)return new ChinglingHelpingHand(null,null,null,null,null);
        if(roots==null||server==null||!real(owner)||rules==null||!rules.valid()||host==null||source==null)
            throw new IllegalArgumentException("missing F010 private scope");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F010");
        return new ChinglingHelpingHand(roots,server,owner,rules,host);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean valid(Caster c,int tick){
        if(c==null||c.root==null||c.root.server()!=server||!owner.equals(c.root.account())
            ||c.role!=PlayerClass.PRIEST||c.affinity!=Affinity.PSYCHIC||!real(c.chingling)||c.bond==null
            ||c.group==null||c.room==null||c.profileRevision==null||c.eye==null||!c.eye.valid()
            ||!c.living||!"cobblemon:chingling".equals(c.root.species()))return false;
        var decision=roots.assess(c.role,tick,c.chingling,c.root,c.root);
        return decision.reason()==Reason.BASE_ELIGIBLE&&"F010".equals(decision.family());
    }
    private static boolean scope(Caster a,Caster b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.chingling.equals(b.chingling)
            &&a.role==b.role&&a.affinity==b.affinity&&a.bond==b.bond&&a.profileRevision==b.profileRevision
            &&a.group==b.group&&a.room==b.room;
    }
    private static boolean exact(Caster a,Caster b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private boolean ally(Caster c,Ally a){
        return a!=null&&real(a.account)&&!owner.equals(a.account)&&a.actor!=null&&a.actor!=c.root.player()
            &&a.actor!=c.root.pokemon()&&a.session!=null&&a.group==c.group&&a.room==c.room&&a.consentRevision!=null
            &&a.authenticated&&a.conscious&&a.consent&&a.loaded&&a.visible&&a.aim!=null&&a.aim.valid()
            &&c.eye.distance2(a.aim)<=rules.radius*rules.radius;
    }
    private static boolean matchAlly(Ally a,Ally b){
        return a.account.equals(b.account)&&a.actor==b.actor&&a.session==b.session&&a.group==b.group
            &&a.room==b.room&&a.consentRevision==b.consentRevision;
    }
    private Map<UUID,Ally> eligible(Pulse p){
        if(!p.complete||p.allies==null)return null;
        var found=new HashMap<UUID,Ally>();
        for(Ally a:new ArrayList<>(p.allies)){
            if(!ally(p.caster,a))continue;
            var prior=found.putIfAbsent(a.account,a);
            if(prior!=null&&(!matchAlly(prior,a)||!prior.equals(a)))return null;
        }
        var nativeActors=new java.util.IdentityHashMap<Object,UUID>();
        for(var a:found.values())if(nativeActors.put(a.actor,a.account)!=null)return null;
        return found;
    }
    private boolean sameRoster(Map<UUID,Ally> a,Map<UUID,Ally> b){
        if(a==null||b==null||!a.equals(b))return false;
        for(var entry:a.entrySet())if(!matchAlly(entry.getValue(),b.get(entry.getKey())))return false;
        return true;
    }
    private boolean validAttack(Use u,int tick) {
        var h=u.attack;
        return h!=null&&real(h.id)&&h.identity!=null&&u.ally.account.equals(h.owner)&&h.attacker==u.ally.actor
            &&h.target!=null&&h.target!=h.attacker&&h.target!=u.caster.root.player()&&h.target!=u.caster.root.pokemon()
            &&real(h.targetId)&&!h.targetId.equals(owner)&&!h.targetId.equals(h.owner)&&!grants.containsKey(h.targetId)
            &&h.room==u.caster.room&&h.tick==tick&&h.pendingDirect&&h.controlledPveHostile&&h.loaded&&h.visible;
    }
    private static boolean sameAttack(Attack a,Attack b){
        return a.equals(b)&&a.identity==b.identity&&a.attacker==b.attacker&&a.target==b.target&&a.room==b.room;
    }
    private Result out(State s){return new Result(s,grants.size(),original==null?-1:expires);}
    private void clear(){grants.clear();original=null;expires=0;}
    Result cast(long id,int tick){return run(id,tick,true);}
    Result apply(long id,int tick){return run(id,tick,false);}
    private Result run(long id,int tick,boolean cast){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,-1);
        if(tick<0||tick<tickBefore||tick>Integer.MAX_VALUE-Math.max(rules.window,rules.cooldown))return out(State.INVALID);
        if(id<0||id<=sequence)return out(State.REPLAY);
        sequence=id;tickBefore=tick;
        if(original!=null&&tick>=expires)clear();
        busy=true;
        try{return cast?arm(tick):take(tick);}
        catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    private Result arm(int tick){
        var a=host.readPulse(owner,tick);
        var first=a!=null&&valid(a.caster,tick)?eligible(a):null;
        var b=host.readPulse(owner,tick);
        if(stopped)return out(State.OFF);
        if(a==null||b==null||!valid(a.caster,tick)||!valid(b.caster,tick)||!exact(a.caster,b.caster)){
            clear();return out(State.STALE);
        }
        if(original!=null&&!scope(original,b.caster))clear();
        var second=eligible(b);
        if(!sameRoster(first,second))return out(State.STALE);
        if(tick<readyAt)return out(State.COOLDOWN);
        if(second.isEmpty())return out(State.EMPTY);
        clear();original=b.caster;grants.putAll(second);expires=tick+rules.window;readyAt=tick+rules.cooldown;
        return out(State.ARMED);
    }
    private Result take(int tick){
        if(original==null)return out(State.NO_GRANT);
        var a=host.readUse(owner,tick);
        var b=host.readUse(owner,tick);
        if(stopped)return out(State.OFF);
        if(a==null||b==null||!valid(a.caster,tick)||!valid(b.caster,tick)||!exact(a.caster,b.caster)||!scope(original,b.caster)){
            clear();return out(State.STALE);
        }
        if(a.ally==null||b.ally==null||!real(a.ally.account))return out(State.INVALID);
        var grant=grants.get(a.ally.account);
        if(grant==null)return out(State.NO_GRANT);
        if(!ally(a.caster,a.ally)||!ally(b.caster,b.ally)||!matchAlly(grant,a.ally)||!matchAlly(a.ally,b.ally)
            ||!a.ally.equals(b.ally)){
            grants.remove(a.ally.account);return out(State.STALE);
        }
        if(!validAttack(a,tick)||!validAttack(b,tick)||!sameAttack(a.attack,b.attack))return out(State.INVALID);
        if(terminal.contains(b.attack.id))return out(State.REPLAY);
        if(terminal.size()>=65536){clear();stopped=true;return out(State.OFF);}
        terminal.add(b.attack.id);
        grants.remove(b.ally.account); // only one offense per ally per cast, even on ambiguous callback
        try {
            var state=host.settleGroupOffenseOnce(b);
            if(state==Commit.APPLIED)return out(State.APPLIED);
            if(state==Commit.REFUSED)return out(State.REFUSED);
        }catch(RuntimeException uncertain){/* no replay after ambiguous mutation */}
        clear();stopped=true;return out(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
