package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
/** UNAPPROVED F005 proposal. Stage II approves the ability names, not these mechanics or values. OFF. */
final class PsyduckHeadacheProposal {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,FIRST,PRIMED,WINDUP,AMNESIA,BASE,MITIGATED }
    record Scope(Read root,Object reservedGuardian,Object life,Object bond,Object room,boolean water){}
    record Enemy(UUID id,Object body,Object room,boolean visibleLoadedHostile){}
    record Damage(UUID id,Object action,Enemy src,Object victim,int tick,int amount,boolean ordinaryDirect,boolean settled){}
    record Plan(Scope owner,Damage incoming,int reduction){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        boolean currentReservedGuardian(Scope s,int t);
        Damage exactIncoming(Scope s,int tick,boolean settled);
        boolean preventExactOnce(Plan p);
    }
    private record Track(Enemy foe,int expires){}
    private record Wind(int due,long seq,Track source){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> seen=new HashSet<>();
    private Scope bound;private Track first,primed,amnesia;private Wind pending;
    private long serial=-1;private int last=-1,ready;private boolean busy;
    private PsyduckHeadacheProposal(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static PsyduckHeadacheProposal proposalOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new PsyduckHeadacheProposal(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing proposal scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F005");
        return new PsyduckHeadacheProposal(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-240;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room
            &&a.reservedGuardian==b.reservedGuardian;
    }
    private static boolean same(Enemy a,Enemy b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.reservedGuardian==null||!s.water
            ||s.life==null||s.bond==null||s.room==null||!"cobblemon:psyduck".equals(s.root.species()))return false;
        var d=roots.assess(null,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F005".equals(d.family())&&host.currentReservedGuardian(s,t);
    }
    private void clear(){first=null;primed=null;amnesia=null;pending=null;}
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;clear();return null;}
        if(bound!=null&&!same(bound,s))clear();bound=s;
        if(first!=null&&t>=first.expires)first=null;
        if(primed!=null&&t>=primed.expires)primed=null;
        if(amnesia!=null&&t>=amnesia.expires)amnesia=null;
        return s;
    }
    private boolean actual(Scope s,Damage x,int t,boolean after){
        if(x==null||!id(x.id)||x.action==null||x.victim!=s.root.player()||x.tick!=t||x.amount<=0||!x.ordinaryDirect
            ||x.settled!=after||x.src==null||!id(x.src.id)||x.src.body==null||x.src.room!=s.room||!x.src.visibleLoadedHostile
            ||x.src.body==s.root.player()||x.src.body==s.root.pokemon()||owner.equals(x.src.id)||s.root.pokemonId().equals(x.src.id))
            return false;
        return seen.size()<65536&&seen.add(x.id);
    }
    Result damage(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||primed!=null||amnesia!=null||t<ready)return r(State.REFUSED);
            var d=host.exactIncoming(s,t,true);if(!actual(s,d,t,true))return r(State.REFUSED);
            if(first!=null&&same(first.foe,d.src)){first=null;primed=new Track(d.src,t+100);return new Result(State.PRIMED,t+100);}
            first=new Track(d.src,t+80);return r(State.FIRST);
        }finally{busy=false;}
    }
    Result begin(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||primed==null||t<ready)return r(State.REFUSED);
            serial=seq;pending=new Wind(t+4,seq,primed);return new Result(State.WINDUP,t+4);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);var w=pending;if(s==null||w==null||seq!=w.seq||t<w.due)return r(State.REFUSED);
            pending=null;if(t!=w.due||primed==null||w.source!=primed)return r(State.REFUSED);
            amnesia=new Track(primed.foe,t+60);primed=null;ready=t+240;return new Result(State.AMNESIA,t+60);
        }finally{busy=false;}
    }
    Result defend(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null||amnesia==null)return r(State.BASE);
            var d=host.exactIncoming(s,t,false);if(!actual(s,d,t,false))return r(State.REFUSED);
            if(!same(amnesia.foe,d.src))return r(State.BASE);
            int cut=(int)((long)d.amount*18/100);
            if(cut==0||!host.preventExactOnce(new Plan(s,d,cut)))return r(State.REFUSED);
            amnesia=null;return new Result(State.MITIGATED,cut);
        }finally{busy=false;}
    }
}
