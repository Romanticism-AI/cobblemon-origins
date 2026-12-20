package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF Zapdos F048 Grounded Relay. Global per-ally throttle and terrain-only slow prevention, never attack immunity. */
final class MareepGroundedRelay {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=7,CAP=320,RECIPIENT_ICD=240,TERRAIN_WINDOW=40;
    enum Step { AIM, PULSE }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, EMPTY, RELAYED, UNKNOWN }
    enum Slow { ORDINARY_TERRAIN, ATTACK, ROOT, SCRIPT, OTHER }
    record Priest(Read root,PlayerClass role,boolean electric,UUID mareep,Object bond,Object revision,Object life,Object party,Object room,
                  V feet,double forwardX,double forwardZ,boolean alive,boolean grounded) {}
    record Ally(UUID account,Object actor,Object session,Object life,Object party,Object room,Object consent,V feet,boolean living,
                 boolean authenticated,boolean willing,boolean loaded,boolean pathClear,boolean sameStripSurface,int hp,int max) {}
    record Power(Object authority,Object owner,Object life,int tick,int hPower) {}
    record Frame(Priest priest,Power healing,boolean complete,List<Ally> party) {}
    record Relay(Ally exact,int heal,int effectUntil,int globalReady,Slow only) {}
    record Plan(UUID caster,long cast,Frame exact,List<Relay> recipients) {}
    /** Applied set is the exact global lease winners, not an assertion that all eligible allies were paid. */
    record Settlement(boolean committed,Set<UUID> granted) {}
    record Result(State state,int authorized,int granted) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        /** Atomic across every Mareep/caster: compare current recipient scope, acquire recipient ICD and apply
         * capped heal + only terrain-ordinary slow fence once. Must not issue a fake effective/healing-charge event.
         */
        Settlement settleGlobalRecipientBatch(Plan exact);
    }
    private record Pending(Priest scope,long issue,int due) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private long serial=-1;
    private int lastTick=-1,ready;
    private boolean busy,stopped;
    private MareepGroundedRelay(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static MareepGroundedRelay candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,
                                           Path catalog)throws IOException{
        if(!on)return new MareepGroundedRelay(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F048 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F048");
        return new MareepGroundedRelay(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Priest p,int tick){
        if(p==null||p.root==null||p.root.server()!=server||!owner.equals(p.root.account())||p.role!=PlayerClass.PRIEST
            ||!p.electric||!id(p.mareep)||p.bond==null||p.revision==null||p.life==null||p.party==null||p.room==null
            ||p.feet==null||!p.feet.valid()||!p.alive||!p.grounded||!"cobblemon:mareep".equals(p.root.species()))return false;
        double d=Math.hypot(p.forwardX,p.forwardZ);
        if(!Double.isFinite(d)||Math.abs(d-1)>1e-6)return false;
        var root=roots.assess(p.role,tick,p.mareep,p.root,p.root);
        return root.reason()==Reason.BASE_ELIGIBLE&&"F048".equals(root.family());
    }
    private static boolean scope(Priest a,Priest b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.mareep.equals(b.mareep)
            &&a.bond==b.bond&&a.revision==b.revision&&a.life==b.life&&a.party==b.party&&a.room==b.room;
    }
    private static boolean exact(Priest a,Priest b){
        return a.root.same(b.root)&&scope(a,b)&&a.feet.equals(b.feet)&&a.forwardX==b.forwardX&&a.forwardZ==b.forwardZ;
    }
    private boolean recipient(Ally a,Priest p){
        if(a==null||!id(a.account)||owner.equals(a.account)||p.mareep.equals(a.account)||a.actor==null||a.actor==p.root.player()
            ||a.actor==p.root.pokemon()||a.session==null||a.life==null||a.party!=p.party||a.room!=p.room||a.consent==null
            ||a.feet==null||!a.feet.valid()||!a.living||!a.authenticated||!a.willing||!a.loaded||!a.pathClear||!a.sameStripSurface
            ||a.hp<=0||a.max<a.hp)return false;
        double x=a.feet.x()-p.feet.x(),z=a.feet.z()-p.feet.z();
        double length=x*p.forwardX+z*p.forwardZ,width=x*p.forwardZ-z*p.forwardX;
        return length>=0&&length<=8&&Math.abs(width)<=1;
    }
    private static boolean sameAlly(Ally a,Ally b){
        return a.equals(b)&&a.actor==b.actor&&a.session==b.session&&a.life==b.life
            &&a.party==b.party&&a.room==b.room&&a.consent==b.consent;
    }
    private static boolean power(Power h,Priest p,int tick){
        return h!=null&&h.authority!=null&&h.owner==p.root.player()&&h.life==p.life&&h.tick==tick&&h.hPower>0;
    }
    private static boolean samePower(Power a,Power b){
        return a.equals(b)&&a.authority==b.authority&&a.owner==b.owner&&a.life==b.life;
    }
    private Map<UUID,Relay> survey(Frame f,int tick){
        if(!f.complete||f.party==null||!power(f.healing,f.priest,tick))return null;
        var allies=new TreeMap<UUID,Ally>();var actors=new IdentityHashMap<Object,UUID>();
        for(var a:new ArrayList<>(f.party)){
            if(!recipient(a,f.priest))continue;
            var x=allies.putIfAbsent(a.account,a);var y=actors.putIfAbsent(a.actor,a.account);
            if((x!=null&&!sameAlly(a,x))||(y!=null&&!a.account.equals(y)))return null;
        }
        var plans=new TreeMap<UUID,Relay>();
        for(var a:allies.values()){
            int heal=(int)Math.min((long)f.healing.hPower*68/100L,a.max-a.hp);
            plans.put(a.account,new Relay(a,heal,tick+TERRAIN_WINDOW,tick+RECIPIENT_ICD,Slow.ORDINARY_TERRAIN));
        }
        return plans;
    }
    private static boolean sameSurvey(Map<UUID,Relay> a,Map<UUID,Relay> b){
        if(a==null||b==null||!a.equals(b))return false;
        for(var kv:a.entrySet())if(!sameAlly(kv.getValue().exact,b.get(kv.getKey()).exact))return false;
        return true;
    }
    private static Result out(State s){return new Result(s,0,0);}
    Result cast(long event,int tick,Step step){
        if(roots==null||busy||stopped||Thread.currentThread()!=worker)return out(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-CAP||step==null)return out(State.INVALID);
        if(event<0||event<=serial)return out(State.REPLAY);
        serial=event;lastTick=tick;
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        var original=pending;
        if(step==Step.PULSE&&(original==null||original.due!=tick))return out(State.NOT_READY);
        if(step==Step.PULSE)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.priest,tick)||(original!=null&&!scope(original.scope,a.priest)))return out(State.STALE);
            var first=step==Step.PULSE?survey(a,tick):null;
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.priest,tick)||!exact(a.priest,b.priest))return out(State.STALE);
            if(stopped)return out(State.OFF);
            if(step==Step.AIM){pending=new Pending(b.priest,event,tick+CAST);return out(State.WINDUP);}
            var second=survey(b,tick);
            if(!sameSurvey(first,second)||!samePower(a.healing,b.healing))return out(State.STALE);
            if(second.isEmpty())return out(State.EMPTY);
            try{
                var s=host.settleGlobalRecipientBatch(new Plan(owner,original.issue,b,List.copyOf(second.values())));
                if(s!=null&&s.granted!=null){
                    var set=Set.copyOf(s.granted);
                    if(!s.committed&&set.isEmpty())return out(State.STALE);
                    if(s.committed&&second.keySet().containsAll(set)){
                        ready=tick+CAP;return new Result(State.RELAYED,second.size(),set.size());
                    }
                }
            }catch(RuntimeException ambiguous){/* uncertain partial/global settlement cannot replay */}
            stopped=true;pending=null;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){pending=null;return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){pending=null;stopped=true;}}
}
