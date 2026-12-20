package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F043: real completed trace charging with one virtual lens and timed Fogfold consumption. */
final class GastlyFogLens {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { LENS,FOLD }
    enum State { OFF,REFUSED,WINDUP,ARMED,CHARGED,FULL,RESOLVED }
    record Scope(Read root,PlayerClass role,boolean ghostPoison,Object bond,Object life,Object room,V eye,V feet) {}
    record Trace(UUID cast,Object actor,Object room,int tick,int launched,boolean actualSuccessfulDirect,boolean noProc,List<V> path) {}
    record Fold(Scope caster,long serial,int tick,V center,int radius,int percentB) {}
    record Result(State state,int value) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        boolean validVisibleLensPoint(Scope caster,V p,int tick);
        Trace completedTrace(Scope caster,int tick);
        boolean resolveFoldOnce(Fold plan);
    }
    private record Lens(V center,int expires,int placed,long creation) {}
    private record Pending(Skill skill,V position,int due,long seq,long lens) {}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> seen=new HashSet<>();
    private Scope bound;
    private Lens lens;
    private Pending pending;
    private int last=-1,lensReady,foldReady,charges;
    private long serial=-1;
    private boolean busy;
    private GastlyFogLens(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static GastlyFogLens candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new GastlyFogLens(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F043 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F043 catalog");
        return new GastlyFogLens(r,s,u,h);
    }
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-300;}
    private static Result r(State s){return new Result(s,0);}
    private Result refused(){return r(host==null?State.OFF:State.REFUSED);}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE
            ||!s.ghostPoison||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||s.feet==null
            ||!s.feet.valid()||!"cobblemon:gastly".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F043".equals(d.family());
    }
    private void clear(){lens=null;charges=0;seen.clear();}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;pending=null;clear();return null;}
        if(bound!=null&&!same(bound,s)){pending=null;clear();}
        bound=s;
        if(lens!=null&&t>=lens.expires)clear();
        return s;
    }
    private boolean point(Scope s,V p,int tick){return p!=null&&p.valid()&&s.eye.distance2(p)<=144&&host.validVisibleLensPoint(s,p,tick);}
    Result begin(int tick,long seq,Skill kind,V p){
        if(!open(tick))return refused();
        busy=true;
        try{
            var s=read(tick);
            if(pending!=null&&tick>pending.due)pending=null;
            if(s==null||kind==null||seq<0||seq<=serial||pending!=null||tick<(kind==Skill.LENS?lensReady:foldReady)
                ||(kind==Skill.LENS?!point(s,p,tick):p!=null))return r(State.REFUSED);
            serial=seq;pending=new Pending(kind,p,tick+(kind==Skill.LENS?8:11),seq,lens==null?-1:lens.creation);
            return new Result(State.WINDUP,pending.due);
        }finally{busy=false;}
    }
    Result finish(int tick,long seq){
        if(!open(tick))return refused();
        busy=true;
        try{
            var s=read(tick);var p=pending;
            if(s==null||p==null||p.seq!=seq||tick<p.due)return r(State.REFUSED);
            pending=null;
            if(tick!=p.due)return r(State.REFUSED);
            if(p.skill==Skill.LENS){
                if(!point(s,p.position,tick))return r(State.REFUSED);
                clear();lens=new Lens(p.position,tick+140,tick,seq);lensReady=tick+160;
                return new Result(State.ARMED,lens.expires);
            }
            if((lens==null?-1:lens.creation)!=p.lens)return r(State.REFUSED);
            int pct=lens==null?85:115+20*charges;
            if(!host.resolveFoldOnce(new Fold(s,seq,tick,lens==null?s.feet:lens.center,lens==null?2:3,pct)))return r(State.REFUSED);
            clear();foldReady=tick+300;
            return new Result(State.RESOLVED,pct);
        }finally{busy=false;}
    }
    Result completed(int tick){
        if(!open(tick))return refused();
        busy=true;
        try{
            var s=read(tick);
            if(s==null||lens==null||tick<=lens.placed)return r(State.REFUSED);
            if(charges>=2)return new Result(State.FULL,2);
            var tr=host.completedTrace(s,tick);
            if(tr==null||tr.cast==null||tr.cast.equals(new UUID(0,0))||tr.actor!=s.root.player()||tr.room!=s.room
                ||tr.tick!=tick||tr.launched<lens.placed||tr.launched>tick||!tr.actualSuccessfulDirect||!tr.noProc||tr.path==null||tr.path.size()<2||tr.path.size()>128
                ||seen.size()>=4096||!seen.add(tr.cast))return r(State.REFUSED);
            for(var pt:tr.path)if(pt==null||!pt.valid())return r(State.REFUSED);
            for(int i=1;i<tr.path.size();i++)if(crosses(tr.path.get(i-1),tr.path.get(i),lens.center))return new Result(State.CHARGED,++charges);
            return r(State.REFUSED);
        }finally{busy=false;}
    }
    private static boolean crosses(V a,V b,V c){
        double x=b.x()-a.x(),y=b.y()-a.y(),z=b.z()-a.z();
        double d=x*x+y*y+z*z;
        if(d==0||!Double.isFinite(d))return false;
        double t=Math.min(1,Math.max(0,((c.x()-a.x())*x+(c.y()-a.y())*y+(c.z()-a.z())*z)/d));
        return new V(a.x()+t*x,a.y()+t*y,a.z()+t*z).distance2(c)<=6.25;
    }
}
