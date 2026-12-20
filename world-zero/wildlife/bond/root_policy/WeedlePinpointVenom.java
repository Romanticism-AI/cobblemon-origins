package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F062: exact own Venom, reactive Poison Point and atomic Pinpoint Venom. */
final class WeedlePinpointVenom {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum Skill { STING,PINPOINT }
    enum State { OFF,REFUSED,WINDUP,HIT,MISS,DISCHARGED }
    enum Impact { REFUSED,MISS,ACTUAL_DIRECT_HIT }
    record Scope(Read root,PlayerClass role,boolean bugPoison,Object bond,Object life,Object fight,V eye){}
    record Enemy(UUID id,Object body,Object fight,V hitpoint,boolean loadedHostile,boolean alive,boolean visible){}
    record Shot(Scope s,Enemy target,long seq,int tick,int percentB){}
    record Wound(UUID id,Object action,Enemy attacker,Object victim,int tick,boolean actualHostileDirect){}
    record Result(State state,int value){}
    interface Host {
        Scope scope(UUID owner,int tick);
        Enemy first(Scope owner,int tick);
        Impact executeOnce(Shot exact,Skill skill);
        Wound exactPostDamage(Scope owner,int tick);
    }
    private record Windup(Skill kind,long seq,int due,Enemy target){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread thread=Thread.currentThread();
    private Scope bound;private Windup active;
    private record Venom(Enemy subject,int count,int expires){}
    private final java.util.HashMap<UUID,Venom> venom=new java.util.HashMap<>();
    private int stingReady,pinReady,reactReady,last=-1;
    private final java.util.HashSet<UUID> wounds=new java.util.HashSet<>();
    private long serial=-1;private boolean busy;
    private WeedlePinpointVenom(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static WeedlePinpointVenom candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new WeedlePinpointVenom(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F062 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F062");
        return new WeedlePinpointVenom(r,s,u,h);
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
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.ROGUE||!s.bugPoison
            ||s.bond==null||s.life==null||s.fight==null||s.eye==null||!s.eye.valid()||!"cobblemon:weedle".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F062".equals(d.family());
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;active=null;venom.clear();return null;}
        if(bound!=null&&!same(bound,s)){active=null;venom.clear();}
        venom.values().removeIf(q->t>=q.expires);
        bound=s;return s;
    }
    private boolean target(Scope s,Enemy e,int range){return eligible(s,e)&&e.visible&&s.eye.distance2(e.hitpoint)<=range*range;}
    private boolean eligible(Scope s,Enemy e){
        return e!=null&&id(e.id)&&!owner.equals(e.id)&&!s.root.pokemonId().equals(e.id)&&e.body!=null&&e.body!=s.root.player()
            &&e.body!=s.root.pokemon()&&e.fight==s.fight&&e.hitpoint!=null&&e.hitpoint.valid()&&e.loadedHostile&&e.alive;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.fight==b.fight;}
    private int add(Enemy e,int t){
        var prior=venom.get(e.id);int count=prior!=null&&same(e,prior.subject)?Math.min(3,prior.count+1):1;
        venom.put(e.id,new Venom(e,count,t+140));return count;
    }
    Result retaliate(int t){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(s==null||t<reactReady)return r(State.REFUSED);
            var x=host.exactPostDamage(s,t);
            if(x==null||!id(x.id)||x.action==null||x.victim!=s.root.player()||x.tick!=t||!x.actualHostileDirect
                ||!eligible(s,x.attacker)||s.eye.distance2(x.attacker.hitpoint)>6.25||wounds.size()>=65536||!wounds.add(x.id)
                ||venom.size()>=256&&!venom.containsKey(x.attacker.id))return r(State.REFUSED);
            reactReady=t+200;return new Result(State.HIT,add(x.attacker,t));
        }finally{busy=false;}
    }
    Result begin(int t,long seq,Skill k){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(active!=null&&t>active.due)active=null;
            if(s==null||k==null||seq<0||seq<=serial||active!=null||t<(k==Skill.STING?stingReady:pinReady))return r(State.REFUSED);
            var e=host.first(s,t);if(!target(s,e,k==Skill.STING?4:3))return r(State.REFUSED);
            serial=seq;active=new Windup(k,seq,t+(k==Skill.STING?3:7),e);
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
            boolean sting=a.kind==Skill.STING;
            var e=host.first(s,t);
            if(!target(s,e,sting?4:3)||!same(e,a.target)||sting&&venom.size()>=256&&!venom.containsKey(e.id))return r(State.REFUSED);
            var v=venom.get(e.id);boolean own=!sting&&v!=null&&same(v.subject,e);
            int pct=sting?92:110+25*(own?v.count:0);
            if(own)venom.remove(e.id);
            var x=host.executeOnce(new Shot(s,e,seq,t,pct),a.kind);
            if(x==null||x==Impact.REFUSED){if(own)venom.put(e.id,v);return r(State.REFUSED);}
            if(sting)stingReady=t+80;else pinReady=t+300;
            if(x==Impact.MISS)return r(State.MISS);
            return sting?new Result(State.HIT,add(e,t)):new Result(State.DISCHARGED,pct);
        }finally{busy=false;}
    }
}
