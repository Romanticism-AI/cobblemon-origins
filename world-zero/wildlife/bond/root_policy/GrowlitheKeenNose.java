package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F073 Keen Nose returns only the last independently visible position, to its owner. */
final class GrowlitheKeenNose {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,ARMED,VISIBLE,LAST_BEARING,NONE }
    enum Sight { VISIBLE,OCCLUDED,INVALID }
    record Scope(Read root,PlayerClass role,boolean fire,Object bond,Object life,Object room,V eye){}
    record Enemy(UUID id,Object body,Object room,V visiblePosition,boolean livingHostile,boolean loaded,boolean notConcealed){}
    record Hit(UUID id,Object source,Enemy target,int tick,boolean actualDirectDamage,boolean verifiedVisible){}
    /** For an occlusion result the host supplies no entity position; concealed/despawned targets must be INVALID. */
    record Observation(UUID target,Object body,Object room,int tick,Sight status,V visiblePosition){}
    record Result(State state,V position,int expires){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Hit exactDirectHit(Scope owner,int tick);
        Observation sightWithoutHiddenCoordinates(Scope owner,UUID target,int tick);
    }
    private record Track(Enemy target,V seen,int expires){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> hits=new HashSet<>();
    private Scope bound;private Track track;private int ready,last=-1;private boolean busy;
    private GrowlitheKeenNose(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static GrowlitheKeenNose candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new GrowlitheKeenNose(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F073 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F073");
        return new GrowlitheKeenNose(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,null,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-140;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.HUNTER||!s.fire
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||!"cobblemon:growlithe".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F073".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;track=null;return null;}
        if(bound!=null&&!same(bound,s))track=null;
        if(track!=null&&track.expires>0&&t>=track.expires)track=null;
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e){
        return e!=null&&id(e.id)&&e.body!=null&&e.body!=s.root.player()&&e.body!=s.root.pokemon()&&e.room==s.room
            &&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.visiblePosition!=null&&e.visiblePosition.valid()
            &&e.livingHostile&&e.loaded&&e.notConcealed&&s.eye.distance2(e.visiblePosition)<=196;
    }
    Result hit(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null||t<ready)return r(State.REFUSED);
            var x=host.exactDirectHit(s,t);
            if(x==null||!id(x.id)||x.source!=s.root.player()||x.tick!=t||!x.actualDirectDamage||!x.verifiedVisible
                ||!target(s,x.target)||hits.size()>=65536||!hits.add(x.id))return r(State.REFUSED);
            track=new Track(x.target,x.target.visiblePosition,0);ready=t+140;
            return r(State.ARMED);
        }finally{busy=false;}
    }
    Result observe(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);var k=track;if(k==null)return r(State.NONE);
            var x=host.sightWithoutHiddenCoordinates(s,k.target.id,t);
            if(x==null||!k.target.id.equals(x.target)||x.body!=k.target.body||x.room!=s.room||x.tick!=t||x.status==null
                ||x.status==Sight.INVALID){track=null;return r(State.REFUSED);}
            if(x.status==Sight.VISIBLE){
                if(x.visiblePosition==null||!x.visiblePosition.valid()){track=null;return r(State.REFUSED);}
                if(k.expires>0)track=null;
                else track=new Track(k.target,x.visiblePosition,0);
                return r(State.VISIBLE);
            }
            if(x.visiblePosition!=null){track=null;return r(State.REFUSED);}
            if(k.expires==0)track=new Track(k.target,k.seen,t+50);
            return new Result(State.LAST_BEARING,track.seen,track.expires);
        }finally{busy=false;}
    }
}
