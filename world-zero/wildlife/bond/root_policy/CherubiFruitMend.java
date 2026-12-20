package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F066 Sun Reserve and bounded Fruit Mend; no offline time earns reserve. */
final class CherubiFruitMend {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,WINDUP,APPLIED,RESERVE }
    record Scope(Read root,PlayerClass role,boolean grass,Object bond,Object life,Object room,V eye,int h){}
    record Ally(UUID account,Object body,Object room,Object session,V contact,boolean visibleLoaded,boolean consentAndAlly,
                int current,int maximum){}
    record Fight(Object player,Object room,int tick,Object encounter,boolean actualExchangeOrAllyEffectiveHeal,
                 boolean skyOpenAndDay){}
    record Plan(Scope owner,Ally recipient,long cast,int tick,int healing,boolean consumesReserve){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID caster,int tick);
        Ally exactRecipient(Scope s,UUID recipient,int tick);
        Fight currentFight(Scope owner,int tick);
        boolean settleOnce(Plan p);
    }
    private record Cast(Scope actor,Ally target,long seq,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private Cast pending;private long serial=-1;private int last=-1,ready;private boolean busy;
    private Scope bound;private Object encounter;
    private int anchor=-1,hold,required,clock=-1,lastFight=-1;
    private CherubiFruitMend(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static CherubiFruitMend candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new CherubiFruitMend(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F066 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F066");
        return new CherubiFruitMend(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-160;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Ally a,Ally b){return a.account.equals(b.account)&&a.body==b.body&&a.room==b.room&&a.session==b.session;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.PRIEST
            ||!s.grass||s.h<=0||s.bond==null||s.life==null||s.room==null||s.eye==null||!s.eye.valid()
            ||!"cobblemon:cherubi".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F066".equals(d.family());
    }
    private boolean ally(Scope s,Ally a,UUID id){
        return a!=null&&id.equals(a.account)&&a.body!=null&&a.body!=s.root.pokemon()&&!id.equals(s.root.pokemonId())
            &&a.room==s.room&&a.session!=null&&a.contact!=null&&a.contact.valid()&&a.visibleLoaded
            &&s.eye.distance2(a.contact)<=121&&a.current>0&&a.maximum>=a.current
            &&(owner.equals(id)?a.body==s.root.player()&&a.session==s.root.session():a.body!=s.root.player()&&a.consentAndAlly);
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){
            pending=null;bound=null;encounter=null;anchor=-1;hold=0;lastFight=-1;return null;
        }
        if(bound!=null&&!same(bound,s)){pending=null;encounter=null;anchor=-1;hold=0;lastFight=-1;}
        bound=s;
        if(lastFight>=0&&t-lastFight>=160)hold=0;
        if(clock==t)return s;
        var f=host.currentFight(s,t);
        if(f==null||f.player!=s.root.player()||f.room!=s.room||f.tick!=t||f.encounter==null||!f.actualExchangeOrAllyEffectiveHeal){
            encounter=null;anchor=-1;clock=t;return s;
        }
        boolean continuous=anchor>=0&&encounter==f.encounter&&t==clock+1;
        if(!continuous){anchor=t;required=f.skyOpenAndDay?80:120;encounter=f.encounter;}
        else if(t-anchor>=required){
            hold=Math.min(2,hold+1);anchor=t;required=f.skyOpenAndDay?80:120;
        }
        clock=t;lastFight=t;return s;
    }
    Result tick(int t){
        if(!open(t))return refuse();busy=true;
        try{return read(t)==null?r(State.REFUSED):new Result(State.RESERVE,hold);}
        finally{busy=false;}
    }
    Result begin(int t,long seq,UUID recipient){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);if(pending!=null&&t>pending.due)pending=null;
            if(s==null||seq<0||seq<=serial||pending!=null||t<ready||!id(recipient))return r(State.REFUSED);
            var a=host.exactRecipient(s,recipient,t);if(!ally(s,a,recipient))return r(State.REFUSED);
            serial=seq;pending=new Cast(s,a,seq,t+4);return new Result(State.WINDUP,t+4);
        }finally{busy=false;}
    }
    Result finish(int t,long seq){
        if(!open(t))return refuse();
        busy=true;
        try{
            var s=read(t);var p=pending;
            if(s==null||p==null||seq!=p.seq||t<p.due)return r(State.REFUSED);
            pending=null;if(t!=p.due||!same(s,p.actor))return r(State.REFUSED);
            var a=host.exactRecipient(s,p.target.account,t);
            if(!ally(s,a,p.target.account)||!same(a,p.target))return r(State.REFUSED);
            boolean reserve=hold>0;
            int heal=(int)Math.min(a.maximum-a.current,(long)s.h*(reserve?105:78)/100);
            if(heal==0||!host.settleOnce(new Plan(s,a,seq,t,heal,reserve)))return r(State.REFUSED);
            if(reserve)--hold;
            ready=t+100;return new Result(State.APPLIED,heal);
        }finally{busy=false;}
    }
}
