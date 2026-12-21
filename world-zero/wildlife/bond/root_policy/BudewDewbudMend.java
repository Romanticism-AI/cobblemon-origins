package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF exact direct F035 Dewbud Mend: distinct from voluntary Dewpatch and Natural Cure. */
final class BudewDewbudMend {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final int CAST=5,CD=160;
    enum Affinity{GRASS,POISON,OTHER}
    enum Step{AIM,FINISH}
    enum State{OFF,INVALID,REPLAY,STALE,NOT_READY,WINDUP,EMPTY,HEALED,UNKNOWN}
    enum Commit{APPLIED,REFUSED}
    record Priest(Read root,PlayerClass role,Affinity affinity,UUID budew,Object bond,Object life,Object profile,Object party,Object partyRevision,Object room,V eye,boolean alive){}
    record Recipient(UUID id,Object actor,Object session,Object life,Object party,Object partyRevision,Object room,Object consent,V contact,
                     boolean authenticated,boolean alive,boolean consenting){}
    record Frame(Priest priest,Recipient target){}
    record Ray(Object evaluator,Object world,Object room,Object caster,Object recipient,V eye,V contact,int tick,boolean visible,boolean loaded){}
    record Health(Object evaluator,Object target,Object life,int tick,int hp,int max,int hPower){}
    record Plan(UUID owner,Frame exact,Health snapshot,int heal){}
    record Result(State state,int healed){}
    interface Host{
        Frame current(UUID owner,int tick,Step step);
        Ray ray(Frame exact,int tick);
        Health health(Frame exact,int tick);
        Commit healOnce(Plan p);
    }
    private record Pending(Frame frame,int due){}
    private final RootBondPolicy roots;private final Object server;private final UUID owner;private final Host host;
    private final Thread worker=Thread.currentThread();private Pending pending;private int ready,last=-1;private long serial=-1;private boolean busy,stopped;
    private BudewDewbudMend(RootBondPolicy r,Object s,UUID o,Host h){roots=r;server=s;owner=o;host=h;}
    static BudewDewbudMend candidateOnly(boolean on,RootBondPolicy r,Object s,UUID o,Host h,Path catalog)throws IOException{
        if(!on)return new BudewDewbudMend(null,null,null,null);
        if(r==null||s==null||!id(o)||h==null||catalog==null||!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("missing exact F035 Mend policy");
        return new BudewDewbudMend(r,s,o,h);
    }
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static boolean self(Frame f){return f.priest.root.player()==f.target.actor;}
    private boolean valid(Frame f,int t){
        if(f==null||f.priest==null||f.target==null)return false;var p=f.priest;var a=f.target;
        if(p.root==null||p.root.server()!=server||!owner.equals(p.root.account())||p.role!=PlayerClass.PRIEST||!(p.affinity==Affinity.GRASS||p.affinity==Affinity.POISON)
            ||!id(p.budew)||p.bond==null||p.life==null||p.profile==null||p.partyRevision==null||p.room==null||p.eye==null||!p.eye.valid()||!p.alive
            ||!"cobblemon:budew".equals(p.root.species())||!id(a.id)||a.actor==null||a.actor==p.root.pokemon()||a.id.equals(p.budew)||a.session==null
            ||a.life==null||a.partyRevision!=p.partyRevision||a.room!=p.room||a.contact==null||!a.contact.valid()||!a.alive||!a.authenticated
            ||p.eye.distance2(a.contact)>100)return false;
        if(self(f)){if(!owner.equals(a.id)||a.session!=p.root.session()||a.life!=p.life||a.party!=p.party)return false;}
        else if(owner.equals(a.id)||p.party==null||a.party!=p.party||!a.consenting||a.consent==null)return false;
        var d=roots.assess(p.role,t,p.budew,p.root,p.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F035".equals(d.family());
    }
    private static boolean scope(Frame a,Frame b){
        var x=a.priest;var y=b.priest;var u=a.target;var v=b.target;
        return x.root.world()==y.root.world()&&x.root.player()==y.root.player()&&x.root.session()==y.root.session()&&x.root.party()==y.root.party()
            &&x.root.pokemon()==y.root.pokemon()&&x.budew.equals(y.budew)&&x.affinity==y.affinity&&x.bond==y.bond&&x.life==y.life&&x.profile==y.profile
            &&x.party==y.party&&x.partyRevision==y.partyRevision&&x.room==y.room&&u.id.equals(v.id)&&u.actor==v.actor&&u.session==v.session
            &&u.life==v.life&&u.party==v.party&&u.partyRevision==v.partyRevision&&u.room==v.room&&u.consent==v.consent;
    }
    private static boolean same(Frame a,Frame b){return a.priest.root.same(b.priest.root)&&scope(a,b)&&a.priest.eye.equals(b.priest.eye)&&a.target.contact.equals(b.target.contact);}
    private static boolean ray(Ray r,Frame f,int t){return r!=null&&r.evaluator!=null&&r.world==f.priest.root.world()&&r.room==f.priest.room
        &&r.caster==f.priest.root.player()&&r.recipient==f.target.actor&&r.eye.equals(f.priest.eye)&&r.contact.equals(f.target.contact)&&r.tick==t&&r.visible&&r.loaded;}
    private static boolean health(Health h,Frame f,int t){return h!=null&&h.evaluator!=null&&h.target==f.target.actor&&h.life==f.target.life&&h.tick==t
        &&h.hp>0&&h.max>=h.hp&&h.hPower>0&&h.hPower<=1_000_000;}
    static int amount(int power,boolean self,int missing){return power<=0||power>1_000_000||missing<=0?0:(int)Math.min((long)power*(self?58:82)/100,missing);}
    private static Result no(State s){return new Result(s,0);}
    Result cast(long id,int t,Step step){
        if(roots==null||stopped||busy||worker!=Thread.currentThread())return no(State.OFF);
        if(id<0||t<0||t<last||t>Integer.MAX_VALUE-CD||step==null)return no(State.INVALID);
        if(id<=serial)return no(State.REPLAY);serial=id;last=t;if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&(pending!=null||t<ready))return no(State.NOT_READY);
        if(step==Step.FINISH&&(pending==null||pending.due!=t))return no(State.NOT_READY);
        var old=pending;if(step==Step.FINISH)pending=null;busy=true;
        try{
            var a=host.current(owner,t,step);if(!valid(a,t)||old!=null&&!scope(old.frame,a))return no(State.STALE);
            var ra=host.ray(a,t);var ha=step==Step.FINISH?host.health(a,t):null;var b=host.current(owner,t,step);
            if(!valid(b,t)||!same(a,b))return no(State.STALE);
            var rb=host.ray(b,t);if(!ray(ra,a,t)||!ray(rb,b,t)||!ra.equals(rb)||ra.evaluator!=rb.evaluator)return no(State.STALE);
            if(step==Step.AIM){pending=new Pending(b,t+CAST);return no(State.WINDUP);}
            var hb=host.health(b,t);if(!health(ha,a,t)||!health(hb,b,t)||!ha.equals(hb)||ha.evaluator!=hb.evaluator||hb.evaluator==rb.evaluator)return no(State.STALE);
            int heal=amount(hb.hPower,self(b),hb.max-hb.hp);
            if(heal==0){ready=t+CD;return no(State.EMPTY);}
            try{
                var c=host.healOnce(new Plan(owner,b,hb,heal));
                if(c==Commit.REFUSED)return no(State.STALE);
                if(c==Commit.APPLIED){ready=t+CD;return new Result(State.HEALED,heal);}
            }catch(RuntimeException ambiguous){}
            stopped=true;return no(State.UNKNOWN);
        }catch(RuntimeException unavailable){return no(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(worker==Thread.currentThread()){stopped=true;pending=null;}}
}
