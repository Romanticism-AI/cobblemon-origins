package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F056: one personal Signal Flash mark and movement-qualified Pursuit Current. */
final class ShinxPursuitCurrent {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { SIGNAL,PURSUIT }
    enum State { OFF,REFUSED,WINDUP,MARKED,HIT,MISS }
    enum Impact { REFUSED,MISS,ACTUAL_HIT }
    record Scope(Read root,PlayerClass role,boolean electric,Object bond,Object life,Object room,V feet,V eye){}
    record Enemy(UUID id,Object body,Object room,V point,boolean visibleLoadedHostile,boolean alive){}
    record Progress(Object body,Object room,long mark,UUID prey,int from,int to,boolean authoritativeVoluntary,double netToward){}
    record Attack(Scope caster,Enemy enemy,Skill skill,long seq,int tick,int percentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Enemy exactAim(Scope caster,Skill skill,int tick);
        Progress approach(Scope caster,Enemy e,long mark,int from,int tick);
        Impact executeExactOnce(Attack a);
    }
    private record Mark(Enemy prey,V origin,int since,long seq){}
    private record Wind(Skill kind,Enemy target,long seq,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Scope bound;private Mark mark;private Wind active;
    private int signalReady,pursuitReady,last=-1;
    private long serial=-1;private boolean busy;
    private ShinxPursuitCurrent(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static ShinxPursuitCurrent candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new ShinxPursuitCurrent(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F056 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F056");
        return new ShinxPursuitCurrent(r,s,u,h);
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
            ||!s.electric||s.bond==null||s.life==null||s.room==null||s.feet==null||!s.feet.valid()||s.eye==null||!s.eye.valid()
            ||!"cobblemon:shinx".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F056".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;mark=null;active=null;return null;}
        if(bound!=null&&!same(bound,s)){mark=null;active=null;}
        if(mark!=null&&t-mark.since>=120)mark=null;
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e,int range){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.room==s.room&&e.point!=null&&e.point.valid()&&e.alive
            &&e.visibleLoadedHostile&&s.eye.distance2(e.point)<=range*range;
    }
    Result begin(int t,long seq,Skill k){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||k==null||seq<0||seq<=serial||active!=null||t<(k==Skill.SIGNAL?signalReady:pursuitReady))
                return r(State.REFUSED);
            var e=host.exactAim(s,k,t);if(!target(s,e,k==Skill.SIGNAL?11:4))return r(State.REFUSED);
            serial=seq;active=new Wind(k,e,seq,t+(k==Skill.SIGNAL?3:7));return new Result(State.WINDUP,active.due);
        }finally{busy=false;}
    }
    private boolean qualifies(Scope s,Enemy e,int t){
        var m=mark;
        if(m==null||!same(m.prey,e)||t-m.since>80
            ||Math.sqrt(m.origin.distance2(e.point))-Math.sqrt(s.feet.distance2(e.point))<2)return false;
        var progress=host.approach(s,e,m.seq,m.since,t);
        return progress!=null&&progress.body==s.root.player()&&progress.room==s.room&&progress.mark==m.seq&&e.id.equals(progress.prey)
            &&progress.from==m.since&&progress.to==t&&progress.authoritativeVoluntary&&Double.isFinite(progress.netToward)
            &&progress.netToward>=2;
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);var a=active;
            if(s==null||a==null||seq!=a.seq||t<a.due)return r(State.REFUSED);
            active=null;if(t!=a.due)return r(State.REFUSED);
            var e=host.exactAim(s,a.kind,t);if(!target(s,e,a.kind==Skill.SIGNAL?11:4)||!same(e,a.target))return r(State.REFUSED);
            boolean enhance=a.kind==Skill.PURSUIT&&qualifies(s,e,t);
            int pct=a.kind==Skill.SIGNAL?70:enhance?170:145;
            var x=host.executeExactOnce(new Attack(s,e,a.kind,seq,t,pct));
            if(x==null||x==Impact.REFUSED)return r(State.REFUSED);
            if(a.kind==Skill.SIGNAL)signalReady=t+160;else pursuitReady=t+300;
            if(x==Impact.MISS)return r(State.MISS);
            if(a.kind==Skill.SIGNAL){mark=new Mark(e,s.feet,t,seq);return new Result(State.MARKED,t+120);}
            if(enhance)mark=null;
            return new Result(State.HIT,pct);
        }finally{busy=false;}
    }
}
