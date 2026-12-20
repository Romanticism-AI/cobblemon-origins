package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F049 Night Powder; markers are not potion poison or damage. */
final class OddishNightPowder {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=6,CD=160,LIFE=120,INTERVAL=40;
    enum Mode { VIOLET,GREEN }
    enum State { OFF,REFUSED,WINDUP,ARMED,PULSE,NO_PULSE }
    enum Kind { NORMAL,ELITE,BOSS,OTHER }
    record Scope(Read root,PlayerClass role,boolean grassPoison,Object bond,Object life,Object room,V eye) {}
    record Aim(V center,boolean allowed,boolean loaded,boolean visible,Object room) {}
    record Target(UUID id,Object entity,Object room,V contact,Kind kind,boolean exactHostile,boolean living,boolean visible,boolean loaded) {}
    record Effect(Target target,int percentSlow,int expires,boolean ownedVioletMark) {}
    record Plan(UUID owner,Object room,V center,long cast,Mode mode,int tick,List<Effect> effects) {}
    record Result(State state,int due,Mode mode) {}
    interface Host {
        Scope scope(UUID owner,int tick);
        Aim point(Scope owner,V intended,int tick);
        List<Target> area(Scope owner,V center,int tick);
        boolean settleExactOnce(Scope owner,Plan plan);
    }
    private record Pending(Scope owner,V center,int due,long cast) {}
    private record Zone(Scope owner,V center,int placed,long cast,Mode mode) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread thread=Thread.currentThread();
    private Pending pending;
    private Zone zone;
    private Mode next=Mode.VIOLET;
    private int last=-1,ready;
    private long serial=-1;
    private boolean busy;
    private OddishNightPowder(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static OddishNightPowder candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new OddishNightPowder(null,null,null,null);
        if(r==null||s==null||u==null||h==null||catalog==null)throw new IllegalArgumentException("missing F049 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F049 catalog");
        return new OddishNightPowder(r,s,u,h);
    }
    private boolean valid(Scope s,int tick){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.MAGE
            ||!s.grassPoison||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:oddish".equals(s.root.species()))return false;
        var d=roots.assess(s.role,tick,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F049".equals(d.family());
    }
    private static boolean scope(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private boolean point(Scope s,V p,int t){
        if(p==null||!p.valid()||s.eye.distance2(p)>121)return false;
        var read=host.point(s,p,t);
        return read!=null&&read.room==s.room&&p.equals(read.center)&&read.allowed&&read.loaded&&read.visible;
    }
    private boolean open(int tick){return host!=null&&!busy&&Thread.currentThread()==thread&&tick>=0&&tick>=last&&tick<=Integer.MAX_VALUE-CD-LIFE;}
    private static Result r(State s){return new Result(s,-1,null);}
    Result begin(int tick,long cast,V center){
        if(!open(tick))return r(host==null?State.OFF:State.REFUSED);
        busy=true;
        try{
            if(pending!=null&&tick>pending.due)pending=null;
            if(cast<0||cast<=serial||pending!=null||tick<ready)return r(State.REFUSED);
            var s=host.scope(owner,tick);
            if(!valid(s,tick)||!point(s,center,tick))return r(State.REFUSED);
            last=tick;serial=cast;pending=new Pending(s,center,tick+CAST,cast);
            return new Result(State.WINDUP,pending.due,null);
        }finally{busy=false;}
    }
    Result finish(int tick,long cast){
        if(!open(tick))return r(host==null?State.OFF:State.REFUSED);
        busy=true;
        try{
            var p=pending;
            if(p==null||p.cast!=cast||tick<p.due)return r(State.REFUSED);
            pending=null;last=tick;
            var s=host.scope(owner,tick);
            if(tick!=p.due||!valid(s,tick)||!scope(s,p.owner)||!point(s,p.center,tick))return r(State.REFUSED);
            zone=new Zone(s,p.center,tick,cast,next);
            next=next==Mode.VIOLET?Mode.GREEN:Mode.VIOLET;ready=tick+CD;
            return new Result(State.ARMED,tick+INTERVAL,zone.mode);
        }finally{busy=false;}
    }
    private int emitted=-1;
    Result pulse(int tick){
        if(!open(tick))return r(host==null?State.OFF:State.REFUSED);
        busy=true;
        try{
            last=tick;var z=zone;
            if(z==null)return r(State.NO_PULSE);
            var s=host.scope(owner,tick);
            if(!valid(s,tick)||!scope(s,z.owner)){zone=null;return r(State.REFUSED);}
            int elapsed=tick-z.placed;
            if(elapsed>LIFE){zone=null;return r(State.NO_PULSE);}
            if(elapsed<=0||elapsed%INTERVAL!=0||tick==emitted)return r(State.NO_PULSE);
            emitted=tick;
            if(elapsed==LIFE)zone=null;
            var targets=host.area(s,z.center,tick);
            if(targets==null||targets.size()>4096)return r(State.REFUSED);
            var exact=new HashSet<UUID>();var effects=new ArrayList<Effect>();
            for(var e:targets){
                if(e==null||e.id==null||e.id.equals(new UUID(0,0))||e.entity==null||e.contact==null||!e.contact.valid()
                    ||e.room!=s.room||e.entity==s.root.player()||e.entity==s.root.pokemon()||owner.equals(e.id)
                    ||s.root.pokemonId().equals(e.id)||e.kind==null||e.kind==Kind.OTHER||!e.exactHostile
                    ||!e.living||!e.visible||!e.loaded||z.center.distance2(e.contact)>9)continue;
                if(!exact.add(e.id))return r(State.REFUSED);
                if(z.mode==Mode.VIOLET)effects.add(new Effect(e,0,tick+80,true));
                else if(e.kind==Kind.NORMAL)effects.add(new Effect(e,15,tick+20,false));
            }
            if(!host.settleExactOnce(s,new Plan(owner,s.room,z.center,z.cast,z.mode,tick,List.copyOf(effects))))return r(State.REFUSED);
            return new Result(State.PULSE,-1,z.mode);
        }finally{busy=false;}
    }
}
