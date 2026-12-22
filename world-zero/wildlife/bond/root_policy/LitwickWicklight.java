package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F014 Wicklight. A private virtual focus only; no blocks, light writes, damage or proc hooks. */
final class LitwickWicklight {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=6, COOLDOWN=120, LIFETIME=180;
    static final double CAST_RANGE=12, KEEP_RANGE=14;
    enum Affinity { FIRE, GHOST, OTHER }
    enum Step { AIM, FINISH, VALIDATE }
    enum State { OFF, INVALID, REPLAY, STALE, COOLDOWN, NO_FOCUS, WINDUP, PLACED, CURRENT }
    record Mage(Read root,PlayerClass role,Affinity affinity,UUID litwick,Object bond,Object profile,Object life,
                Object room,V eye,boolean living,boolean allowedToCast) {}
    /** Private live world proof, not a renderer preview or supplied client point. */
    record Ray(Object colliderRevision,Object world,Object room,Object observer,V eye,V end,
               boolean loaded,boolean roomApproved,boolean unobstructed,boolean legalFocus) {}
    record Input(Mage mage,V aimed) {}
    record Focus(long generation,V at,int created,int expires) {}
    record Result(State state,Focus focus) {}
    interface Host {
        Input current(UUID owner,int tick,Step phase);
        Ray ray(Mage mage,V point,int tick);
    }
    private record Pending(Mage scope,V at,int due) {}
    private record Active(Mage scope,Focus focus) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private boolean stopped,busy;
    private int lastTick=-1,ready;
    private long sequence=-1;
    private Pending pending;
    private Active active;

    private LitwickWicklight(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static LitwickWicklight candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                         Path catalog)throws IOException {
        if(!on)return new LitwickWicklight(null,null,null,null);
        if(roots==null||server==null||!real(owner)||host==null||catalog==null)
            throw new IllegalArgumentException("missing private F014 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F014");
        return new LitwickWicklight(roots,server,owner,host);
    }
    private static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Mage m,int tick){
        if(m==null||m.root==null||m.root.server()!=server||!owner.equals(m.root.account())||m.role!=PlayerClass.MAGE
            ||(m.affinity!=Affinity.GHOST&&m.affinity!=Affinity.FIRE)||!real(m.litwick)||m.bond==null||m.profile==null
            ||m.life==null||m.room==null||m.eye==null||!m.eye.valid()||!m.living||!"cobblemon:litwick".equals(m.root.species()))
            return false;
        var d=roots.assess(m.role,tick,m.litwick,m.root,m.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F014".equals(d.family());
    }
    private static boolean scope(Mage a,Mage b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.litwick.equals(b.litwick)
            &&a.role==b.role&&a.affinity==b.affinity&&a.bond==b.bond&&a.profile==b.profile&&a.life==b.life&&a.room==b.room;
    }
    private static boolean identical(Mage a,Mage b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.allowedToCast==b.allowedToCast;
    }
    private Ray trace(Mage m,V at,int tick,double radius){
        if(at==null||!at.valid()||m.eye.distance2(at)>radius*radius)return null;
        var r=host.ray(m,at,tick);
        return r!=null&&r.colliderRevision!=null&&r.world==m.root.world()&&r.room==m.room&&r.observer==m.root.player()
            &&at.equals(r.end)&&m.eye.equals(r.eye)&&r.loaded&&r.roomApproved&&r.unobstructed&&r.legalFocus?r:null;
    }
    private static boolean sameRay(Ray a,Ray b){
        return a!=null&&b!=null&&a.equals(b)&&a.colliderRevision==b.colliderRevision
            &&a.world==b.world&&a.room==b.room&&a.observer==b.observer;
    }
    private static Result no(State state){return new Result(state,null);}
    Result update(long id,int tick,Step phase){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-LIFETIME||phase==null)return no(State.INVALID);
        if(id<0||id<=sequence)return no(State.REPLAY);
        sequence=id;lastTick=tick;
        if(pending!=null&&tick>pending.due)pending=null;
        if(active!=null&&tick>=active.focus.expires)active=null;
        busy=true;
        try{
            var a=host.current(owner,tick,phase);
            if(a==null||!valid(a.mage,tick)){clear();return no(State.STALE);}
            if(active!=null&&!scope(active.scope,a.mage))active=null;
            if(pending!=null&&!scope(pending.scope,a.mage))pending=null;
            // Always revalidate existing focus even for another cast request; never return stale focus.
            var prior=active==null?null:trace(a.mage,active.focus.at,tick,KEEP_RANGE);
            V at=phase==Step.AIM?a.aimed:phase==Step.FINISH&&pending!=null?pending.at:null;
            var proof=at==null?null:trace(a.mage,at,tick,CAST_RANGE);
            var b=host.current(owner,tick,phase);
            if(stopped)return no(State.OFF);
            if(b==null||!valid(b.mage,tick)||!identical(a.mage,b.mage)){clear();return no(State.STALE);}
            if(active!=null&&!sameRay(prior,trace(b.mage,active.focus.at,tick,KEEP_RANGE)))active=null;
            if(stopped)return no(State.OFF);
            if(phase==Step.VALIDATE)return active==null?no(State.NO_FOCUS):new Result(State.CURRENT,active.focus);
            if(phase==Step.AIM&&(tick<ready||pending!=null))return no(State.COOLDOWN);
            if(phase==Step.FINISH&&(pending==null||tick!=pending.due))return no(State.INVALID);
            if(phase==Step.FINISH)pending=null;
            if(!b.mage.allowedToCast||(phase==Step.AIM&&(at==null||!at.equals(b.aimed)))
                ||!sameRay(proof,trace(b.mage,at,tick,CAST_RANGE)))return no(State.STALE);
            if(stopped)return no(State.OFF);
            if(phase==Step.AIM){pending=new Pending(b.mage,at,tick+CAST);return no(State.WINDUP);}
            var focus=new Focus(id,at,tick,tick+LIFETIME);
            active=new Active(b.mage,focus);ready=tick+COOLDOWN;
            return new Result(State.PLACED,focus);
        }catch(RuntimeException unavailable){clear();return no(State.STALE);}
        finally{busy=false;}
    }
    boolean consumeExact(long id,int tick,Focus exact){
        if(exact==null)return false;var r=update(id,tick,Step.VALIDATE);
        if(r.state()!=State.CURRENT||r.focus()!=exact||active==null||active.focus!=exact)return false;
        active=null;return true;
    }
    private void clear(){active=null;pending=null;}
    void revoke(){if(Thread.currentThread()==worker){clear();stopped=true;}}
}
