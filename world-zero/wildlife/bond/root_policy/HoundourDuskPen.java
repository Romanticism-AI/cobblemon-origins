package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
import static origins.partybond.root.PidgeyKeenEye.Body;

/** Exact Stage II agent-reviewed F075 virtual pen and optional Second Call. No native writer. */
final class HoundourDuskPen {
    static final String STAGE="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int LIFETIME=80,COOLDOWN=220,RELOCATE_COST=20;
    static final double RANGE=9,RADIUS=3,SHIFT=2;
    enum Affinity { FIRE,DARK,OTHER }
    enum Tier { NORMAL,ELITE,BOSS }
    enum Outcome { OFF,REPLAY,INVALID,UNAVAILABLE,STALE,COOLDOWN,CAST,SHIFTED,NO_PEN,NOT_ELIGIBLE,ALREADY_HIT,REFUSED,HIT }
    enum Applied { APPLIED,NOT_APPLIED,UNCERTAIN }
    record Gear(UUID owner,UUID instance,String key,String slot,int grade,String evidence,String generation,boolean authenticatedEquipped) {
        boolean valid(UUID account){return account.equals(owner)&&real(instance)&&"origins_signature:f075/pursuit_horn".equals(key)&&"Relic".equals(slot)&&grade==3
            &&pin(evidence)&&pin(generation)&&authenticatedEquipped;}
    }
    record Actor(Read root,PlayerClass role,Affinity affinity,UUID specimen,Object bond,Object encounter,
                 V eye,boolean alive,boolean adventure,boolean outsideEntryProtection,Gear gear) {
        boolean same(Actor b){return b!=null&&root!=null&&root.same(b.root)&&role==b.role&&affinity==b.affinity
            &&Objects.equals(specimen,b.specimen)&&bond==b.bond&&encounter==b.encounter&&Objects.equals(eye,b.eye)
            &&alive==b.alive&&adventure==b.adventure&&outsideEntryProtection==b.outsideEntryProtection&&Objects.equals(gear,b.gear);}
    }
    record Aim(Actor actor,V center,Object completedAction,boolean trustedCompletion,boolean loaded,boolean clearRay,boolean legalGround) {
        boolean same(Aim b){return b!=null&&actor.same(b.actor)&&Objects.equals(center,b.center)
             &&completedAction==b.completedAction&&trustedCompletion==b.trustedCompletion&&loaded==b.loaded&&clearRay==b.clearRay&&legalGround==b.legalGround;}
    }
    record EntryHit(Actor actor,Object target,UUID targetId,Body body,V point,Object entrance,
                    Tier tier,boolean controlledHostile,boolean slowSusceptible,boolean loaded,boolean clearRay,boolean firstEntry) {
        boolean same(EntryHit b){return b!=null&&actor.same(b.actor)&&target==b.target&&Objects.equals(targetId,b.targetId)
            &&Objects.equals(body,b.body)&&Objects.equals(point,b.point)&&entrance==b.entrance&&tier==b.tier
            &&controlledHostile==b.controlledHostile&&slowSusceptible==b.slowSusceptible&&loaded==b.loaded&&clearRay==b.clearRay&&firstEntry==b.firstEntry;}
    }
    record Effect(int damageBasisPoints,int slowPercent,int slowTicks) {}
    interface Host {
        Aim aim();
        EntryHit entry();
        /** Atomic exact current verification and application of Fire hit + eligible slow, or neither. */
        Applied apply(EntryHit exact,Effect proposed);
    }
    private final RootBondPolicy roots;private final Object server;private final UUID account;
    private final Thread thread=Thread.currentThread();
    private final IdentityHashMap<Object,UUID> targets=new IdentityHashMap<>();
    private final HashMap<UUID,Object> ids=new HashMap<>();
    private Actor original;private V center;private int expiry,ready=-1,last=-1;
    private boolean shifted,revoked,busy;private long sequence=-1;
    private HoundourDuskPen(RootBondPolicy r,Object s,UUID a){roots=r;server=s;account=a;}
    static HoundourDuskPen candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account,Path catalog)throws IOException{
        if(!enabled)return new HoundourDuskPen(null,null,null);
        if(roots==null||server==null||!real(account)||catalog==null)throw new IllegalArgumentException("private F075 scope");
        if(!STAGE.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F075 catalog");
        return new HoundourDuskPen(roots,server,account);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private static boolean pin(String s){return s!=null&&s.matches("[0-9a-f]{64}");}
    private boolean valid(Actor a,int tick){
        if(a==null||a.root==null||a.root.server()!=server||!account.equals(a.root.account())||a.role!=PlayerClass.HUNTER
            ||(a.affinity!=Affinity.FIRE&&a.affinity!=Affinity.DARK)||!real(a.specimen)||a.bond==null||a.encounter==null
            ||a.eye==null||!a.eye.valid()||!a.alive||!a.adventure||!a.outsideEntryProtection
            ||!"cobblemon:houndour".equals(a.root.species()))return false;
        var d=roots.assess(a.role,tick,a.specimen,a.root,a.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F075".equals(d.family());
    }
    private boolean scope(Actor a){
        if(original==null||a==null||a.root==null)return false;
        var r=original.root;var q=a.root;
        return r.server()==q.server()&&r.world()==q.world()&&r.player()==q.player()&&r.session()==q.session()
            &&r.party()==q.party()&&r.pokemon()==q.pokemon()&&Objects.equals(original.specimen,a.specimen)
            &&original.affinity==a.affinity&&original.bond==a.bond&&original.encounter==a.encounter;
    }
    private Outcome begin(long seq,int tick,Host h){
        if(revoked||roots==null||Thread.currentThread()!=thread||busy)return Outcome.OFF;
        if(h==null||tick<0||tick<last||tick>Integer.MAX_VALUE-COOLDOWN)return Outcome.INVALID;
        if(seq<0||seq<=sequence)return Outcome.REPLAY;
        sequence=seq;last=tick;busy=true;
        if(original!=null&&tick>=expiry)clear();
        return null;
    }
    private void clear(){original=null;center=null;targets.clear();ids.clear();shifted=false;}
    private boolean aim(Aim a,int tick){
        return a!=null&&valid(a.actor,tick)&&a.center!=null&&a.center.valid()&&a.completedAction!=null&&a.trustedCompletion&&a.loaded&&a.clearRay&&a.legalGround
            &&a.actor.eye.distance2(a.center)<=RANGE*RANGE;
    }
    Outcome cast(long seq,int tick,Host host){
        var b=begin(seq,tick,host);if(b!=null)return b;
        try{
            var a=host.aim();var c=host.aim();
            if(!aim(a,tick)||!aim(c,tick)||!a.same(c))return Outcome.STALE;
            if(tick<ready)return Outcome.COOLDOWN;
            clear();original=c.actor;center=c.center;expiry=tick+LIFETIME;ready=tick+COOLDOWN;
            return Outcome.CAST;
        }catch(RuntimeException|LinkageError uncertain){revoked=true;clear();return Outcome.OFF;}
        finally{busy=false;}
    }
    Outcome relocate(long seq,int tick,Host host){
        var b=begin(seq,tick,host);if(b!=null)return b;
        try{
            if(original==null)return Outcome.NO_PEN;
            var a=host.aim();var c=host.aim();
            if(!aim(a,tick)||!aim(c,tick)||!a.same(c))return Outcome.STALE;
            if(!scope(c.actor)){clear();return Outcome.STALE;}
            Gear gear=original.gear;
            if(shifted||expiry-tick<=RELOCATE_COST||gear==null||!gear.valid(account)||!gear.equals(c.actor.gear)
               ||center.distance2(c.center)>SHIFT*SHIFT||center.equals(c.center))return Outcome.NOT_ELIGIBLE;
            center=c.center;expiry-=RELOCATE_COST;shifted=true; // retains all original target immunities.
            return Outcome.SHIFTED;
        }catch(RuntimeException|LinkageError uncertain){revoked=true;clear();return Outcome.OFF;}
        finally{busy=false;}
    }
    private boolean hit(EntryHit h,int tick){
        return h!=null&&valid(h.actor,tick)&&scope(h.actor)&&h.controlledHostile&&h.firstEntry&&h.loaded&&h.clearRay
            &&h.tier!=null&&h.target!=null&&h.target!=h.actor.root.player()&&h.target!=h.actor.root.pokemon()
            &&real(h.targetId)&&!h.targetId.equals(account)&&!h.targetId.equals(h.actor.specimen)&&h.entrance!=null
            &&h.body!=null&&h.body.includes(h.point)&&center.distance2(h.point)<=RADIUS*RADIUS;
    }
    Outcome entry(long seq,int tick,Host host){
        var b=begin(seq,tick,host);if(b!=null)return b;
        try{
            if(original==null)return Outcome.NO_PEN;
            var a=host.entry();var c=host.entry();
            if(a!=null&&c!=null&&a.actor.same(c.actor)&&(!valid(c.actor,tick)||!scope(c.actor))){clear();return Outcome.STALE;}
            if(!hit(a,tick)||!hit(c,tick)||!a.same(c))return Outcome.NOT_ELIGIBLE;
            if(ids.containsKey(c.targetId)||targets.containsKey(c.target))return Outcome.ALREADY_HIT;
            if(ids.size()>=256){revoked=true;clear();return Outcome.OFF;}
            // Reserve before the external native write; no retry on ambiguous application.
            ids.put(c.targetId,c.target);targets.put(c.target,c.targetId);
            boolean slow=c.slowSusceptible&&c.tier!=Tier.BOSS;
            var e=new Effect(6500,slow?(c.tier==Tier.NORMAL?20:10):0,slow?(c.tier==Tier.NORMAL?40:20):0);
            Applied result=host.apply(c,e);
            if(result==Applied.APPLIED)return Outcome.HIT;
            if(result==Applied.NOT_APPLIED)return Outcome.REFUSED;
            revoked=true;clear();return Outcome.OFF;
        }catch(RuntimeException|LinkageError uncertain){revoked=true;clear();return Outcome.OFF;}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==thread){clear();revoked=true;}}
}
