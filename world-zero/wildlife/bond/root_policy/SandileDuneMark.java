package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F082: exact opposite-flank Dune Mark and Bite. */
final class SandileDuneMark {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,MARKED,HIT,MISS }
    enum Impact { REFUSED,MISS,ACTUAL_HIT }
    record Scope(Read root,PlayerClass role,boolean groundDark,Object bond,Object life,Object room,V feet,V eye){}
    record Enemy(UUID id,Object body,Object room,V point,V smoothedFacing,boolean visibleLoadedHostile,boolean alive){}
    record Attack(Scope caster,Enemy enemy,long seq,int tick,int percentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Enemy exactAim(Scope caster,int tick);
        Impact executeExactOnce(Attack a);
    }
    private record Mark(Enemy prey,int side,int since){}
    private record Wind(Enemy target,long seq,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Scope bound;private Mark mark;private Wind active;
    private int biteReady,markReady,last=-1;
    private long serial=-1;private boolean busy;
    private SandileDuneMark(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static SandileDuneMark candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new SandileDuneMark(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F082 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F082");
        return new SandileDuneMark(r,s,u,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-300;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.ROGUE
            ||!s.groundDark||s.bond==null||s.life==null||s.room==null||s.feet==null||!s.feet.valid()||s.eye==null||!s.eye.valid()
            ||!"cobblemon:sandile".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F082".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;mark=null;active=null;return null;}
        if(bound!=null&&!same(bound,s)){mark=null;active=null;}
        if(mark!=null&&t-mark.since>=100)mark=null;
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e,double range){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.room==s.room&&e.point!=null&&e.point.valid()&&e.alive
            &&e.visibleLoadedHostile&&s.eye.distance2(e.point)<=range*range;
    }
    private static int flank(Scope s,Enemy e){
        var f=e.smoothedFacing;if(f==null||!f.valid()||Math.abs(Math.hypot(f.x(),f.z())-1)>1e-7||f.y()!=0)return 0;
        double x=s.feet.x()-e.point.x(),z=s.feet.z()-e.point.z();
        if(x==0&&z==0)return 0;
        double angle=Math.toDegrees(Math.atan2(f.x()*z-f.z()*x,f.x()*x+f.z()*z));
        double mag=Math.abs(angle);
        return mag>=70&&mag<=135?(angle>0?1:-1):0;
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||seq<0||seq<=serial||active!=null||t<biteReady)return r(State.REFUSED);
            var e=host.exactAim(s,t);if(!target(s,e,2.6))return r(State.REFUSED);
            serial=seq;active=new Wind(e,seq,t+5);return new Result(State.WINDUP,t+5);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var a=active;
            if(s==null||a==null||seq!=a.seq||t<a.due)return r(State.REFUSED);
            active=null;if(t!=a.due)return r(State.REFUSED);
            var e=host.exactAim(s,t);if(!target(s,e,2.6)||!same(e,a.target))return r(State.REFUSED);
            int side=flank(s,e);
            boolean opposite=side!=0&&mark!=null&&same(mark.prey,e)&&side==-mark.side;
            int pct=opposite?155:120;
            var x=host.executeExactOnce(new Attack(s,e,seq,t,pct));
            if(x==null||x==Impact.REFUSED)return r(State.REFUSED);
            biteReady=t+80;
            if(x==Impact.MISS)return r(State.MISS);
            if(opposite)mark=null;
            else if(side!=0&&mark==null&&t>=markReady){
                mark=new Mark(e,side,t);markReady=t+160;return new Result(State.MARKED,t+100);
            }
            return new Result(State.HIT,pct);
        }finally{busy=false;}
    }
}
