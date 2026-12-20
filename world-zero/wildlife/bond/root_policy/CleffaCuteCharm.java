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
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F011 targeted personal mitigation, not a globally protective aura, heal, or enemy mind control. */
final class CleffaCuteCharm {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Affinity { FAIRY, OTHER }
    enum Kind { CONTROLLED_NORMAL, BOSS, PLAYER, ALLY, OTHER }
    enum State { OFF, INVALID, REPLAY, STALE, EMPTY, COOLDOWN, ARMED, NO_EFFECT, SETTLED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Rules(double radius,double vertical,int lifetime,int cooldown) {
        boolean valid(){
            return Double.isFinite(radius)&&radius>=1&&radius<=24&&Double.isFinite(vertical)&&vertical>0&&vertical<=8
                &&lifetime>=1&&lifetime<=400&&cooldown>=1&&cooldown<=400;
        }
    }
    record Guardian(UUID owner,Object session,Object revision,Object roleGrant) {}
    record Caster(Read root,Guardian guardian,Affinity affinity,UUID cleffa,Object bond,Object room,V eye,boolean living) {}
    record Foe(UUID id,Object nativeEntity,Object room,Kind kind,V contact,Body body,boolean living,
               boolean loaded,boolean clearRay) {}
    /** Independently sampled provenance for charm eligibility; not supplied by client or assumed from entity type. */
    record Eligibility(UUID id,Object entity,Object evaluator,Object room,int tick,boolean eligible) {}
    record Pulse(Caster caster,boolean complete,List<Foe> foes) {}
    record Hit(UUID id,Object action,UUID attackerId,Object attacker,UUID victimId,Object victim,Object room,int tick,
               boolean direct,boolean pendingOrdinaryDamage) {}
    record Defense(Caster caster,Foe foe,Hit hit) {}
    record Result(State state,int enrolled,int expires) {}
    interface Host {
        Pulse pulse(UUID owner,int tick);
        Defense defense(UUID owner,int tick);
        boolean provisionalGuardian(Guardian exact);
        Eligibility charmEligibility(Foe exact,int tick);
        /** Single atomic claim for this ordinary pending hit to this exact caster only.
         * No amount is provided: reviewed formulas and real native integration are separate.
         */
        Commit applyPersonalMitigationOnce(Defense exact);
    }

    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Rules rules;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> terminal=new HashSet<>();
    private record Selected(Foe foe,Eligibility attestation) {}
    private Map<UUID,Selected> targets=Map.of();
    private Caster original;
    private boolean stopped,busy;
    private int lastTick=-1,expires,ready;
    private long sequence=-1;

    private CleffaCuteCharm(RootBondPolicy roots,Object server,UUID owner,Rules rules,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.rules=rules;this.host=host;
    }
    static CleffaCuteCharm candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Rules rules,
                                       Host host,Path source)throws IOException {
        if(!on)return new CleffaCuteCharm(null,null,null,null,null);
        if(roots==null||server==null||!real(owner)||rules==null||!rules.valid()||host==null||source==null)
            throw new IllegalArgumentException("missing F011 private scope");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F011");
        return new CleffaCuteCharm(roots,server,owner,rules,host);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private boolean valid(Caster c,int tick) {
        if(c==null||c.root==null||c.root.server()!=server||!owner.equals(c.root.account())||c.guardian==null
            ||!owner.equals(c.guardian.owner)||c.guardian.session!=c.root.session()||c.guardian.revision==null
            ||c.guardian.roleGrant==null||!host.provisionalGuardian(c.guardian)||c.affinity!=Affinity.FAIRY
            ||!real(c.cleffa)||c.bond==null||c.room==null||!c.living||c.eye==null||!c.eye.valid()
            ||!"cobblemon:cleffa".equals(c.root.species()))return false;
        var decision=roots.assess(null,tick,c.cleffa,c.root,c.root);
        return decision.reason()==Reason.BASE_ELIGIBLE&&"F011".equals(decision.family());
    }
    private static boolean scope(Caster a,Caster b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.cleffa.equals(b.cleffa)
            &&a.guardian.revision==b.guardian.revision&&a.guardian.roleGrant==b.guardian.roleGrant
            &&a.room==b.room&&a.bond==b.bond&&a.affinity==b.affinity;
    }
    private static boolean exact(Caster a,Caster b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private boolean validFoe(Caster c,Foe f){
        return f!=null&&real(f.id)&&f.nativeEntity!=null&&f.nativeEntity!=c.root.player()&&f.nativeEntity!=c.root.pokemon()
            &&!f.id.equals(owner)&&!f.id.equals(c.cleffa)&&f.room==c.room&&f.kind==Kind.CONTROLLED_NORMAL
            &&f.living&&f.loaded&&f.clearRay&&f.body!=null&&f.body.includes(f.contact)
            &&Math.abs(c.eye.y()-f.contact.y())<=rules.vertical&&c.eye.distance2(f.contact)<=rules.radius*rules.radius;
    }
    private static boolean sameFoe(Foe a,Foe b){
        return a.equals(b)&&a.nativeEntity==b.nativeEntity&&a.room==b.room;
    }
    private Eligibility eligible(Foe f,int tick){
        var e=host.charmEligibility(f,tick);
        return e!=null&&e.evaluator!=null&&e.evaluator!=f.nativeEntity&&f.id.equals(e.id)
            &&f.nativeEntity==e.entity&&f.room==e.room&&e.tick==tick&&e.eligible?e:null;
    }
    private Map<UUID,Selected> roster(Pulse p,int tick){
        if(!p.complete||p.foes==null)return null;
        var selected=new TreeMap<UUID,Foe>();
        var actors=new IdentityHashMap<Object,UUID>();
        for(var f:new ArrayList<>(p.foes)){
            if(!validFoe(p.caster,f))continue;
            var previous=selected.putIfAbsent(f.id,f);
            if(previous!=null&&!sameFoe(previous,f))return null;
            var seen=actors.putIfAbsent(f.nativeEntity,f.id);
            if(seen!=null&&!seen.equals(f.id))return null;
        }
        var accepted=new TreeMap<UUID,Selected>();
        for(var f:selected.values()){
            var e=eligible(f,tick);
            if(e!=null)accepted.put(f.id,new Selected(f,e));
        }
        return accepted;
    }
    private static boolean sameEligibility(Eligibility a,Eligibility b){
        return a==null||b==null?a==b:a.equals(b)&&a.evaluator==b.evaluator&&a.entity==b.entity&&a.room==b.room;
    }
    private static boolean sameRosters(Map<UUID,Selected> a,Map<UUID,Selected> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var entry:a.entrySet()){
            var x=entry.getValue();var y=b.get(entry.getKey());
            if(!sameFoe(x.foe,y.foe)||!sameEligibility(x.attestation,y.attestation))return false;
        }
        return true;
    }
    private boolean validHit(Defense d,int tick){
        var h=d.hit;
        return h!=null&&real(h.id)&&h.action!=null&&h.attacker==d.foe.nativeEntity&&d.foe.id.equals(h.attackerId)
            &&owner.equals(h.victimId)&&h.victim==d.caster.root.player()&&h.room==d.caster.room
            &&h.tick==tick&&h.direct&&h.pendingOrdinaryDamage;
    }
    private static boolean sameHit(Hit a,Hit b){
        return a.equals(b)&&a.action==b.action&&a.attacker==b.attacker&&a.victim==b.victim&&a.room==b.room;
    }
    private void clear(){original=null;targets=Map.of();expires=0;}
    private Result out(State s){return new Result(s,targets.size(),original==null?-1:expires);}
    Result cast(long id,int tick){return run(id,tick,true);}
    Result mitigate(long id,int tick){return run(id,tick,false);}
    private Result run(long id,int tick,boolean cast){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,-1);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-Math.max(rules.cooldown,rules.lifetime))return out(State.INVALID);
        if(id<0||id<=sequence)return out(State.REPLAY);
        lastTick=tick;sequence=id;
        if(original!=null&&tick>=expires)clear();
        busy=true;
        try{return cast?arm(tick):defend(tick);}
        catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    private Result arm(int tick){
        var a=host.pulse(owner,tick);
        if(a==null||!valid(a.caster,tick)){clear();return out(State.STALE);}
        var first=roster(a,tick);
        var b=host.pulse(owner,tick);
        if(b==null||!valid(b.caster,tick)||!exact(a.caster,b.caster)){clear();return out(State.STALE);}
        if(original!=null&&!scope(original,b.caster))clear();
        var second=roster(b,tick);
        if(stopped)return out(State.OFF);
        if(!sameRosters(first,second))return out(State.STALE);
        if(tick<ready)return out(State.COOLDOWN);
        if(second.isEmpty())return out(State.EMPTY);
        original=b.caster;targets=Map.copyOf(second);expires=tick+rules.lifetime;ready=tick+rules.cooldown;
        return out(State.ARMED);
    }
    private Result defend(int tick){
        if(original==null)return out(State.NO_EFFECT);
        var a=host.defense(owner,tick);
        if(a==null||!valid(a.caster,tick)||!scope(original,a.caster)){clear();return out(State.STALE);}
        if(!validFoe(a.caster,a.foe)||!validHit(a,tick))return out(State.NO_EFFECT);
        var selected=targets.get(a.foe.id);
        if(selected==null||selected.foe.nativeEntity!=a.foe.nativeEntity)return out(State.NO_EFFECT);
        if(terminal.contains(a.hit.id))return out(State.REPLAY);
        if(terminal.size()>=65536){clear();stopped=true;return out(State.OFF);}
        terminal.add(a.hit.id); // one terminal evaluation even if second read disagrees
        var first=eligible(a.foe,tick);
        var b=host.defense(owner,tick);
        if(b==null||!valid(b.caster,tick)||!exact(a.caster,b.caster)){clear();return out(State.STALE);}
        if(!validFoe(b.caster,b.foe)||!validHit(b,tick)||!sameFoe(a.foe,b.foe)||!sameHit(a.hit,b.hit))return out(State.STALE);
        var second=eligible(b.foe,tick);
        if(stopped)return out(State.OFF);
        if(!sameEligibility(first,second))return out(State.STALE);
        if(second==null)return out(State.NO_EFFECT);
        try{
            var status=host.applyPersonalMitigationOnce(b);
            if(status==Commit.APPLIED)return out(State.SETTLED);
            if(status==Commit.REFUSED)return out(State.NO_EFFECT);
        }catch(RuntimeException unknown){/* cannot replay an ambiguous mutation */}
        clear();stopped=true;return out(State.UNKNOWN);
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
