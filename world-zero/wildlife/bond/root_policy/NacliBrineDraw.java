package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.List;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F077 Brine Draw. Private one ordinary debuff per consenting ally; no Purifying Salt proc or native writer. */
final class NacliBrineDraw {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String SIFTER="origins_signature:f077/brine_sifter";
    static final int CAST=8,CD=240;
    enum Step { AIM, FINISH }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, EMPTY, DRAWN, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Relic(String key,UUID instance,UUID generation,UUID owner,Object nativeRelic,boolean verified) {}
    record Priest(Read root,PlayerClass role,boolean rock,UUID nacli,Object bond,Object life,Object profile,Object room,Object group,
                  V eye,boolean alive,boolean relicKnown,Relic relic) {}
    record Ally(UUID id,Object actor,Object session,Object life,Object room,Object group,Object consent,V at,
                boolean alive,boolean authenticated,boolean willing,boolean loaded,boolean visible) {}
    record Health(Object witness,Object source,Object victim,Object life,int tick,int hp,int max,int hPower) {}
    /** Priority is explicitly provided by reviewed native taxonomy; this planner does not invent a status ordering. */
    record Debuff(UUID id,Object nativeEffect,Object recipient,Object life,int expiration,int priority,
                  boolean ordinary,boolean purgable,boolean bossOrScript) {}
    record StatusRead(Object witness,Object recipient,Object life,int tick,boolean complete,List<Debuff> all) {}
    record Selection(UUID mark,Object authority,Object recipient,Object recipientLife,Object actor,Object relicGeneration) {}
    record Frame(Priest priest,Ally ally,Selection nominated) {}
    record Plan(UUID owner,long cast,Frame exact,Health expected,int heal,Debuff remove,boolean usedSelection) {}
    record Result(State state,int heal,UUID removed,boolean usedSelection) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Health health(Frame exact,int tick);
        StatusRead statuses(Frame exact,int tick);
        /** Atomic current one-status remove and capped health restoration, no boss marks or follow-up effects. */
        Commit commitDrawOnce(Plan p);
    }
    private record Pending(Frame scope,long id,int due,UUID selected) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private long serial=-1;
    private int lastTick=-1,ready;
    private boolean stopped,busy;
    private NacliBrineDraw(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static NacliBrineDraw candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new NacliBrineDraw(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F077 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F077");
        return new NacliBrineDraw(roots,server,owner,host);
    }
    private static boolean id(UUID v){return v!=null&&!v.equals(new UUID(0,0));}
    private boolean valid(Frame f,int tick){
        if(f==null||f.priest==null||f.priest.root==null||f.priest.root.server()!=server||!owner.equals(f.priest.root.account()))
            return false;
        var p=f.priest;var a=f.ally;
        if(p.role!=PlayerClass.PRIEST||!p.rock||!id(p.nacli)||p.bond==null||p.life==null||p.profile==null||p.room==null
            ||p.group==null||p.eye==null||!p.eye.valid()||!p.alive||!p.relicKnown||!"cobblemon:nacli".equals(p.root.species())
            ||a==null||!id(a.id)||owner.equals(a.id)||a.id.equals(p.nacli)||a.actor==null||a.actor==p.root.player()
            ||a.actor==p.root.pokemon()||a.session==null||a.life==null||a.room!=p.room||a.group!=p.group||a.consent==null
            ||a.at==null||!a.at.valid()||p.eye.distance2(a.at)>100||!a.alive||!a.authenticated||!a.willing||!a.loaded||!a.visible)return false;
        var r=roots.assess(p.role,tick,p.nacli,p.root,p.root);
        return r.reason()==Reason.BASE_ELIGIBLE&&"F077".equals(r.family());
    }
    private static boolean scope(Frame a,Frame b){
        var x=a.priest;var y=b.priest;var r=a.ally;var s=b.ally;
        return x.root.world()==y.root.world()&&x.root.player()==y.root.player()&&x.root.session()==y.root.session()
            &&x.root.party()==y.root.party()&&x.root.pokemon()==y.root.pokemon()&&x.nacli.equals(y.nacli)
            &&x.bond==y.bond&&x.life==y.life&&x.profile==y.profile&&x.room==y.room&&x.group==y.group
            &&r.id.equals(s.id)&&r.actor==s.actor&&r.session==s.session&&r.life==s.life&&r.room==s.room
            &&r.group==s.group&&r.consent==s.consent;
    }
    private static boolean sameRelic(Relic a,Relic b){return a==null||b==null?a==b:a.equals(b)&&a.nativeRelic==b.nativeRelic;}
    private static boolean exact(Frame a,Frame b){
        return a.priest.root.same(b.priest.root)&&scope(a,b)&&a.priest.eye.equals(b.priest.eye)&&a.ally.at.equals(b.ally.at)
            &&sameRelic(a.priest.relic,b.priest.relic);
    }
    private boolean gear(Relic x){
        return x!=null&&SIFTER.equals(x.key)&&id(x.instance)&&id(x.generation)&&owner.equals(x.owner)
            &&x.nativeRelic!=null&&x.verified;
    }
    private UUID selection(Frame f){
        var n=f.nominated;var p=f.priest;var a=f.ally;
        return n!=null&&id(n.mark)&&n.authority!=null&&gear(p.relic)&&n.recipient==a.actor&&n.recipientLife==a.life
            &&n.actor==p.root.player()&&p.relic.generation.equals(n.relicGeneration)?n.mark:null;
    }
    private static boolean sameSelection(Selection a,Selection b){
        return a==null||b==null?a==b:a.equals(b)&&a.authority==b.authority&&a.recipient==b.recipient
            &&a.recipientLife==b.recipientLife&&a.actor==b.actor;
    }
    private static boolean hp(Health h,Frame f,int tick){
        return h!=null&&h.witness!=null&&h.source==f.priest.root.player()&&h.victim==f.ally.actor&&h.life==f.ally.life
            &&h.tick==tick&&h.hp>0&&h.max>=h.hp&&h.hPower>0;
    }
    private static boolean sameHealth(Health a,Health b){
        return a.equals(b)&&a.witness==b.witness&&a.source==b.source&&a.victim==b.victim&&a.life==b.life;
    }
    private static boolean sameDebuff(Debuff a,Debuff b){
        return a.equals(b)&&a.nativeEffect==b.nativeEffect&&a.recipient==b.recipient&&a.life==b.life;
    }
    private record Eligible(Object witness,TreeMap<UUID,Debuff> choices) {}
    private static Eligible scan(StatusRead s,Frame f,int tick){
        if(s==null||s.witness==null||s.recipient!=f.ally.actor||s.life!=f.ally.life||s.tick!=tick||!s.complete||s.all==null)
            return null;
        var chosen=new TreeMap<UUID,Debuff>();var nativeIds=new java.util.IdentityHashMap<Object,UUID>();
        for(var d:List.copyOf(s.all)){
            if(!id(d.id)||d.nativeEffect==null||d.recipient!=s.recipient||d.life!=s.life||d.priority<0)return null;
            if(d.expiration<=tick||!d.ordinary||!d.purgable||d.bossOrScript)continue;
            var prior=chosen.putIfAbsent(d.id,d);var priorId=nativeIds.putIfAbsent(d.nativeEffect,d.id);
            if((prior!=null&&!sameDebuff(prior,d))||(priorId!=null&&!priorId.equals(d.id)))return null;
        }
        return new Eligible(s.witness,chosen);
    }
    private static boolean sameScan(Eligible a,Eligible b){
        if(a==null||b==null||a.witness!=b.witness||!a.choices.keySet().equals(b.choices.keySet()))return false;
        for(var e:a.choices.entrySet())if(!sameDebuff(e.getValue(),b.choices.get(e.getKey())))return false;
        return true;
    }
    private static Debuff priority(Eligible e){
        Debuff best=null;
        for(var d:e.choices.values())if(best==null||d.priority>best.priority)best=d;
        return best;
    }
    private static Result out(State s){return new Result(s,0,null,false);}
    Result draw(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return out(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-CD||step==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;
        if(pending!=null&&tick>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||tick<ready))return out(State.NOT_READY);
        var start=pending;
        if(step==Step.FINISH&&(start==null||tick!=start.due))return out(State.NOT_READY);
        if(step==Step.FINISH)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(!valid(a,tick)||(step==Step.FINISH&&!scope(start.scope,a)))return out(State.STALE);
            var h=step==Step.FINISH?host.health(a,tick):null;
            var e=step==Step.FINISH?scan(host.statuses(a,tick),a,tick):null;
            var b=host.current(owner,tick,step);
            if(!valid(b,tick)||!exact(a,b))return out(State.STALE);
            if(stopped)return out(State.OFF);
            if(step==Step.AIM){
                if(!sameSelection(a.nominated,b.nominated))return out(State.STALE);
                pending=new Pending(b,id,tick+CAST,selection(b));return out(State.WINDUP);
            }
            var k=host.health(b,tick);var f=scan(host.statuses(b,tick),b,tick);
            if(stopped)return out(State.OFF);
            if(!hp(h,a,tick)||!hp(k,b,tick)||!sameHealth(h,k)||!sameScan(e,f)||f.witness==k.witness)return out(State.STALE);
            var picked=start.selected==null||!sameRelic(start.scope.priest.relic,b.priest.relic)?null:f.choices.get(start.selected);
            boolean selected=picked!=null;
            if(picked==null)picked=priority(f);
            int heal=(int)Math.min((long)k.hPower*(picked==null?55:40)/100L,k.max-k.hp);
            if(heal==0&&picked==null)return out(State.EMPTY);
            try{
                var result=host.commitDrawOnce(new Plan(owner,start.id,b,k,heal,picked,selected));
                if(result==Commit.REFUSED)return out(State.STALE);
                if(result==Commit.APPLIED){ready=tick+CD;return new Result(State.DRAWN,heal,picked==null?null:picked.id,selected);}
            }catch(RuntimeException ambiguous){/* do not duplicate potentially committed heal/cleanse */}
            stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){pending=null;return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){pending=null;stopped=true;}}
}
