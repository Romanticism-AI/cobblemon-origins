package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Objects;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** F002 private radial Sing. No native callback, damage, taunt, threat, or sleep writer installed. */
final class IgglybuffSing {
    private static final String STAGE_II="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    private static final int MAX_ADJUDICATED_INPUTS=1024;
    enum Affinity { NORMAL, FAIRY, OTHER }
    enum Kind { CONTROLLED_HOSTILE, OTHER_HOSTILE, ALLY, PLAYER }
    enum Outcome { OFF, BUSY, INVALID, REPLAY, INELIGIBLE, STALE, COOLDOWN, EMPTY, REFUSED, EXHAUSTED, SUNG }

    /** Private fixture values only; separate balance review is needed. */
    record Rules(double radius,double elevation,int sleepTicks,int cooldownTicks) {
        boolean valid(){return Double.isFinite(radius)&&radius>=1&&radius<=12
            &&Double.isFinite(elevation)&&elevation>=.5&&elevation<=6
            &&sleepTicks>=1&&sleepTicks<=200&&cooldownTicks>=1&&cooldownTicks<=1200;}
    }
    record Actor(Read read,PlayerClass role,Affinity affinity,UUID boundSpecimen,Object activeBond,Object room,
                 V center,Object input) {
        boolean same(Actor b){
            return b!=null&&read.same(b.read)&&role==b.role&&affinity==b.affinity
                &&Objects.equals(boundSpecimen,b.boundSpecimen)&&activeBond==b.activeBond
                &&room==b.room&&Objects.equals(center,b.center)&&input==b.input;
        }
    }
    /** Live server-owned hostile classifications and verified loaded collider line of sight; never packet-derived. */
    record Target(Object nativeTarget,UUID id,Object room,Kind kind,Body body,V anchor,boolean permitsSleep,
                  boolean loaded,boolean visible) {
        boolean same(Target b){
            return b!=null&&nativeTarget==b.nativeTarget&&Objects.equals(id,b.id)&&room==b.room&&kind==b.kind
                &&Objects.equals(body,b.body)&&Objects.equals(anchor,b.anchor)
                &&permitsSleep==b.permitsSleep&&loaded==b.loaded&&visible==b.visible;
        }
    }
    record Snapshot(Actor caster,List<Target> subjects,boolean complete) {
        Snapshot {if(subjects!=null)subjects=List.copyOf(subjects);}
    }
    record Pulse(Actor caster,List<Target> uniqueTargets,int sleepTicks) {
        Pulse {uniqueTargets=List.copyOf(uniqueTargets);}
    }
    interface Host {
        /** Return a complete read of the signed radius rather than a nearest-N capped list. */
        Snapshot current();
        /** Reconfirm the exact admitted caster, scope, complete eligible set and live immunities, then
         * apply this single isolated native sleep batch or write nothing. No stagger, damage, threat,
         * taunt, party status, loot or break-on-damage semantics should be inferred from this call.
         */
        boolean commitSleep(Pulse expected);
    }

    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final Rules rules;
    private final Thread thread=Thread.currentThread();
    private final IdentityHashMap<Object,Boolean> tried=new IdentityHashMap<>();
    private boolean revoked,busy;
    private int lastTick=-1,readyAt;
    private long sequence=-1;

    private IgglybuffSing(RootBondPolicy roots,Object server,UUID account,Rules rules){
        this.roots=roots;this.server=server;this.account=account;this.rules=rules;
    }
    static IgglybuffSing candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account,Rules rule,
                                      Path stageII)throws IOException {
        if(!enabled)return new IgglybuffSing(null,null,null,null);
        if(roots==null||server==null||!real(account)||rule==null||!rule.valid()||stageII==null)
            throw new IllegalArgumentException("exact F002 rehearsal scope required");
        if(!STAGE_II.equals(RootBondPolicy.digest(stageII)))throw new IOException("unreviewed F002 catalogue");
        return new IgglybuffSing(roots,server,account,rule);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0L,0L));}
    private boolean eligible(Actor a,int tick){
        if(a==null||a.read==null||a.read.server()!=server||!account.equals(a.read.account())||a.role!=PlayerClass.PRIEST
            ||(a.affinity!=Affinity.NORMAL&&a.affinity!=Affinity.FAIRY)||!real(a.boundSpecimen)||a.activeBond==null
            ||a.room==null||a.center==null||!a.center.valid()||a.input==null
            ||!"cobblemon:igglybuff".equals(a.read.species()))return false;
        var rooted=roots.assess(a.role,tick,a.boundSpecimen,a.read,a.read);
        return rooted.reason()==Reason.BASE_ELIGIBLE&&"F002".equals(rooted.family());
    }
    private List<Target> select(Snapshot s){
        if(s==null||!s.complete||s.subjects==null)return null;
        var unique=new HashMap<UUID,Target>();
        var objects=new IdentityHashMap<Object,UUID>();
        var a=s.caster;
        for(var h:s.subjects){
            if(h==null||h.nativeTarget==null||!real(h.id)||h.room==null||h.kind==null)return null;
            var prev=unique.putIfAbsent(h.id,h);
            var equivalent=objects.putIfAbsent(h.nativeTarget,h.id);
            if((prev!=null&&!prev.same(h))||(equivalent!=null&&!equivalent.equals(h.id)))return null;
        }
        List<Target> picked=new ArrayList<>();
        for(var target:unique.values()){
            if(target.kind!=Kind.CONTROLLED_HOSTILE||target.room!=a.room||!target.permitsSleep||!target.loaded||!target.visible
                ||target.nativeTarget==a.read.player()||target.nativeTarget==a.read.pokemon()
                ||target.id().equals(account)||target.id().equals(a.boundSpecimen)||target.body==null
                ||!target.body.includes(target.anchor))continue;
            var n=target.anchor;
            double dx=n.x()-a.center.x(),dz=n.z()-a.center.z(),dy=n.y()-a.center.y();
            if(dx*dx+dz*dz<=rules.radius*rules.radius&&Math.abs(dy)<=rules.elevation)picked.add(target);
        }
        picked.sort((a0,b0)->a0.id.compareTo(b0.id));
        return picked;
    }
    private static boolean same(List<Target> a,List<Target> b){
        if(a==null||b==null||a.size()!=b.size())return false;
        for(int i=0;i<a.size();i++)if(!a.get(i).same(b.get(i)))return false;
        return true;
    }

    Outcome cast(long id,int tick,Host host){
        if(revoked||roots==null||Thread.currentThread()!=thread)return Outcome.OFF;
        if(busy)return Outcome.BUSY;
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-Math.max(rules.cooldownTicks(),rules.sleepTicks())||host==null)
            return Outcome.INVALID;
        if(id<0||id<=sequence)return Outcome.REPLAY;
        sequence=id;lastTick=tick;busy=true;
        try{
            var a=host.current();
            if(a==null||!eligible(a.caster,tick))return Outcome.INELIGIBLE;
            if(tried.containsKey(a.caster.input))return Outcome.REPLAY;
            if(tried.size()>=MAX_ADJUDICATED_INPUTS)return Outcome.EXHAUSTED;
            var first=select(a);
            if(first==null)return Outcome.INVALID;
            var b=host.current();
            if(b==null||!eligible(b.caster,tick)||!a.caster.same(b.caster))return Outcome.STALE;
            var second=select(b);
            if(!same(first,second))return Outcome.STALE;
            tried.put(b.caster.input,Boolean.TRUE);
            if(second.isEmpty())return Outcome.EMPTY;
            if(tick<readyAt)return Outcome.COOLDOWN;
            if(revoked||!host.commitSleep(new Pulse(b.caster,second,rules.sleepTicks)))return Outcome.REFUSED;
            readyAt=tick+rules.cooldownTicks;return Outcome.SUNG;
        }catch(RuntimeException|LinkageError ambiguous){
            revoked=true;return Outcome.OFF;
        }finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==thread)revoked=true;}
}
