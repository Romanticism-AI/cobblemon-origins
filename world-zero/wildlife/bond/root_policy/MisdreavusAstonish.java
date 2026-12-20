package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F015 Astonish. Exact contact/rear classification only; no damage coefficient writer. */
final class MisdreavusAstonish {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int COOLDOWN=100;
    static final double RANGE=3.0;
    enum Tier { NORMAL, REAR }
    enum State { OFF, INVALID, REPLAY, STALE, COOLDOWN, SETTLED, REFUSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    enum TargetKind { CONTROLLED_HOSTILE, PLAYER, ALLY, ENVIRONMENT, OTHER }
    enum Source { ASTONISH, OTHER }
    record Hit(UUID id,Object nativeAction,Source source,Object actor,Object target,UUID targetId,Object room,int tick,
               boolean pendingDirect) {}
    record Contact(Object evaluator,Object action,Object actor,Object target,UUID targetId,Object room,
                   int tick,V impact,boolean loaded,boolean clear,boolean firstHostile) {}
    record Frame(Read root,PlayerClass role,boolean ghostAffinity,UUID misdreavus,Object bond,Object life,Object profile,
                 Object room,V feet,V eye,V targetFeet,Body targetBody,double facingX,double facingZ,
                 TargetKind targetKind,boolean livingTarget,Hit hit) {}
    record Plan(UUID owner,Hit hit,Contact contact,Tier tier) {}
    record Result(State state,Tier tier) {}
    interface Host {
        Frame current(UUID owner,int tick);
        /** Native authoritative first-contact/collider query, resolved separately from pending action. */
        Contact trace(Frame exact,int tick);
        /** Claim/reclassify exactly this pending Ghost attack once; no additional hit or buff. */
        Commit settleAstonishOnce(Frame exact,Plan plan);
    }
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> resolved=new HashSet<>();
    private long sequence=-1;
    private int lastTick=-1,ready;
    private boolean busy,stopped;

    private MisdreavusAstonish(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static MisdreavusAstonish candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                          Path catalog)throws IOException {
        if(!on)return new MisdreavusAstonish(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F015 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F015");
        return new MisdreavusAstonish(roots,server,owner,host);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!owner.equals(f.root.account())||f.role!=PlayerClass.ROGUE
            ||!f.ghostAffinity||!id(f.misdreavus)||f.bond==null||f.life==null||f.profile==null||f.room==null
            ||f.feet==null||!f.feet.valid()||f.eye==null||!f.eye.valid()||f.targetFeet==null||!f.targetFeet.valid()
            ||f.eye.distance2(f.feet)>9||f.targetBody==null||!f.targetBody.includes(f.targetFeet)
            ||f.targetKind!=TargetKind.CONTROLLED_HOSTILE||!f.livingTarget
            ||!"cobblemon:misdreavus".equals(f.root.species()))return false;
        double facing=Math.hypot(f.facingX,f.facingZ);
        if(!Double.isFinite(facing)||Math.abs(facing-1)>1e-6)return false;
        var h=f.hit;
        if(h==null||!id(h.id)||h.nativeAction==null||h.source!=Source.ASTONISH||h.actor!=f.root.player()
            ||h.target==null||!id(h.targetId)||h.target==h.actor||h.target==f.root.pokemon()||owner.equals(h.targetId)
            ||f.misdreavus.equals(h.targetId)||h.room!=f.room||h.tick!=tick||!h.pendingDirect)return false;
        var root=roots.assess(f.role,tick,f.misdreavus,f.root,f.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F015".equals(root.family());
    }
    private static boolean same(Frame a,Frame b){
        return a.root.same(b.root)&&a.role==b.role&&a.ghostAffinity==b.ghostAffinity&&a.misdreavus.equals(b.misdreavus)
            &&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room&&a.feet.equals(b.feet)
            &&a.eye.equals(b.eye)&&a.targetFeet.equals(b.targetFeet)&&a.targetBody.equals(b.targetBody)
            &&a.facingX==b.facingX&&a.facingZ==b.facingZ&&a.targetKind==b.targetKind&&a.livingTarget==b.livingTarget
            &&a.hit.equals(b.hit)&&a.hit.nativeAction==b.hit.nativeAction&&a.hit.target==b.hit.target;
    }
    private static boolean contact(Contact c,Frame f,int tick){
        var h=f.hit;
        return c!=null&&c.evaluator!=null&&c.evaluator!=h.nativeAction&&c.action==h.nativeAction&&c.actor==h.actor
            &&c.target==h.target&&h.targetId.equals(c.targetId)&&c.room==f.room&&c.tick==tick&&c.loaded&&c.clear
            &&c.firstHostile&&f.targetBody.includes(c.impact)&&f.eye.distance2(c.impact)<=RANGE*RANGE;
    }
    private static boolean sameContact(Contact a,Contact b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.action==b.action&&a.actor==b.actor&&a.target==b.target&&a.room==b.room;
    }
    private static Tier side(Frame f){
        double x=f.feet.x()-f.targetFeet.x(),z=f.feet.z()-f.targetFeet.z(),length=Math.hypot(x,z);
        if(length<1e-6)return Tier.NORMAL; // no rear for same horizontal coordinate or vertical attacks
        double dot=x*f.facingX+z*f.facingZ;
        return dot<=-.5*length?Tier.REAR:Tier.NORMAL; // 60 degrees either side of directly behind
    }
    private static Result no(State state){return new Result(state,null);}
    Result strike(long event,int tick){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN)return no(State.INVALID);
        if(event<0||event<=sequence)return no(State.REPLAY);
        sequence=event;lastTick=tick;busy=true;
        try{
            var a=host.current(owner,tick);
            if(!valid(a,tick))return no(State.INVALID);
            if(resolved.contains(a.hit.id))return no(State.REPLAY);
            if(resolved.size()>=65536){stopped=true;return no(State.OFF);}
            resolved.add(a.hit.id);
            if(tick<ready)return no(State.COOLDOWN);
            var first=host.trace(a,tick);
            var b=host.current(owner,tick);
            if(!valid(b,tick)||!same(a,b))return no(State.STALE);
            var second=host.trace(b,tick);
            if(stopped)return no(State.OFF);
            if(!contact(first,a,tick)||!contact(second,b,tick)||!sameContact(first,second))return no(State.STALE);
            var tier=side(b);
            try{
                var c=host.settleAstonishOnce(b,new Plan(owner,b.hit,second,tier));
                if(c==Commit.APPLIED){ready=tick+COOLDOWN;return new Result(State.SETTLED,tier);}
                if(c==Commit.REFUSED)return no(State.REFUSED);
            }catch(RuntimeException ambiguous){/* Do not retry an attack that could have settled. */}
            stopped=true;
            return no(State.UNKNOWN);
        }catch(RuntimeException unavailable){return no(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker)stopped=true;}
}
