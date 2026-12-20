package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F084: genuine close stable hits grant Heat, spent once by Hearth Kick. */
final class TorchicHearthKick{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,HEAT,WINDUP,KICK }
    record Scope(Read root,PlayerClass role,boolean fire,Object bond,Object life,Object room,V eye,V facing){}
    record Hit(UUID cast,Object actor,Object room,int tick,double range,double priorDisplacement,int priorTicks,
               boolean actualDirectHostileBondHit,boolean sourcedByOwnMoveOrProc){}
    record Kick(Scope caster,long seq,int tick,V facing,int fullAngle,double reach,int percentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Hit exactSettledCast(Scope owner,int tick);
        boolean kickOnce(Kick exact);
    }
    private record Wind(long seq,int due,V facing){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> used=new HashSet<>();
    private Scope bound;private Wind pending;
    private int last=-1,ready,heatReady;private final int[] heat=new int[3];private long serial=-1;private boolean busy;
    private TorchicHearthKick(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static TorchicHearthKick candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new TorchicHearthKick(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F084 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F084");
        return new TorchicHearthKick(r,s,u,h);
    }
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-320;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.WARRIOR||!s.fire
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||s.facing==null||!s.facing.valid()
            ||Math.abs(s.facing.distance2(new V(0,0,0))-1)>1e-7||!"cobblemon:torchic".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F084".equals(d.family());
    }
    private void clear(){java.util.Arrays.fill(heat,0);pending=null;}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        for(int i=0;i<heat.length;i++)if(t>=heat[i])heat[i]=0;
        bound=s;return s;
    }
    private int count(){int hits=0;for(int exp:heat)if(exp>0)hits++;return hits;}
    Result hit(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||t<heatReady||count()==3)return r(State.REFUSED);
            var x=host.exactSettledCast(s,t);
            if(x==null||x.cast==null||x.cast.equals(new UUID(0,0))||x.actor!=s.root.player()||x.room!=s.room||x.tick!=t
                ||!x.actualDirectHostileBondHit||x.sourcedByOwnMoveOrProc||!Double.isFinite(x.range)||x.range<0||x.range>3
                ||!Double.isFinite(x.priorDisplacement)||x.priorDisplacement<0||x.priorDisplacement>=1||x.priorTicks!=16
                ||used.size()>=65536||!used.add(x.cast))return r(State.REFUSED);
            for(int i=0;i<heat.length;i++)if(heat[i]==0){heat[i]=t+120;break;}
            heatReady=t+20;return new Result(State.HEAT,count());
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<ready)return r(State.REFUSED);
            serial=seq;pending=new Wind(seq,t+11,s.facing);return new Result(State.WINDUP,t+11);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due||!s.facing.equals(p.facing))return r(State.REFUSED);
            int pct=140+22*count();
            if(!host.kickOnce(new Kick(s,seq,t,p.facing,85,2.9,pct)))return r(State.REFUSED);
            ready=t+320;java.util.Arrays.fill(heat,0);return new Result(State.KICK,pct);
        }finally{busy=false;}
    }
}
