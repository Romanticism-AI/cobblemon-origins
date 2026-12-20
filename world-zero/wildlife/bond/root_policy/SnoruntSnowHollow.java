package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F024 Snow Hollow. Private virtual shelter, strictly personal ordinary Ice-hit reduction. */
final class SnoruntSnowHollow {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=8,LIFE=140,COOLDOWN=240,ICD=80,REDUCTION=10;
    enum Step { AIM, FINISH, HIT }
    enum Status { OFF, INVALID, REPLAY, STALE, NOT_READY, AIMING, PLACED, NO_EFFECT, MITIGATED, UNKNOWN }
    enum Damage { ICE_DIRECT_PVE, OTHER, PVP, SCRIPTED, ENVIRONMENT }
    enum Commit { APPLIED, REFUSED }
    record Mage(Read root,PlayerClass role,boolean ice,UUID snorunt,Object bond,Object profile,Object life,Object room,
                V feet,V eye,boolean alive,boolean allowed) {}
    record Impact(UUID id,Object action,Object attacker,UUID foe,Object victim,Object room,int tick,
                  Damage damage,boolean pendingFinalLoss,int units) {}
    record Frame(Mage mage,V destination,Impact hit) {}
    record Geometry(Object inspector,Object world,Object room,V center,int tick,boolean loaded,
                    boolean legalVolume,boolean placementSight) {}
    record Shelter(long identity,V center,int until) {}
    record Plan(UUID owner,Shelter shelter,Frame frame,Impact hit,int prevented,int remaining) {}
    record Result(Status state,Shelter shelter,int reduction) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Geometry shelterGeometry(Mage current,V exactCenter,int tick);
        /** Applies exactly one planned pending loss adjustment, never general resistance or stacked shelters. */
        Commit exactReductionOnce(Plan plan);
    }
    private record Pending(Mage caster,V center,int due) {}
    private record Active(Mage caster,Shelter shelter) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> impacts=new HashSet<>();
    private Pending waiting;
    private Active active;
    private int ready,iceReady,lastTick=-1;
    private long sequence=-1;
    private boolean stopped,busy;
    private SnoruntSnowHollow(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static SnoruntSnowHollow candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                         Path catalog)throws IOException{
        if(!on)return new SnoruntSnowHollow(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F024 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F024");
        return new SnoruntSnowHollow(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Mage m,int tick){
        if(m==null||m.root==null||m.root.server()!=server||!owner.equals(m.root.account())||m.role!=PlayerClass.MAGE
            ||!m.ice||!id(m.snorunt)||m.bond==null||m.profile==null||m.life==null||m.room==null||!m.alive||!m.allowed
            ||m.feet==null||!m.feet.valid()||m.eye==null||!m.eye.valid()||m.feet.distance2(m.eye)>9
            ||!"cobblemon:snorunt".equals(m.root.species()))return false;
        var d=roots.assess(m.role,tick,m.snorunt,m.root,m.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F024".equals(d.family());
    }
    private static boolean sameScope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.snorunt.equals(b.snorunt)
            &&a.bond==b.bond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean exact(Mage a,Mage b){
        return a.root.same(b.root)&&sameScope(a,b)&&a.eye.equals(b.eye)&&a.feet.equals(b.feet);
    }
    private boolean hit(Frame f,int tick){
        var h=f.hit;
        return h!=null&&id(h.id)&&h.action!=null&&h.attacker!=null&&id(h.foe)&&!owner.equals(h.foe)
            &&!f.mage.snorunt.equals(h.foe)&&h.attacker!=f.mage.root.player()&&h.attacker!=f.mage.root.pokemon()
            &&h.victim==f.mage.root.player()&&h.room==f.mage.room&&h.tick==tick&&h.damage==Damage.ICE_DIRECT_PVE
            &&h.pendingFinalLoss&&h.units>0;
    }
    private static boolean sameHit(Impact a,Impact b){
        return a.equals(b)&&a.action==b.action&&a.attacker==b.attacker&&a.victim==b.victim&&a.room==b.room;
    }
    private static boolean shape(Geometry g,Mage m,V where,int tick,boolean placing){
        return g!=null&&g.inspector!=null&&g.world==m.root.world()&&g.room==m.room&&where.equals(g.center)
            &&g.tick==tick&&g.loaded&&g.legalVolume&&(!placing||g.placementSight);
    }
    private static boolean sameGeometry(Geometry a,Geometry b){
        return a.equals(b)&&a.inspector==b.inspector&&a.world==b.world&&a.room==b.room;
    }
    private static Result no(Status s){return new Result(s,null,0);}
    Result update(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(Status.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return no(Status.INVALID);
        if(id<0||id<=sequence)return no(Status.REPLAY);
        sequence=id;lastTick=tick;
        if(waiting!=null&&tick>waiting.due)waiting=null;
        if(active!=null&&tick>=active.shelter.until)active=null;
        if(step==Step.HIT&&active==null)return no(Status.NO_EFFECT);
        if(step==Step.AIM&&(waiting!=null||tick<ready))return no(Status.NOT_READY);
        if(step==Step.FINISH&&(waiting==null||tick!=waiting.due))return no(Status.NOT_READY);
        var pending=waiting;if(step==Step.FINISH)waiting=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.mage,tick)){waiting=null;active=null;return no(Status.STALE);}
            if(active!=null&&!sameScope(active.caster,a.mage))active=null;
            if(pending!=null&&!sameScope(pending.caster,a.mage))return no(Status.STALE);
            if(step==Step.HIT&&active==null)return no(Status.NO_EFFECT);
            boolean place=step!=Step.HIT;
            var at=step==Step.AIM?a.destination:step==Step.FINISH?pending.center:active.shelter.center;
            if(at==null||!at.valid()||(place&&a.mage.eye.distance2(at)>81))return no(Status.INVALID);
            if(!place){
                if(!hit(a,tick))return no(Status.NO_EFFECT);
                if(impacts.contains(a.hit.id))return no(Status.REPLAY);
                if(impacts.size()>=65536){active=null;waiting=null;stopped=true;return no(Status.OFF);}
                impacts.add(a.hit.id);
                if(tick<iceReady||a.mage.feet.distance2(at)>6.25)return no(Status.NO_EFFECT);
            }
            var first=host.shelterGeometry(a.mage,at,tick);
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.mage,tick)||!exact(a.mage,b.mage)){active=null;return no(Status.STALE);}
            var second=host.shelterGeometry(b.mage,at,tick);
            if(stopped)return no(Status.OFF);
            if(!shape(first,a.mage,at,tick,place)||!shape(second,b.mage,at,tick,place)||!sameGeometry(first,second)){
                if(!place)active=null;
                return no(Status.STALE);
            }
            if(step==Step.AIM){
                if(!at.equals(b.destination))return no(Status.STALE);
                waiting=new Pending(b.mage,at,tick+CAST);return no(Status.AIMING);
            }
            if(step==Step.FINISH){
                var shelter=new Shelter(id,at,tick+LIFE);
                active=new Active(b.mage,shelter);ready=tick+COOLDOWN;
                return new Result(Status.PLACED,shelter,0);
            }
            if(!hit(b,tick)||!sameHit(a.hit,b.hit))return no(Status.STALE);
            int amount=(int)((long)b.hit.units*REDUCTION/100L);
            if(amount==0)return no(Status.NO_EFFECT);
            var shelter=active.shelter;
            try{
                var c=host.exactReductionOnce(new Plan(owner,shelter,b,b.hit,amount,b.hit.units-amount));
                if(c==Commit.REFUSED)return no(Status.NO_EFFECT);
                if(c==Commit.APPLIED){iceReady=tick+ICD;return new Result(Status.MITIGATED,shelter,amount);}
            }catch(RuntimeException ambiguous){/* quarantine rather than altering another impact */}
            stopped=true;active=null;waiting=null;
            return no(Status.UNKNOWN);
        }catch(RuntimeException unavailable){active=null;waiting=null;return no(Status.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){stopped=true;active=null;waiting=null;}}
}
