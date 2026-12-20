package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F029 Wish. Delayed exact-recipient care, no retargeting, revival, Favor proc or native callback. */
final class TogepiWish {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int WINDUP=8,DELAY=40,COOLDOWN=340;
    enum Step { AIM, FINISH, RESOLVE }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, PENDING, EMPTY, HEALED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    record Priest(Read root,PlayerClass role,boolean fairy,UUID togepi,Object bond,Object life,Object profile,
                  Object party,Object room,V eye,boolean knownParty,boolean alive) {}
    record Recipient(UUID id,Object actor,Object session,Object life,Object party,Object room,Object consentRevision,
                     V contact,boolean authenticated,boolean alive,boolean consent) {}
    record Frame(Priest priest,Recipient exactRecipient) {}
    record Ray(Object truth,Object world,Object room,Object caster,Object recipient,V eye,V hit,int tick,
               boolean loaded,boolean visible) {}
    record Health(Object truth,Object caster,Object recipient,Object life,int tick,int hp,int max,int powerH) {}
    record Plan(UUID owner,Frame exact,long cast,Health snapshot,int hp,boolean allowFavor) {}
    record Result(State state,int due,int healed) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Ray observeRay(Frame f,int tick);
        Health observeEffectiveHealthAndPower(Frame f,int tick);
        /** Atomically heal the same current living recipient, capped, without feeding Serene Grace. */
        Commit settleWishOnce(Plan exact);
    }
    private record Pending(Frame target,long cast,int when) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending windup,healing;
    private int ready,lastTick=-1;
    private long sequence=-1;
    private boolean busy,stopped;
    private TogepiWish(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static TogepiWish candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host h,Path catalog)throws IOException{
        if(!on)return new TogepiWish(null,null,null,null);
        if(roots==null||server==null||!id(owner)||h==null||catalog==null)throw new IllegalArgumentException("missing F029 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F029");
        return new TogepiWish(roots,server,owner,h);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private static boolean self(Frame f){return f.priest.root.player()==f.exactRecipient.actor;}
    private boolean valid(Frame f,int tick,Step s){
        if(f==null||f.priest==null||f.priest.root==null||f.priest.root.server()!=server||!owner.equals(f.priest.root.account()))
            return false;
        var p=f.priest;var r=f.exactRecipient;
        if(p.role!=PlayerClass.PRIEST||!p.fairy||!id(p.togepi)||p.bond==null||p.life==null||p.profile==null||p.room==null
            ||p.eye==null||!p.eye.valid()||!p.knownParty||!p.alive||!"cobblemon:togepi".equals(p.root.species())
            ||r==null||!id(r.id)||r.actor==null||r.actor==p.root.pokemon()||r.id.equals(p.togepi)||r.session==null
            ||r.life==null||r.room!=p.room||!r.authenticated||!r.alive||r.contact==null||!r.contact.valid()
            ||p.eye.distance2(r.contact)>(s==Step.RESOLVE?144:100))return false;
        if(self(f)){
            if(!owner.equals(r.id)||p.root.session()!=r.session||p.life!=r.life||p.party!=r.party)return false;
        }else if(owner.equals(r.id)||p.party==null||p.party!=r.party||!r.consent||r.consentRevision==null)return false;
        var result=roots.assess(p.role,tick,p.togepi,p.root,p.root);
        return result.reason()==Reason.BASE_ELIGIBLE&&"F029".equals(result.family());
    }
    private static boolean scope(Frame a,Frame b){
        var x=a.priest;var y=b.priest;var c=a.exactRecipient;var d=b.exactRecipient;
        return x.root.world()==y.root.world()&&x.root.player()==y.root.player()&&x.root.session()==y.root.session()
            &&x.root.party()==y.root.party()&&x.root.pokemon()==y.root.pokemon()&&x.togepi.equals(y.togepi)&&x.bond==y.bond
            &&x.life==y.life&&x.profile==y.profile&&x.party==y.party&&x.room==y.room&&c.id.equals(d.id)&&c.actor==d.actor
            &&c.session==d.session&&c.life==d.life&&c.room==d.room&&c.party==d.party&&c.consentRevision==d.consentRevision;
    }
    private static boolean same(Frame a,Frame b){
        return a.priest.root.same(b.priest.root)&&scope(a,b)&&a.priest.eye.equals(b.priest.eye)&&a.exactRecipient.contact.equals(b.exactRecipient.contact);
    }
    private static boolean ray(Ray r,Frame f,int tick){
        return r!=null&&r.truth!=null&&r.world==f.priest.root.world()&&r.room==f.priest.room&&r.caster==f.priest.root.player()
            &&r.recipient==f.exactRecipient.actor&&r.tick==tick&&f.priest.eye.equals(r.eye)&&f.exactRecipient.contact.equals(r.hit)
            &&r.loaded&&r.visible;
    }
    private static boolean sameRay(Ray a,Ray b){
        return a.equals(b)&&a.truth==b.truth&&a.world==b.world&&a.room==b.room&&a.caster==b.caster&&a.recipient==b.recipient;
    }
    private static boolean nativeHealth(Health h,Frame f,int tick){
        return h!=null&&h.truth!=null&&h.caster==f.priest.root.player()&&h.recipient==f.exactRecipient.actor
            &&h.life==f.exactRecipient.life&&h.tick==tick&&h.powerH>0&&h.hp>0&&h.hp<=h.max;
    }
    private static boolean sameHealth(Health a,Health b){
        return a.equals(b)&&a.truth==b.truth&&a.caster==b.caster&&a.recipient==b.recipient&&a.life==b.life;
    }
    private static Result no(State s){return new Result(s,-1,0);}
    Result wish(long event,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return no(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN||step==null)return no(State.INVALID);
        if(event<0||event<=sequence)return no(State.REPLAY);
        sequence=event;lastTick=tick;
        if(windup!=null&&tick>windup.when)windup=null;
        if(healing!=null&&tick>healing.when)healing=null;
        if(step==Step.AIM&&(tick<ready||windup!=null||healing!=null))return no(State.NOT_READY);
        var expected=step==Step.FINISH?windup:healing;
        if(step!=Step.AIM&&(expected==null||tick!=expected.when))return no(State.NOT_READY);
        if(step==Step.FINISH)windup=null;
        if(step==Step.RESOLVE)healing=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(!valid(a,tick,step)||(step!=Step.AIM&&!scope(expected.target,a)))return no(State.STALE);
            var ra=host.observeRay(a,tick);var ha=step==Step.RESOLVE?host.observeEffectiveHealthAndPower(a,tick):null;
            var b=host.current(owner,tick,step);
            if(!valid(b,tick,step)||!same(a,b))return no(State.STALE);
            var rb=host.observeRay(b,tick);
            if(stopped)return no(State.OFF);
            if(!ray(ra,a,tick)||!ray(rb,b,tick)||!sameRay(ra,rb))return no(State.STALE);
            if(step==Step.AIM){windup=new Pending(b,event,tick+WINDUP);return new Result(State.WINDUP,windup.when,0);}
            if(step==Step.FINISH){healing=new Pending(b,expected.cast,tick+DELAY);ready=tick+COOLDOWN;
                return new Result(State.PENDING,healing.when,0);}
            var hb=host.observeEffectiveHealthAndPower(b,tick);
            if(stopped)return no(State.OFF);
            if(!nativeHealth(ha,a,tick)||!nativeHealth(hb,b,tick)||!sameHealth(ha,hb)||hb.truth==rb.truth)return no(State.STALE);
            int hp=(int)Math.min((long)hb.powerH*(self(b)?60:85)/100L,hb.max-hb.hp);
            if(hp==0)return no(State.EMPTY);
            try{
                var commit=host.settleWishOnce(new Plan(owner,b,expected.cast,hb,hp,false));
                if(commit==Commit.REFUSED)return no(State.STALE);
                if(commit==Commit.APPLIED)return new Result(State.HEALED,-1,hp);
            }catch(RuntimeException ambiguous){/* no retries after ambiguous real heal */}
            stopped=true;
            return no(State.UNKNOWN);
        }catch(RuntimeException unavailable){return no(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){windup=null;healing=null;stopped=true;}}
}
