package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F057 Clear Mycelium. One exact ordinary enemy slow and capped ally heal. */
final class ShroomishClearMycelium {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,APPLIED }
    enum Kind { ENEMY_SLOW,SCRIPTED,ALLY,ENVIRONMENT,OTHER }
    record Scope(Read root,PlayerClass role,boolean grass,Object bond,Object life,Object room,V eye,int h){}
    record Ally(UUID account,Object body,Object room,Object session,V contact,boolean visibleLoaded,boolean consentAndAlly,
                int current,int maximum){}
    record Debuff(UUID id,Object instance,Object victim,Object room,int tick,int expires,Kind kind){}
    record Plan(Scope owner,Ally recipient,long cast,int tick,int healing,Debuff remove){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID caster,int tick);
        Ally exactRecipient(Scope s,UUID recipient,int tick);
        /** Independently current effects in host-defined priority; select first ordinary enemy slow. */
        java.util.List<Debuff> currentEffects(Scope s,Ally a,int tick);
        boolean settleOnce(Plan p);
    }
    private record Cast(Scope actor,Ally target,long seq,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Cast pending;private long serial=-1;private int last=-1,ready;private boolean busy;
    private ShroomishClearMycelium(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static ShroomishClearMycelium candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new ShroomishClearMycelium(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F057 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F057");
        return new ShroomishClearMycelium(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-240;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Ally a,Ally b){return a.account.equals(b.account)&&a.body==b.body&&a.room==b.room&&a.session==b.session;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.PRIEST
            ||!s.grass||s.h<=0||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:shroomish".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F057".equals(d.family());
    }
    private boolean ally(Scope s,Ally a,UUID id){
        return a!=null&&id.equals(a.account)&&a.body!=null&&a.body!=s.root.pokemon()&&!id.equals(s.root.pokemonId())
            &&a.room==s.room&&a.session!=null&&a.contact!=null&&a.contact.valid()&&a.visibleLoaded
            &&s.eye.distance2(a.contact)<=64&&a.current>0&&a.maximum>=a.current
            &&(owner.equals(id)?a.body==s.root.player()&&a.session==s.root.session():a.body!=s.root.player()&&a.consentAndAlly);
    }
    Result begin(int t,long seq,UUID recipient){
        if(!open(t))return refuse();
        busy=true;
        try{
            last=t;if(pending!=null&&t>pending.due)pending=null;
            if(seq<0||seq<=serial||pending!=null||t<ready||!id(recipient))return r(State.REFUSED);
            var s=host.scope(owner,t);if(!valid(s,t))return r(State.REFUSED);
            var a=host.exactRecipient(s,recipient,t);if(!ally(s,a,recipient))return r(State.REFUSED);
            serial=seq;pending=new Cast(s,a,seq,t+5);return new Result(State.WINDUP,t+5);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            last=t;var p=pending;
            if(p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due)return r(State.REFUSED);
            var s=host.scope(owner,t);if(!valid(s,t)||!same(s,p.actor))return r(State.REFUSED);
            var a=host.exactRecipient(s,p.target.account,t);
            if(!ally(s,a,p.target.account)||!same(a,p.target))return r(State.REFUSED);
            var effects=host.currentEffects(s,a,t);
            if(effects==null||effects.size()>256)return r(State.REFUSED);
            Debuff chosen=null;var ids=new java.util.HashSet<UUID>();
            for(var effect:effects){
                if(effect==null||!id(effect.id)||effect.instance==null||effect.victim!=a.body||effect.room!=a.room
                    ||effect.tick!=t||effect.expires<=t||effect.kind==null||!ids.add(effect.id))return r(State.REFUSED);
                if(chosen==null&&effect.kind==Kind.ENEMY_SLOW)chosen=effect;
            }
            int heal=Math.min(a.maximum-a.current,(int)((long)s.h*45/100));
            if(chosen==null&&heal==0)return r(State.REFUSED);
            if(!host.settleOnce(new Plan(s,a,seq,t,heal,chosen)))return r(State.REFUSED);
            ready=t+240;return new Result(State.APPLIED,heal);
        }finally{busy=false;}
    }
}
