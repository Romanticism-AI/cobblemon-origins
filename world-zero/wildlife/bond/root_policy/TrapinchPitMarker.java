package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F085: telegraphed, virtual pit with safe entry classification and long shot. */
final class TrapinchPitMarker {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,PIT,ENTERED,HIT,MISS }
    enum Skill { PIT,SPIT }
    enum Tier { NORMAL,ELITE,BOSS }
    enum Commit { REFUSED,MISS,HIT }
    record Scope(Read root,PlayerClass role,boolean ground,Object bond,Object life,Object room,V eye){}
    record Enemy(UUID id,Object body,Object room,V position,Tier tier,boolean loadedHostile,boolean living,boolean visible){}
    record Entry(UUID event,long pit,Enemy target,V before,int tick,boolean verifiedMovement){}
    record Slow(Scope owner,Entry entry,int percent,int expires){}
    record Shot(Scope owner,Enemy target,long seq,int tick,int percentB){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        boolean visibleGround(Scope s,V p,int tick);
        Entry exactEntry(Scope s,long pit,int tick);
        boolean slowOnce(Slow x);
        Enemy exactFirstVisible(Scope s,int tick);
        Commit spitOnce(Shot x);
    }
    private record Pit(long seq,V center,int armed,int expires){}
    private record Wind(Skill skill,long seq,int due,V center,Enemy target){}
    private record Mark(Enemy e,int expires){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> seen=new HashSet<>(),controlled=new HashSet<>();
    private Scope bound;private Wind pending;private Pit pit;private Mark mark;
    private long serial=-1;private int last=-1,pitReady,spitReady,markReady;private boolean busy;
    private TrapinchPitMarker(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static TrapinchPitMarker candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new TrapinchPitMarker(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F085 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F085");
        return new TrapinchPitMarker(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-200;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.HUNTER||!s.ground
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||!"cobblemon:trapinch".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F085".equals(d.family());
    }
    private void clear(){pending=null;pit=null;mark=null;controlled.clear();}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();
        bound=s;
        if(pit!=null&&t>=pit.expires){pit=null;controlled.clear();}
        if(mark!=null&&t>=mark.expires)mark=null;
        return s;
    }
    private boolean enemy(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.room==s.room&&e.position!=null&&e.position.valid()&&e.tier!=null&&e.loadedHostile&&e.living;
    }
    private boolean shot(Scope s,Enemy e){return enemy(s,e)&&e.visible&&s.eye.distance2(e.position)<=225;}
    private boolean point(Scope s,V p,int t){return p!=null&&p.valid()&&s.eye.distance2(p)<=144&&host.visibleGround(s,p,t);}
    Result begin(int t,long seq,Skill skill,V p){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||skill==null||seq<0||seq<=serial||pending!=null||t<(skill==Skill.PIT?pitReady:spitReady))return r(State.REFUSED);
            Enemy e=null;
            if(skill==Skill.PIT){if(!point(s,p,t))return r(State.REFUSED);}
            else{if(p!=null)return r(State.REFUSED);e=host.exactFirstVisible(s,t);if(!shot(s,e))return r(State.REFUSED);}
            serial=seq;pending=new Wind(skill,seq,t+(skill==Skill.PIT?7:5),p,e);return new Result(State.WINDUP,pending.due);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var w=pending;if(s==null||w==null||seq!=w.seq||t<w.due)return r(State.REFUSED);
            pending=null;if(t!=w.due)return r(State.REFUSED);
            if(w.skill==Skill.PIT){
                if(!point(s,w.center,t))return r(State.REFUSED);
                pit=new Pit(seq,w.center,t+12,t+120);controlled.clear();pitReady=t+200;return new Result(State.PIT,pit.armed);
            }
            var e=host.exactFirstVisible(s,t);if(!shot(s,e)||!same(e,w.target))return r(State.REFUSED);
            boolean marked=mark!=null&&same(mark.e,e)&&s.eye.distance2(e.position)>=49;
            int pct=marked?148:118;var x=host.spitOnce(new Shot(s,e,seq,t,pct));
            if(x==null||x==Commit.REFUSED)return r(State.REFUSED);
            spitReady=t+80;
            if(x==Commit.MISS)return r(State.MISS);
            if(marked)mark=null;
            return new Result(State.HIT,pct);
        }finally{busy=false;}
    }
    Result entry(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pit;if(s==null||p==null||t<p.armed)return r(State.REFUSED);
            var x=host.exactEntry(s,p.seq,t);
            if(x==null||!id(x.event)||x.pit!=p.seq||x.tick!=t||!x.verifiedMovement||!enemy(s,x.target)
                ||x.before==null||!x.before.valid()||p.center.distance2(x.before)<=2.4*2.4
                ||p.center.distance2(x.target.position)>2.4*2.4||seen.size()>=65536||!seen.add(x.event))return r(State.REFUSED);
            int slow=x.target.tier==Tier.NORMAL?20:x.target.tier==Tier.ELITE?9:0;
            if(slow>0&&controlled.size()<4096&&controlled.add(x.target.id)
                &&!host.slowOnce(new Slow(s,x,slow,t+(slow==20?30:20))))controlled.remove(x.target.id);
            if(t>=markReady){mark=new Mark(x.target,t+100);markReady=t+160;}
            return new Result(State.ENTERED,mark!=null&&same(mark.e,x.target)?mark.expires:0);
        }finally{busy=false;}
    }
}
