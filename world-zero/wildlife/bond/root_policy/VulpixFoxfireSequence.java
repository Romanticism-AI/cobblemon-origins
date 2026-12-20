package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F086: fixed three virtual markers, then one per-foe Foxfire plan. */
final class VulpixFoxfireSequence{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { BRUSHFIRE,FOXFIRE }
    enum State { OFF,REFUSED,WINDUP,MARKED,RESOLVED }
    record Scope(Read root,PlayerClass role,boolean fire,Object bond,Object life,Object room,V eye,V feet){}
    record Enemy(UUID id,Object body,Object room,V p,boolean exactVisibleLoadedHostile,boolean alive){}
    record Fire(Scope owner,long seq,int tick,List<V> origins,double radius,List<Enemy> victims,int percentB,int presentationTicks){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        boolean validVisibleGround(Scope s,V p,int tick);
        List<Enemy> exactArea(Scope s,List<V> positions,double radius,int tick);
        boolean resolveOnce(Fire exact);
    }
    private record Mark(long seq,List<V> points,int expires){}
    private record Wind(Skill kind,long seq,int due,List<V> points,long mark){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Scope bound;private Mark mark;private Wind pending;private long serial=-1;
    private int last=-1,brushReady,fireReady;private boolean busy;
    private VulpixFoxfireSequence(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static VulpixFoxfireSequence candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new VulpixFoxfireSequence(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F086 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F086");
        return new VulpixFoxfireSequence(r,s,u,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-340;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE||!s.fire
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||s.feet==null||!s.feet.valid()
            ||!"cobblemon:vulpix".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F086".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;mark=null;pending=null;return null;}
        if(bound!=null&&!same(bound,s)){mark=null;pending=null;}
        bound=s;if(mark!=null&&t>=mark.expires)mark=null;return s;
    }
    private boolean points(Scope s,List<V> p,int t){
        if(p==null||p.size()!=3)return false;
        for(var v:p)if(v==null||!v.valid()||s.eye.distance2(v)>121||!host.validVisibleGround(s,v,t))return false;
        var a=p.get(0);var b=p.get(1);var c=p.get(2);
        double dx=b.x()-a.x(),dz=b.z()-a.z();
        return Math.abs(Math.hypot(dx,dz)-1.4)<1e-7
            &&Math.abs(c.x()-b.x()-dx)<1e-7&&Math.abs(c.z()-b.z()-dz)<1e-7;
    }
    private boolean target(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.room==s.room&&e.p!=null&&e.p.valid()&&e.exactVisibleLoadedHostile&&e.alive;
    }
    Result begin(int t,long seq,Skill kind,List<V> p){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||kind==null||seq<0||seq<=serial||pending!=null||t<(kind==Skill.BRUSHFIRE?brushReady:fireReady))return r(State.REFUSED);
            if(kind==Skill.BRUSHFIRE?!points(s,p,t):p!=null)return r(State.REFUSED);
            serial=seq;pending=new Wind(kind,seq,t+(kind==Skill.BRUSHFIRE?7:12),p==null?null:List.copyOf(p),mark==null?-1:mark.seq);
            return new Result(State.WINDUP,pending.due);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pending;if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due)return r(State.REFUSED);
            if(p.kind==Skill.BRUSHFIRE){
                if(!points(s,p.points,t))return r(State.REFUSED);
                mark=new Mark(seq,p.points,t+120);brushReady=t+140;return new Result(State.MARKED,mark.expires);
            }
            if((mark==null?-1:mark.seq)!=p.mark)return r(State.REFUSED);
            var positions=new ArrayList<V>();double radius=mark==null?2:2.2;
            if(mark==null)positions.add(s.feet);
            else for(var q:mark.points)if(host.validVisibleGround(s,q,t))positions.add(q);
            if(positions.isEmpty())return r(State.REFUSED);
            var centers=List.copyOf(positions);var raw=host.exactArea(s,centers,radius,t);
            if(raw==null||raw.size()>512)return r(State.REFUSED);
            var victims=new java.util.LinkedHashMap<UUID,Enemy>();var exactBodies=java.util.Collections.newSetFromMap(new java.util.IdentityHashMap<Object,Boolean>());
            for(var e:raw){
                if(!target(s,e)||centers.stream().noneMatch(center->center.distance2(e.p)<=radius*radius))continue;
                var previous=victims.putIfAbsent(e.id,e);
                if(previous!=null&&(previous.body!=e.body||!previous.equals(e)))return r(State.REFUSED);
                if(previous==null&&!exactBodies.add(e.body))return r(State.REFUSED);
            }
            if(!host.resolveOnce(new Fire(s,seq,t,centers,radius,List.copyOf(victims.values()),125,9)))return r(State.REFUSED);
            mark=null;fireReady=t+340;return new Result(State.RESOLVED,victims.size());
        }finally{busy=false;}
    }
}
