package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F030 Ice Body and Ice Beam timing. No stat writer, no item-granting equipment authority. */
final class VanilliteIceBeam {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String NOZZLE="origins_signature:f030/rimeglass_nozzle";
    static final int CD=180,GAIN=40,EXPIRY=120;
    enum Variant { BASE(9,15), NOZZLE(6,12);
        final int cast;final double range;
        Variant(int cast,double range){this.cast=cast;this.range=range;}
    }
    enum Step { ACQUIRE, AIM, FIRE }
    enum State { OFF, INVALID, STALE, REPLAY, NOT_READY, ACQUIRED, NO_GAIN, AIMING, FIRED, MISS, UNKNOWN }
    enum Commit { HIT, MISS, REFUSED }
    record Item(String key,UUID instance,UUID generation,UUID owner,Object nativeStack,boolean verified) {}
    record Mage(Read root,PlayerClass role,boolean ice,UUID vanillite,Object bond,Object profile,Object life,Object room,
                V eye,boolean slotKnown,Item weapon) {}
    record Shoot(UUID cast,Object action,Object caster,Object target,UUID targetId,Object room,int tick,V contact,
                 boolean ice,boolean manual,boolean direct,boolean controlledHostile,boolean iceBeam,
                 boolean pending,boolean effectiveHit) {}
    record Witness(Mage mage,Shoot shot) {}
    record Ray(Object observer,Object action,Object target,Object room,V contact,int tick,boolean loaded,
               boolean visible,boolean firstTarget) {}
    record Plan(UUID owner,Witness exact,Variant variant,boolean spendsTwoCasings) {}
    record Result(State state,int casings,Variant variant,boolean spent) {}
    interface Host {
        Witness current(UUID owner,int tick,Step step);
        Ray directRay(Witness exact,int tick,Step step);
        /** Atomic valid cast launch/impact. HIT only on real approved damage settlement; MISS does not spend Casings. */
        Commit beamOnce(Plan exact);
    }
    private record Pending(Witness aim,Variant variant,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> terminal=new HashSet<>();
    private final int[] expiry=new int[2];
    private Mage active;
    private Pending pending;
    private int count,nextGain,ready,lastTick=-1;
    private long sequence=-1;
    private boolean stopped,busy;

    private VanilliteIceBeam(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static VanilliteIceBeam candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new VanilliteIceBeam(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F030 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F030");
        return new VanilliteIceBeam(roots,server,owner,host);
    }
    private static boolean id(UUID p){return p!=null&&!p.equals(new UUID(0,0));}
    private boolean live(Mage m,int tick){
        if(m==null||m.root==null||m.root.server()!=server||!owner.equals(m.root.account())||m.role!=PlayerClass.MAGE
            ||!m.ice||!id(m.vanillite)||m.bond==null||m.profile==null||m.life==null||m.room==null||m.eye==null
            ||!m.eye.valid()||!m.slotKnown||!"cobblemon:vanillite".equals(m.root.species()))return false;
        var root=roots.assess(m.role,tick,m.vanillite,m.root,m.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F030".equals(root.family());
    }
    private Variant valid(Witness w,int tick,Step step){
        if(w==null||w.mage==null||w.mage.root==null||w.mage.root.server()!=server||!owner.equals(w.mage.root.account()))return null;
        var m=w.mage;var h=w.shot;
        if(m.role!=PlayerClass.MAGE||!m.ice||!id(m.vanillite)||m.bond==null||m.profile==null||m.life==null||m.room==null
            ||m.eye==null||!m.eye.valid()||!m.slotKnown||!"cobblemon:vanillite".equals(m.root.species())
            ||h==null||!id(h.cast)||h.action==null||h.caster!=m.root.player()||h.target==null||!id(h.targetId)
            ||h.target==h.caster||h.target==m.root.pokemon()||owner.equals(h.targetId)||m.vanillite.equals(h.targetId)
            ||h.room!=m.room||h.tick!=tick||!h.ice||!h.manual||!h.direct||!h.controlledHostile||h.contact==null||!h.contact.valid())
            return null;
        if(step==Step.ACQUIRE){
            if(h.pending||!h.effectiveHit||h.iceBeam)return null; // beam settles its own acquisition/debit
        }else if(!h.pending||h.effectiveHit||!h.iceBeam)return null;
        var d=roots.assess(m.role,tick,m.vanillite,m.root,m.root);
        if(d.reason()!=Reason.BASE_ELIGIBLE||!"F030".equals(d.family()))return null;
        var i=m.weapon;
        var v=Variant.BASE;
        if(i!=null&&NOZZLE.equals(i.key)){
            if(!id(i.instance)||!id(i.generation)||!owner.equals(i.owner)||i.nativeStack==null||!i.verified)return null;
            v=Variant.NOZZLE;
        }
        if(step!=Step.ACQUIRE&&m.eye.distance2(h.contact)>v.range*v.range)return null;
        return v;
    }
    private static boolean scope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.vanillite.equals(b.vanillite)
            &&a.bond==b.bond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean sameItem(Item a,Item b){
        return a==null||b==null?a==b:a.equals(b)&&a.nativeStack==b.nativeStack;
    }
    private static boolean sameTarget(Shoot a,Shoot b){
        return a.cast.equals(b.cast)&&a.action==b.action&&a.caster==b.caster&&a.target==b.target
            &&a.targetId.equals(b.targetId)&&a.room==b.room;
    }
    private static boolean same(Witness a,Witness b){
        return a.mage.root.same(b.mage.root)&&scope(a.mage,b.mage)&&sameItem(a.mage.weapon,b.mage.weapon)
            &&a.mage.eye.equals(b.mage.eye)&&sameTarget(a.shot,b.shot)&&a.shot.equals(b.shot);
    }
    private static boolean ray(Ray r,Witness w,int tick,boolean beam){
        var h=w.shot;
        return r!=null&&r.observer!=null&&r.observer!=h.action&&r.action==h.action&&r.target==h.target
            &&r.room==h.room&&h.contact.equals(r.contact)&&r.tick==tick&&r.loaded&&r.visible&&(!beam||r.firstTarget);
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.observer==b.observer&&a.action==b.action&&a.target==b.target&&a.room==b.room;
    }
    private void clear(){active=null;pending=null;count=0;expiry[0]=expiry[1]=0;}
    private void purge(int tick){
        while(count>0&&tick>=expiry[0]){expiry[0]=expiry[1];expiry[1]=0;count--;}
    }
    private boolean gain(int tick){
        if(count>=2||tick<nextGain)return false;
        expiry[count++]=tick+EXPIRY;nextGain=tick+GAIN;return true;
    }
    private Result out(State s){return new Result(s,count,null,false);}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,0,null,false);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-CD||step==null)return out(State.INVALID);
        if(id<0||id<=sequence)return out(State.REPLAY);
        sequence=id;lastTick=tick;purge(tick);
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        if(step==Step.FIRE&&(pending==null||tick!=pending.due))return out(State.NOT_READY);
        var previous=pending;
        if(step==Step.FIRE)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);var v=valid(a,tick,step);
            if(v==null){
                if(a==null||!live(a.mage,tick)||(active!=null&&!scope(active,a.mage)))clear();
                return out(State.STALE);
            }
            if(active!=null&&!scope(active,a.mage))clear();
            active=a.mage;
            if(step==Step.FIRE&&(v!=previous.variant||!scope(previous.aim.mage,a.mage)
                ||!sameItem(previous.aim.mage.weapon,a.mage.weapon)||!sameTarget(previous.aim.shot,a.shot)))return out(State.STALE);
            if(terminal.contains(a.shot.cast))return out(State.REPLAY);
            if(terminal.size()>=65536){stopped=true;clear();return out(State.OFF);}
            if(step!=Step.AIM)terminal.add(a.shot.cast);
            var first=host.directRay(a,tick,step);
            var b=host.current(owner,tick,step);
            if(valid(b,tick,step)!=v||!same(a,b)){clear();return out(State.STALE);}
            var second=host.directRay(b,tick,step);
            if(stopped)return out(State.OFF);
            boolean beam=step!=Step.ACQUIRE;
            if(!ray(first,a,tick,beam)||!ray(second,b,tick,beam)||!sameRay(first,second))return out(State.STALE);
            if(step==Step.AIM){pending=new Pending(b,v,tick+v.cast);return new Result(State.AIMING,count,v,false);}
            if(step==Step.ACQUIRE)return out(gain(tick)?State.ACQUIRED:State.NO_GAIN);
            boolean loaded=count==2;
            try{
                var status=host.beamOnce(new Plan(owner,b,v,loaded));
                if(status==Commit.REFUSED)return out(State.STALE);
                if(status==Commit.MISS){ready=tick+CD;return new Result(State.MISS,count,v,false);}
                if(status==Commit.HIT){
                    if(loaded){count=0;expiry[0]=expiry[1]=0;}
                    else gain(tick);
                    ready=tick+CD;
                    return new Result(State.FIRED,count,v,loaded);
                }
            }catch(RuntimeException ambiguous){/* no repeat of uncertain damage or Casing consumption */}
            stopped=true;clear();return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
