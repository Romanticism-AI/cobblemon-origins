package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F035 Dewpatch; one voluntary movement rescue per exact ally, no passive proc or world field writer. */
final class BudewDewpatch {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String BROOCH="origins_signature:f035/dewcup_brooch";
    static final int CAST=7,CD=200;
    enum Affinity { GRASS, POISON, OTHER }
    enum Phase { AIM, LAY, STEP }
    enum Mode { BASE(20,140), TILTED(15,120);
        final int arms,life;Mode(int arms,int life){this.arms=arms;this.life=life;}
    }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, LAID, NO_EFFECT, HEALED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Gear(String key,UUID instance,UUID generation,UUID owner,Object slot,boolean verified) {}
    record Priest(Read root,PlayerClass role,Affinity affinity,UUID budew,Object bond,Object profile,Object life,Object room,Object party,
                  boolean groupKnown,boolean solo,V eye,boolean alive,boolean relicKnown,Gear relic) {}
    record Ally(UUID id,Object player,Object session,Object life,Object party,Object room,Object consent,V feet,
                boolean authenticated,boolean alive,boolean willing) {}
    record Frame(Priest priest,V point,Ally ally) {}
    record Patch(long cast,V center,Mode mode,int armsAt,int expires) {}
    record Site(Object evaluator,Object world,Object room,V center,int tick,boolean loaded,boolean supported,boolean clear) {}
    record Walk(UUID receipt,Object evaluator,Object actor,Object life,Object room,long patch,int start,int end,
                double voluntaryBlocks,boolean trackedContinuously,boolean teleported,boolean shoved,boolean mounted) {}
    record Health(Object evaluator,Object actor,Object life,Object room,int tick,int hp,int max,int hPower,
                  UUID lastDamage,int damageTick,boolean effectiveHostileDamage) {}
    record Plan(UUID owner,Patch patch,Ally recipient,Walk path,Health health,int heal) {}
    record Result(State state,Patch patch,int heal) {}
    interface Host {
        Frame current(UUID owner,int tick,Phase phase);
        Site site(Priest exact,V point,int tick);
        Walk actualMovement(Frame exact,Patch patch,int tick);
        Health actualHealthAndDamage(Frame exact,int tick);
        /** Atomic per-patch/recipient heal, no movement, new heals, extra effects or poison cleanse. */
        Commit healOnce(Frame exact,Plan p);
    }
    private record Pending(Priest scope,V center,Mode mode,int due) {}
    private record Active(Priest owner,Patch patch) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> healed=new HashSet<>(),motions=new HashSet<>();
    private Pending pending;
    private Active active;
    private int lastTick=-1,ready;
    private long sequence=-1;
    private boolean busy,stopped;
    private BudewDewpatch(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static BudewDewpatch candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new BudewDewpatch(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F035 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F035");
        return new BudewDewpatch(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean root(Priest p,int tick){
        if(p==null||p.root==null||p.root.server()!=server||!owner.equals(p.root.account())||p.role!=PlayerClass.PRIEST
            ||(p.affinity!=Affinity.GRASS&&p.affinity!=Affinity.POISON)||!id(p.budew)||p.bond==null||p.profile==null||p.life==null
            ||p.room==null||!p.groupKnown||p.solo!=(p.party==null)||p.eye==null||!p.eye.valid()||!p.alive
            ||!"cobblemon:budew".equals(p.root.species()))return false;
        var d=roots.assess(p.role,tick,p.budew,p.root,p.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F035".equals(d.family());
    }
    private static boolean self(Frame f){return f.ally.player==f.priest.root.player();}
    private boolean eligible(Frame f,Patch p){
        var a=f.ally;var c=f.priest;
        if(a==null||!id(a.id)||a.player==null||a.session==null||a.life==null||a.room!=c.room||a.party!=c.party
            ||a.feet==null||!a.feet.valid()||a.feet.distance2(p.center)>6.25||!a.alive||!a.authenticated
            ||a.player==c.root.pokemon()||a.id.equals(c.budew))return false;
        if(self(f))return owner.equals(a.id)&&c.solo&&a.session==c.root.session()&&a.life==c.life;
        return !owner.equals(a.id)&&!c.solo&&a.willing&&a.consent!=null;
    }
    private Mode gear(Priest p){
        var r=p.relic;
        if(!p.relicKnown)return null;
        if(r==null||!BROOCH.equals(r.key))return Mode.BASE;
        return id(r.instance)&&id(r.generation)&&owner.equals(r.owner)&&r.slot!=null&&r.verified?Mode.TILTED:null;
    }
    private static boolean sameGear(Gear a,Gear b){return a==null||b==null?a==b:a.equals(b)&&a.slot==b.slot;}
    private static boolean scope(Priest a,Priest b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.budew.equals(b.budew)
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room&&a.party==b.party
            &&a.solo==b.solo;
    }
    private static boolean exact(Priest a,Priest b){return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye);}
    private static boolean sameAlly(Ally a,Ally b){
        return a.equals(b)&&a.player==b.player&&a.session==b.session&&a.life==b.life&&a.party==b.party&&a.room==b.room&&a.consent==b.consent;
    }
    private static boolean site(Site s,Priest p,V at,int tick){
        return s!=null&&s.evaluator!=null&&s.world==p.root.world()&&s.room==p.room&&at.equals(s.center)&&s.tick==tick
            &&s.loaded&&s.supported&&s.clear;
    }
    private static boolean sameSite(Site a,Site b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.world==b.world&&a.room==b.room;
    }
    private static boolean walk(Walk w,Ally a,Patch p,int tick){
        return w!=null&&id(w.receipt)&&w.evaluator!=null&&w.actor==a.player&&w.life==a.life&&w.room==a.room&&w.patch==p.cast
            &&w.start>=p.armsAt&&w.start<w.end&&w.end==tick&&Double.isFinite(w.voluntaryBlocks)&&w.voluntaryBlocks>=1
            &&w.trackedContinuously&&!w.teleported&&!w.shoved&&!w.mounted;
    }
    private static boolean hp(Health h,Ally a,int tick){
        return h!=null&&h.evaluator!=null&&h.actor==a.player&&h.life==a.life&&h.room==a.room&&h.tick==tick
            &&h.hp>0&&h.hp<=h.max&&h.hPower>0&&id(h.lastDamage)&&h.damageTick>=0&&h.damageTick<=tick
            &&tick-h.damageTick<=140&&h.effectiveHostileDamage;
    }
    private static boolean sameWalk(Walk a,Walk b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&a.life==b.life&&a.room==b.room;
    }
    private static boolean sameHealth(Health a,Health b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&a.life==b.life&&a.room==b.room;
    }
    private void clear(){active=null;pending=null;healed.clear();motions.clear();}
    private static Result no(State s){return new Result(s,null,0);}
    Result dispatch(long id,int tick,Phase phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-CD||phase==null)return no(State.INVALID);
        if(id<0||id<=sequence)return no(State.REPLAY);
        sequence=id;lastTick=tick;
        if(active!=null&&tick>=active.patch.expires){active=null;healed.clear();motions.clear();}
        if(pending!=null&&tick>pending.due)pending=null;
        if(phase==Phase.AIM&&(pending!=null||tick<ready))return no(State.NOT_READY);
        var start=pending;
        if(phase==Phase.LAY&&(start==null||start.due!=tick))return no(State.NOT_READY);
        if(phase==Phase.LAY)pending=null;
        if(phase==Phase.STEP&&(active==null||tick<active.patch.armsAt))return no(State.NO_EFFECT);
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(a==null||!root(a.priest,tick)){clear();return no(State.STALE);}
            if(active!=null&&!scope(active.owner,a.priest)){active=null;healed.clear();motions.clear();}
            if(phase==Phase.STEP&&active==null)return no(State.NO_EFFECT);
            if(phase==Phase.LAY&&(!scope(start.scope,a.priest)||!sameGear(start.scope.relic,a.priest.relic)))return no(State.STALE);
            boolean crossing=phase==Phase.STEP;
            var p=crossing?active.patch:null;
            var at=crossing?p.center:phase==Phase.LAY?start.center:a.point;
            Mode mode=crossing?p.mode:gear(a.priest);
            if(mode==null||at==null||!at.valid()||(!crossing&&a.priest.eye.distance2(at)>81))return no(State.STALE);
            if(crossing&&(!eligible(a,p)||healed.contains(a.ally.id)))return no(State.NO_EFFECT);
            var gs=host.site(a.priest,at,tick);
            var ha=crossing?host.actualHealthAndDamage(a,tick):null;
            var wa=crossing?host.actualMovement(a,p,tick):null;
            var b=host.current(owner,tick,phase);
            if(b==null||!root(b.priest,tick)||!exact(a.priest,b.priest)){clear();return no(State.STALE);}
            if(!crossing&&(gear(b.priest)!=mode||!sameGear(a.priest.relic,b.priest.relic)))return no(State.STALE);
            var gt=host.site(b.priest,at,tick);
            if(stopped)return no(State.OFF);
            if(!site(gs,a.priest,at,tick)||!site(gt,b.priest,at,tick)||!sameSite(gs,gt)){
                if(crossing)clear();
                return no(State.STALE);
            }
            if(phase==Phase.AIM){
                if(!at.equals(b.point))return no(State.STALE);
                pending=new Pending(b.priest,at,mode,tick+CAST);return no(State.WINDUP);
            }
            if(phase==Phase.LAY){
                if(mode!=start.mode)return no(State.STALE);
                var fresh=new Patch(id,at,mode,tick+mode.arms,tick+mode.life);
                active=new Active(b.priest,fresh);healed.clear();motions.clear();ready=tick+CD;
                return new Result(State.LAID,fresh,0);
            }
            if(!eligible(b,p)||!sameAlly(a.ally,b.ally))return no(State.STALE);
            var hb=host.actualHealthAndDamage(b,tick);
            var wb=host.actualMovement(b,p,tick);
            if(stopped)return no(State.OFF);
            if(!hp(ha,a.ally,tick)||!hp(hb,b.ally,tick)||!walk(wa,a.ally,p,tick)||!walk(wb,b.ally,p,tick)
                ||!sameHealth(ha,hb)||!sameWalk(wa,wb)||hb.evaluator==wb.evaluator)return no(State.NO_EFFECT);
            if(motions.contains(wb.receipt))return no(State.REPLAY);
            if(motions.size()>=65536){clear();stopped=true;return no(State.OFF);}
            motions.add(wb.receipt);
            int amount=(int)Math.min((long)hb.hPower*(self(b)?55:80)/100L,hb.max-hb.hp);
            if(amount==0)return no(State.NO_EFFECT);
            try {
                var c=host.healOnce(b,new Plan(owner,p,b.ally,wb,hb,amount));
                if(c==Commit.REFUSED)return no(State.STALE);
                if(c==Commit.APPLIED){healed.add(b.ally.id);return new Result(State.HEALED,p,amount);}
            }catch(RuntimeException ambiguous){/* opt out of further writes after uncertain healing */}
            clear();stopped=true;return no(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return no(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
