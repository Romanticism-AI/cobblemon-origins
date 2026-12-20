package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F044: a breakable nonphysical thread and exact bound/unbound Volt Tap. */
final class JoltikClingThread {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { THREAD,VOLT }
    enum State { OFF,REFUSED,EMPTY,WINDUP,ANCHORED,HIT }
    record Scope(Read root,PlayerClass job,boolean bugElectric,Object life,Object bond,Object room,V eye) {}
    record Enemy(UUID id,Object body,Object room,V contact,boolean hostile,boolean alive,boolean loaded,boolean clear,boolean front) {}
    record Tap(Scope actor,Enemy foe,long cast,int tick,int percentB,boolean usesAnchor) {}
    record Result(State state,int value) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        Enemy firstVisible(Scope s,int tick);
        Enemy exactTarget(Scope s,UUID victim,int tick);
        boolean tapOnce(Tap exact);
    }
    private record ThreadAnchor(Enemy target,int expires) {}
    private record Pending(Skill skill,Enemy target,boolean anchored,int due,long serial) {}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private ThreadAnchor anchor;
    private Pending pending;
    private Scope bound;
    private int last=-1,threadReady,tapReady;
    private long lastSerial=-1;
    private boolean busy;
    private JoltikClingThread(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static JoltikClingThread candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new JoltikClingThread(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F044 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F044 catalog");
        return new JoltikClingThread(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refused(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-260;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.job!=PlayerClass.ROGUE
            ||!s.bugElectric||s.life==null||s.bond==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:joltik".equals(s.root.species()))return false;
        var d=roots.assess(s.job,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F044".equals(d.family());
    }
    private boolean target(Scope s,Enemy e,double radius,boolean front){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.room==s.room&&e.contact!=null&&e.contact.valid()&&e.hostile&&e.alive&&e.loaded
            &&e.clear&&(!front||e.front)&&s.eye.distance2(e.contact)<=radius*radius;
    }
    private int lastChecked=-1;
    private Enemy currentAnchor;
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);currentAnchor=null;
        if(!valid(s,t)){pending=null;anchor=null;bound=null;return null;}
        if(bound!=null&&!same(bound,s)){pending=null;anchor=null;}
        bound=s;
        if(anchor!=null){
            var a=anchor;
            Enemy now=t<a.expires&&(t==lastChecked||t==lastChecked+1)?host.exactTarget(s,a.target.id,t):null;
            if(target(s,now,9,false)&&same(now,a.target)){currentAnchor=now;lastChecked=t;}
            else anchor=null;
        }
        return s;
    }
    Result tick(int t){
        if(!open(t))return refused();
        busy=true;
        try{
            if(read(t)==null)return r(State.REFUSED);
            return anchor==null?r(State.EMPTY):new Result(State.ANCHORED,anchor.expires);
        }finally{busy=false;}
    }
    Result begin(int t,long seq,Skill kind){
        if(!open(t))return refused();
        busy=true;
        try{
            var s=read(t);
            if(pending!=null&&t>pending.due)pending=null;
            if(s==null||kind==null||seq<0||seq<=lastSerial||pending!=null||t<(kind==Skill.THREAD?threadReady:tapReady))
                return r(State.REFUSED);
            boolean attached=kind==Skill.VOLT&&anchor!=null;
            var e=attached?currentAnchor:host.firstVisible(s,t);
            if(!target(s,e,kind==Skill.THREAD?8:attached?5:2.7,!attached))return r(State.REFUSED);
            lastSerial=seq;pending=new Pending(kind,e,attached,t+(kind==Skill.THREAD?4:6),seq);
            return new Result(State.WINDUP,pending.due);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refused();
        busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||p.serial!=seq||t<p.due)return r(State.REFUSED);
            pending=null;
            if(t!=p.due)return r(State.REFUSED);
            var e=p.anchored?currentAnchor:host.firstVisible(s,t);
            if(!target(s,e,p.skill==Skill.THREAD?8:p.anchored?5:2.7,!p.anchored)||!same(e,p.target))return r(State.REFUSED);
            if(p.skill==Skill.THREAD){threadReady=t+180;anchor=new ThreadAnchor(e,t+100);lastChecked=t;return new Result(State.ANCHORED,t+100);}
            int pct=p.anchored?155:115;
            if(!host.tapOnce(new Tap(s,e,seq,t,pct,p.anchored)))return r(State.REFUSED);
            tapReady=t+260;
            return new Result(State.HIT,pct);
        }finally{busy=false;}
    }
}
