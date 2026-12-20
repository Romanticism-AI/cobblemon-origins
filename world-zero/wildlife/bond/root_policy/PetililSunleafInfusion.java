package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F079 actual in-combat Sun Grain, atomically spent on one valid ally shield. */
final class PetililSunleafInfusion {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,APPLIED,GRAIN }
    record Scope(Read root,PlayerClass role,boolean grass,Object bond,Object life,Object room,V eye,int b,boolean genuineCombat){}
    record Ally(UUID account,Object body,Object room,Object session,V contact,boolean visibleLoaded,boolean consentAndAlly,
                int current,int maximum){}
    record Action(UUID id,Object actor,Object room,int tick,boolean exactBond,boolean effectiveHealOrDirectDamage,
                  boolean notEcho){}
    record Plan(Scope owner,Ally recipient,long cast,int tick,int shield,int expires,int grains){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID caster,int tick);
        Ally exactRecipient(Scope s,UUID recipient,int tick);
        Action completedAction(Scope owner,int tick);
        /** One exact recipient shield settlement; enforce no stacking with prior infusion or Aromatic Guard. */
        boolean settleOnce(Plan p);
    }
    private record Cast(Scope actor,Ally target,long seq,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Cast pending;private long serial=-1;private int last=-1,ready;private boolean busy;
    private Scope bound;
    private int grains,expires,grainReady;
    private final java.util.HashSet<UUID> events=new java.util.HashSet<>();
    private PetililSunleafInfusion(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static PetililSunleafInfusion candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new PetililSunleafInfusion(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F079 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F079");
        return new PetililSunleafInfusion(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-360;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Ally a,Ally b){return a.account.equals(b.account)&&a.body==b.body&&a.room==b.room&&a.session==b.session;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.PRIEST
            ||!s.grass||s.b<=0||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:petilil".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F079".equals(d.family());
    }
    private boolean ally(Scope s,Ally a,UUID id){
        return a!=null&&id.equals(a.account)&&a.body!=null&&a.body!=s.root.pokemon()&&!id.equals(s.root.pokemonId())
            &&a.room==s.room&&a.session!=null&&a.contact!=null&&a.contact.valid()&&a.visibleLoaded
            &&s.eye.distance2(a.contact)<=100&&a.current>0&&a.maximum>=a.current
            &&!owner.equals(id)&&a.body!=s.root.player()&&a.consentAndAlly;
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){pending=null;bound=null;grains=0;return null;}
        if(bound!=null&&!same(bound,s)){pending=null;grains=0;}
        bound=s;if(t>=expires)grains=0;
        return s;
    }
    Result action(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||!s.genuineCombat||t<grainReady)return r(State.REFUSED);
            var x=host.completedAction(s,t);
            if(x==null||!id(x.id)||x.actor!=s.root.player()||x.room!=s.room||x.tick!=t||!x.exactBond
                ||!x.effectiveHealOrDirectDamage||!x.notEcho||events.size()>=65536||!events.add(x.id))return r(State.REFUSED);
            grains=Math.min(3,grains+1);expires=t+360;grainReady=t+60;
            return new Result(State.GRAIN,grains);
        }finally{busy=false;}
    }
    Result begin(int t,long seq,UUID recipient){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<ready||!id(recipient))return r(State.REFUSED);
            var a=host.exactRecipient(s,recipient,t);if(!ally(s,a,recipient))return r(State.REFUSED);
            serial=seq;pending=new Cast(s,a,seq,t+12);return new Result(State.WINDUP,t+12);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due||!same(s,p.actor))return r(State.REFUSED);
            var a=host.exactRecipient(s,p.target.account,t);
            if(!ally(s,a,p.target.account)||!same(a,p.target))return r(State.REFUSED);
            int amount=(int)Math.min(Integer.MAX_VALUE,(long)s.b*(75+35*grains)/100);
            if(amount<=0||!host.settleOnce(new Plan(s,a,seq,t,amount,t+100,grains)))return r(State.REFUSED);
            grains=0;ready=t+360;return new Result(State.APPLIED,amount);
        }finally{busy=false;}
    }
}
