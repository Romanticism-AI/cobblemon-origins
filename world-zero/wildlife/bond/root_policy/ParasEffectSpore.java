package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.HashSet;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;
/** OFF F087 Effect Spore. Two pulse budgets are reviewed; no timing is inferred. */
final class ParasEffectSpore{
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    enum State { OFF,REFUSED,MARKED,NO_MARK,CONSUMED }
    record Scope(Read root,PlayerClass role,boolean bugGrass,Object bond,Object life,Object room,V eye,int h){}
    record Ally(UUID id,Object body,Object room,Object session,V p,boolean loadedAlive,boolean currentAllyConsent){}
    record Heal(UUID event,UUID cast,Object source,Ally target,int tick,int preHealHP,int maxHP,int actual,
                boolean directOwnBond,boolean echoOrPulse){}
    record Pulses(Scope source,Ally target,UUID consumingHeal,int tick,int firstBudget,int secondBudget){}
    record Result(State state,int value){}
    interface Host{
        Scope scope(UUID owner,int tick);
        Heal exactEffectiveHeal(Scope owner,int tick);
        Ally exactAlly(Scope s,UUID id,int tick);
        boolean beginTwoDeferredExactPulses(Pulses x);
    }
    private record Mark(Ally ally,int expires){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();
    private final HashSet<UUID> events=new HashSet<>(),casts=new HashSet<>();
    private Scope bound;private Mark mark;private int last=-1,ready;private boolean busy;
    private ParasEffectSpore(RootBondPolicy r,Object s,UUID u,Host h){roots=r;server=s;owner=u;host=h;}
    static ParasEffectSpore candidateOnly(boolean on,RootBondPolicy r,Object s,UUID u,Host h,Path catalog)throws IOException{
        if(!on)return new ParasEffectSpore(null,null,null,null);
        if(r==null||s==null||!id(u)||h==null||catalog==null)throw new IllegalArgumentException("missing F087 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F087");
        return new ParasEffectSpore(r,s,u,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static Result r(State s){return new Result(s,0);}
    private Result refuse(){return r(host==null?State.OFF:State.REFUSED);}
    private boolean open(int t){return host!=null&&!busy&&worker==Thread.currentThread()&&t>=0&&t>=last&&t<=Integer.MAX_VALUE-180;}
    private static boolean same(Scope a,Scope b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.bond==b.bond&&a.life==b.life&&a.room==b.room;
    }
    private static boolean same(Ally a,Ally b){return a.id.equals(b.id)&&a.body==b.body&&a.room==b.room&&a.session==b.session;}
    private boolean valid(Scope s,int t){
        if(s==null||s.root==null||s.root.server()!=server||!owner.equals(s.root.account())||s.role!=PlayerClass.PRIEST||!s.bugGrass
            ||s.bond==null||s.life==null||s.room==null||s.h<=0||s.eye==null||!s.eye.valid()
            ||!"cobblemon:paras".equals(s.root.species()))return false;
        var d=roots.assess(s.role,t,s.root.pokemonId(),s.root,s.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F087".equals(d.family());
    }
    private boolean ally(Scope s,Ally a){
        return a!=null&&id(a.id)&&a.body!=null&&a.body!=s.root.player()&&a.body!=s.root.pokemon()
            &&!owner.equals(a.id)&&!s.root.pokemonId().equals(a.id)&&a.room==s.room&&a.session!=null&&a.p!=null&&a.p.valid()
            &&a.loadedAlive&&a.currentAllyConsent&&s.eye.distance2(a.p)<=144;
    }
    private Scope read(int t){
        last=t;var s=host.scope(owner,t);
        if(!valid(s,t)){bound=null;mark=null;return null;}
        if(bound!=null&&!same(bound,s))mark=null;
        bound=s;
        if(mark!=null){
            var a=host.exactAlly(s,mark.ally.id,t);
            if(t>=mark.expires||!ally(s,a)||!same(a,mark.ally))mark=null;
        }
        return s;
    }
    Result tick(int t){
        if(!open(t))return refuse();busy=true;
        try{
            if(read(t)==null)return r(State.REFUSED);
            return mark==null?r(State.NO_MARK):new Result(State.MARKED,mark.expires);
        }finally{busy=false;}
    }
    Result heal(int t){
        if(!open(t))return refuse();busy=true;
        try{
            var s=read(t);if(s==null)return r(State.REFUSED);
            var h=host.exactEffectiveHeal(s,t);
            if(h==null||!id(h.cast)||!id(h.event)||h.source!=s.root.player()||h.tick!=t||!h.directOwnBond||h.echoOrPulse
                ||!ally(s,h.target)||h.preHealHP<=0||h.maxHP<h.preHealHP||h.actual<0||h.actual>h.maxHP-h.preHealHP
                ||casts.size()>=65536||events.size()>=65536||casts.contains(h.cast)||!events.add(h.event))return r(State.REFUSED);
            casts.add(h.cast);
            var a=host.exactAlly(s,h.target.id,t);if(!ally(s,a)||!same(a,h.target))return r(State.REFUSED);
            if(mark!=null&&same(mark.ally,a)){
                var held=mark;mark=null;
                int total=(int)((long)s.h*28/100);
                if(total==0||!host.beginTwoDeferredExactPulses(new Pulses(s,a,h.event,t,total/2,total-total/2))){
                    mark=held;return r(State.REFUSED);
                }
                return new Result(State.CONSUMED,total);
            }
            if(t<ready||h.actual==0||100L*h.preHealHP>=55L*h.maxHP)return r(State.NO_MARK);
            mark=new Mark(a,t+120);ready=t+180;return new Result(State.MARKED,t+120);
        }finally{busy=false;}
    }
}
