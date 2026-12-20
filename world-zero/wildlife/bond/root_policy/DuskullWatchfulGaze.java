package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F041: own Watchful Gaze mark and exclusive Frisk or Grave Stand defense. */
final class DuskullWatchfulGaze {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    record Scope(Read root,Object provisionalGuardian,boolean ghost,Object bond,Object life,Object room,V eye) {}
    record Enemy(UUID id,Object actor,Object room,V contact,boolean eligiblePvE,boolean living,boolean loaded,boolean firstVisible) {}
    record Hit(UUID id,Object action,Enemy attacker,Object victim,int tick,boolean inSight,boolean directOrdinary,boolean pending) {}
    record Gaze(Scope actor,Enemy target,int tick,long cast,int percentB,int observedUntil) {}
    record Defense(Scope actor,Hit hit,int percent) {}
    enum State { OFF,REFUSED,WINDUP,ARMED,BASE,FRISK,STAND }
    enum Skill { GAZE,GRAVE_STAND }
    record Result(State state,int value) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        boolean currentReservedGuardian(Scope scope,int tick);
        Enemy firstVisibleHostile(Scope owner,int tick);
        boolean completeGazeOnce(Gaze exact);
        Hit pendingHit(Scope defender,int tick);
        boolean mitigateOnce(Defense exact);
    }
    private record Cast(Scope actor,Enemy victim,Skill kind,int due,long id) {}
    private record Mark(Enemy enemy,int expires) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashMap<UUID,Mark> marks=new HashMap<>();
    private final HashSet<UUID> incoming=new HashSet<>();
    private Scope bound;
    private Cast pending;
    private int gazeReady,graveReady,friskReady,graveUntil,last=-1;
    private long serial=-1;
    private boolean busy;
    private DuskullWatchfulGaze(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static DuskullWatchfulGaze candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new DuskullWatchfulGaze(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F041 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F041 catalog");
        return new DuskullWatchfulGaze(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refusal(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-360;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life
            &&a.room==b.room&&a.provisionalGuardian==b.provisionalGuardian;
    }
    private boolean valid(Scope s,int tick){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.provisionalGuardian==null||!s.ghost
            ||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()||!"cobblemon:duskull".equals(s.root.species()))return false;
        var d=roots.assess(null,tick,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F041".equals(d.family())&&host.currentReservedGuardian(s,tick);
    }
    private Scope current(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;marks.clear();graveUntil=0;pending=null;return null;}
        if(bound!=null&&!same(bound,s)){marks.clear();graveUntil=0;pending=null;}
        bound=s;
        marks.values().removeIf(m->m.expires<=t);
        return s;
    }
    private static boolean sameEnemy(Enemy a,Enemy b){return a.id.equals(b.id)&&a.actor==b.actor&&a.room==b.room;}
    private boolean enemy(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.actor!=null
            &&e.actor!=s.root.player()&&e.actor!=s.root.pokemon()&&e.room==s.room&&e.eligiblePvE&&e.living&&e.loaded;
    }
    private boolean aim(Scope s,Enemy e){
        return enemy(s,e)&&e.firstVisible&&e.contact!=null&&e.contact.valid()&&s.eye.distance2(e.contact)<=49;
    }
    Result begin(int tick,long cast,Skill kind){
        if(!open(tick))return refusal();
        busy=true;
        try{
            var s=current(tick);
            if(pending!=null&&tick>pending.due)pending=null;
            if(s==null||kind==null||cast<0||cast<=serial||pending!=null
                ||tick<(kind==Skill.GAZE?gazeReady:graveReady))return r(State.REFUSED);
            var e=kind==Skill.GAZE?host.firstVisibleHostile(s,tick):null;
            if(kind==Skill.GAZE&&!aim(s,e))return r(State.REFUSED);
            serial=cast;pending=new Cast(s,e,kind,tick+(kind==Skill.GAZE?5:9),cast);
            return new Result(State.WINDUP,pending.due);
        }finally{busy=false;}
    }
    Result finish(int tick,long cast){
        if(!open(tick))return refusal();
        busy=true;
        try{
            var s=current(tick);var p=pending;
            if(s==null||p==null||p.id!=cast||tick<p.due)return r(State.REFUSED);
            pending=null;
            if(tick!=p.due||!same(s,p.actor))return r(State.REFUSED);
            if(p.kind==Skill.GRAVE_STAND){graveReady=tick+360;graveUntil=tick+80;return new Result(State.ARMED,graveUntil);}
            var e=host.firstVisibleHostile(s,tick);
            if(!aim(s,e)||!sameEnemy(e,p.victim)||!host.completeGazeOnce(new Gaze(s,e,tick,cast,85,tick+120)))return r(State.REFUSED);
            gazeReady=tick+120;marks.put(e.id,new Mark(e,tick+120));
            return new Result(State.ARMED,tick+120);
        }finally{busy=false;}
    }
    Result protect(int tick){
        if(!open(tick))return refusal();
        busy=true;
        try{
            var s=current(tick);if(s==null)return r(State.REFUSED);
            var h=host.pendingHit(s,tick);
            if(h==null||!id(h.id)||h.action==null||h.victim!=s.root.player()||h.tick!=tick||!h.directOrdinary||!h.pending
                ||!enemy(s,h.attacker)||incoming.size()>=65536||!incoming.add(h.id))return r(State.REFUSED);
            var m=marks.get(h.attacker.id);boolean seen=h.inSight&&m!=null&&sameEnemy(h.attacker,m.enemy);
            int stand=tick<graveUntil?(seen?18:10):0;
            int frisk=seen&&tick>=friskReady?12:0;
            if(stand==0&&frisk==0)return r(State.BASE);
            boolean useFrisk=frisk>stand;
            int pct=useFrisk?frisk:stand;
            if(!host.mitigateOnce(new Defense(s,h,pct)))return r(State.REFUSED);
            if(useFrisk)friskReady=tick+160;
            return new Result(useFrisk?State.FRISK:State.STAND,pct);
        }finally{busy=false;}
    }
}
