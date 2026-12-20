package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F050: exact first visible Spark Shot, one charge on actual direct hit, and base Shortout. */
final class PichuStatic {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { SPARK,SHORTOUT }
    enum State { OFF,REFUSED,WINDUP,HIT,MISS,DISCHARGED }
    enum Impact { REFUSED,MISS,ACTUAL_DIRECT_HIT }
    record Scope(Read root,PlayerClass role,boolean electric,Object bond,Object life,Object fight,V eye,V forward){}
    record Enemy(UUID id,Object body,Object fight,V hitpoint,boolean firstLoadedVisibleHostile,boolean alive){}
    record Shot(Scope s,Enemy target,long seq,int tick,int percentB){}
    record Cone(Scope s,long seq,int tick,double fullAngle,int reach,int percentB){}
    record Result(State state,int value){}
    interface Host {
        Scope scope(UUID owner,int tick);
        Enemy first(Scope owner,int tick);
        Impact sparkOnce(Shot exact);
        boolean shortoutOnce(Cone exact);
    }
    private record Windup(Skill kind,long seq,int due,Enemy target,V forward){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private Scope bound;private Windup active;
    private int charges,expires,sparkReady,shortReady,last=-1;
    private long serial=-1;private boolean busy;
    private PichuStatic(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static PichuStatic candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new PichuStatic(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F050 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F050");
        return new PichuStatic(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-260;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.fight==b.fight;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE||!s.electric
            ||s.bond==null||s.life==null||s.fight==null||s.eye==null||!s.eye.valid()||s.forward==null||!s.forward.valid()
            ||Math.abs(s.forward.distance2(new V(0,0,0))-1)>1e-7||!"cobblemon:pichu".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F050".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;active=null;charges=0;return null;}
        if(bound!=null&&!same(bound,s)){active=null;charges=0;}
        if(t>=expires)charges=0;
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.fight==s.fight&&e.hitpoint!=null&&e.hitpoint.valid()&&e.firstLoadedVisibleHostile&&e.alive
            &&s.eye.distance2(e.hitpoint)<=144;
    }
    Result begin(int t,long seq,Skill kind){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);
            if(active!=null&&t>active.due)active=null;
            if(s==null||kind==null||seq<0||seq<=serial||active!=null||t<(kind==Skill.SPARK?sparkReady:shortReady))return r(State.REFUSED);
            var e=kind==Skill.SPARK?host.first(s,t):null;
            if(kind==Skill.SPARK&&!target(s,e))return r(State.REFUSED);
            serial=seq;active=new Windup(kind,seq,t+(kind==Skill.SPARK?4:8),e,s.forward);
            return new Result(State.WINDUP,active.due);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);var a=active;
            if(s==null||a==null||seq!=a.seq||t<a.due)return r(State.REFUSED);
            active=null;if(t!=a.due)return r(State.REFUSED);
            if(a.kind==Skill.SPARK){
                var e=host.first(s,t);
                if(!target(s,e)||!e.id.equals(a.target.id)||e.body!=a.target.body)return r(State.REFUSED);
                var x=host.sparkOnce(new Shot(s,e,seq,t,102));
                if(x==null||x==Impact.REFUSED)return r(State.REFUSED);
                sparkReady=t+80;
                if(x==Impact.MISS)return r(State.MISS);
                charges=Math.min(2,charges+1);expires=t+160;
                return new Result(State.HIT,charges);
            }
            int pct=105+22*charges;
            if(!s.forward.equals(a.forward)||!host.shortoutOnce(new Cone(s,seq,t,65,8,pct)))return r(State.REFUSED);
            shortReady=t+260;charges=0;
            return new Result(State.DISCHARGED,pct);
        }finally{busy=false;}
    }
}
