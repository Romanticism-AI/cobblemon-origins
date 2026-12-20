package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F058: exact Psyshock Pressure and one atomic per-target Collapse. */
final class SolosisPressureCollapse {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { PSYSHOCK,COLLAPSE }
    enum State { OFF,REFUSED,WINDUP,HIT,MISS,DISCHARGED }
    enum Impact { REFUSED,MISS,ACTUAL_DIRECT_HIT }
    record Scope(Read root,PlayerClass role,boolean psychic,Object bond,Object life,Object fight,V eye){}
    record Enemy(UUID id,Object body,Object fight,V hitpoint,boolean loadedVisibleHostile,boolean alive){}
    record Shot(Scope s,Enemy target,long seq,int tick,int percentB){}
    record Blast(Enemy target,int ownedPressure,int percentB){}
    record Collapse(Scope s,long seq,int tick,V center,java.util.List<Blast> exact){}
    record Result(State state,int value){}
    interface Host {
        Scope scope(UUID owner,int tick);
        Enemy first(Scope owner,int tick);
        Impact psyshockOnce(Shot exact);
        boolean validPoint(Scope owner,V center,int tick);
        java.util.List<Enemy> radius(Scope owner,V center,int tick);
        boolean collapseOnce(Collapse exact);
    }
    private record Windup(Skill kind,long seq,int due,Enemy target,V center){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private Scope bound;private Windup active;
    private record Pressure(Enemy subject,int count,int expires){}
    private final java.util.HashMap<UUID,Pressure> pressure=new java.util.HashMap<>();
    private int shockReady,collapseReady,last=-1;
    private long serial=-1;private boolean busy;
    private SolosisPressureCollapse(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static SolosisPressureCollapse candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new SolosisPressureCollapse(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F058 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F058");
        return new SolosisPressureCollapse(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&thread==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-300;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.fight==b.fight;
    }
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE||!s.psychic
            ||s.bond==null||s.life==null||s.fight==null||s.eye==null||!s.eye.valid()||!"cobblemon:solosis".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F058".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;active=null;pressure.clear();return null;}
        if(bound!=null&&!same(bound,s)){active=null;pressure.clear();}
        pressure.values().removeIf(q->t>=q.expires);
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e){return eligible(s,e)&&s.eye.distance2(e.hitpoint)<=169;}
    private boolean eligible(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.fight==s.fight&&e.hitpoint!=null&&e.hitpoint.valid()&&e.loadedVisibleHostile&&e.alive;
    }
    private boolean point(Scope s,V c,int t){return c!=null&&c.valid()&&s.eye.distance2(c)<=144&&host.validPoint(s,c,t);}
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.fight==b.fight;}
    Result begin(int t,long seq,Skill k,V c){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||k==null||seq<0||seq<=serial||active!=null||t<(k==Skill.PSYSHOCK?shockReady:collapseReady))return r(State.REFUSED);
            Enemy e=null;
            if(k==Skill.PSYSHOCK){if(c!=null)return r(State.REFUSED);e=host.first(s,t);if(!target(s,e))return r(State.REFUSED);}
            else if(!point(s,c,t))return r(State.REFUSED);
            serial=seq;active=new Windup(k,seq,t+(k==Skill.PSYSHOCK?5:9),e,c);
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
            if(a.kind==Skill.PSYSHOCK){
                var e=host.first(s,t);
                if(!target(s,e)||!same(e,a.target)||pressure.size()>=256&&!pressure.containsKey(e.id))return r(State.REFUSED);
                var x=host.psyshockOnce(new Shot(s,e,seq,t,100));
                if(x==null||x==Impact.REFUSED)return r(State.REFUSED);
                shockReady=t+80;if(x==Impact.MISS)return r(State.MISS);
                var prior=pressure.get(e.id);int count=prior!=null&&same(e,prior.subject)?Math.min(2,prior.count+1):1;
                pressure.put(e.id,new Pressure(e,count,t+140));return new Result(State.HIT,count);
            }
            if(!point(s,a.center,t))return r(State.REFUSED);
            var hosts=host.radius(s,a.center,t);if(hosts==null||hosts.size()>256)return r(State.REFUSED);
            var exact=new java.util.ArrayList<Blast>();var ids=new java.util.HashSet<UUID>();
            var held=new java.util.HashMap<UUID,Pressure>();
            for(var e:hosts){
                if(!eligible(s,e)||a.center.distance2(e.hitpoint)>9)continue;
                if(!ids.add(e.id))return r(State.REFUSED);
                var q=pressure.get(e.id);int n=q!=null&&same(e,q.subject)?q.count:0;
                if(n>0)held.put(e.id,q);
                exact.add(new Blast(e,n,95+35*n));
            }
            for(var key:held.keySet())pressure.remove(key);
            if(!host.collapseOnce(new Collapse(s,seq,t,a.center,java.util.List.copyOf(exact)))){
                pressure.putAll(held);return r(State.REFUSED);
            }
            collapseReady=t+300;
            return new Result(State.DISCHARGED,held.size());
        }finally{busy=false;}
    }
}
