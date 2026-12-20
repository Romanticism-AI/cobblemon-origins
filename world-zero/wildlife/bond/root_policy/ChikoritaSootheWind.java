package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.V;

/** OFF F038 Soothe Wind, two discrete authenticated healing pulses; no world or Leaf Guard writes. */
final class ChikoritaSootheWind {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String FAN="origins_signature:f038/herbal_wind_fan";
    static final int CAST=7,INTERVAL=20,COOLDOWN=200;
    enum Step { START, PULSE }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, EMPTY, PULSED, UNKNOWN }
    enum Commit { APPLIED, REFUSED }
    enum Shape { BASE(7,40), CROSSBREEZE(5.5,55);
        final double range,edge;
        Shape(double range,int halfAngle){this.range=range;this.edge=Math.cos(Math.toRadians(halfAngle));}
    }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object nativeWeapon,boolean verified) {}
    record Priest(Read root,PlayerClass role,boolean grass,UUID chikorita,Object bond,Object life,Object profile,
                  Object room,Object group,boolean groupKnown,V eye,double forwardX,double forwardZ,
                  boolean alive,boolean weaponKnown,Weapon hand) {}
    record Recipient(UUID id,Object actor,Object session,Object life,Object room,Object group,Object consent,
                     V contact,boolean authenticated,boolean living,boolean willing,boolean loaded,boolean visible,int hp,int max) {}
    record Power(Object evaluator,Object actor,Object life,int tick,int hPower) {}
    record Frame(Priest priest,Power healing,boolean complete,List<Recipient> recipients) {}
    record Heal(Recipient exact,int amount) {}
    record Pulse(UUID owner,long cast,int ordinal,Shape shape,List<Heal> amounts) {}
    record Result(State state,int ordinal,int recipients,Shape shape) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        /** One atomic deduplicated capped pulse. Any real heal event/Leaf Guard decision belongs to the separate live host. */
        Commit healPulseOnce(Frame exact,Pulse plan);
    }
    private record Pending(Priest scope,Shape shape,long cast,int first,int ordinal) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private long serial=-1;
    private int lastTick=-1,ready;
    private boolean stopped,busy;
    private ChikoritaSootheWind(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static ChikoritaSootheWind candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path catalog)throws IOException{
        if(!on)return new ChikoritaSootheWind(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||catalog==null)throw new IllegalArgumentException("missing F038 scope");
        if(!PIN.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F038");
        return new ChikoritaSootheWind(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private Shape check(Priest p,int tick){
        if(p==null||p.root==null||p.root.server()!=server||!owner.equals(p.root.account())||p.role!=PlayerClass.PRIEST
            ||!p.grass||!id(p.chikorita)||p.bond==null||p.life==null||p.profile==null||p.room==null||!p.groupKnown
            ||p.eye==null||!p.eye.valid()||!p.alive||!p.weaponKnown||!"cobblemon:chikorita".equals(p.root.species()))return null;
        double unit=Math.hypot(p.forwardX,p.forwardZ);
        if(!Double.isFinite(unit)||Math.abs(unit-1)>1e-6)return null;
        var root=roots.assess(p.role,tick,p.chikorita,p.root,p.root);
        if(root.reason()!=Reason.BASE_ELIGIBLE||!"F038".equals(root.family()))return null;
        var w=p.hand;
        if(w==null||!FAN.equals(w.key))return Shape.BASE;
        return id(w.instance)&&id(w.generation)&&owner.equals(w.owner)&&w.nativeWeapon!=null&&w.verified?Shape.CROSSBREEZE:null;
    }
    private static boolean scope(Priest a,Priest b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.chikorita.equals(b.chikorita)
            &&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room&&a.group==b.group;
    }
    private static boolean sameWeapon(Weapon a,Weapon b){
        return a==null||b==null?a==b:a.equals(b)&&a.nativeWeapon==b.nativeWeapon;
    }
    private static boolean same(Priest a,Priest b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.forwardX==b.forwardX&&a.forwardZ==b.forwardZ
            &&sameWeapon(a.hand,b.hand);
    }
    private static boolean exactRecipient(Recipient a,Recipient b){
        return a.equals(b)&&a.actor==b.actor&&a.session==b.session&&a.life==b.life&&a.room==b.room
            &&a.group==b.group&&a.consent==b.consent;
    }
    private boolean eligible(Recipient r,Priest p,Shape shape){
        if(r==null||!id(r.id)||r.actor==null||r.session==null||r.life==null||r.room!=p.room||r.group!=p.group
            ||!r.authenticated||!r.living||r.hp<=0||r.max<r.hp||r.contact==null||!r.contact.valid()
            ||r.actor==p.root.pokemon()||r.id.equals(p.chikorita))return false;
        if(r.actor==p.root.player())return owner.equals(r.id)&&r.session==p.root.session()&&r.life==p.life;
        if(owner.equals(r.id)||p.group==null||r.consent==null||!r.willing||!r.loaded||!r.visible
            ||p.eye.distance2(r.contact)>shape.range*shape.range)return false;
        double dx=r.contact.x()-p.eye.x(),dz=r.contact.z()-p.eye.z(),n=Math.hypot(dx,dz);
        return n>1e-6&&dx*p.forwardX+dz*p.forwardZ>=shape.edge*n;
    }
    private static boolean power(Power h,Priest p,int tick){
        return h!=null&&h.evaluator!=null&&h.actor==p.root.player()&&h.life==p.life&&h.tick==tick&&h.hPower>0;
    }
    private static boolean samePower(Power a,Power b){return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&a.life==b.life;}
    private Map<UUID,Heal> cohort(Frame f,Shape shape,int tick){
        if(!f.complete||f.recipients==null||!power(f.healing,f.priest,tick))return null;
        var targets=new TreeMap<UUID,Recipient>();var identities=new IdentityHashMap<Object,UUID>();
        for(var r:new ArrayList<>(f.recipients)){
            if(!eligible(r,f.priest,shape))continue;
            var p=targets.putIfAbsent(r.id,r);var x=identities.putIfAbsent(r.actor,r.id);
            if((p!=null&&!exactRecipient(p,r))||(x!=null&&!x.equals(r.id)))return null;
        }
        var heals=new TreeMap<UUID,Heal>();
        for(var r:targets.values()){
            int amount=(int)Math.min((long)f.healing.hPower*(r.actor==f.priest.root.player()?20:35)/100L,r.max-r.hp);
            if(amount>0)heals.put(r.id,new Heal(r,amount));
        }
        return heals;
    }
    private static boolean sameCohort(Map<UUID,Heal> a,Map<UUID,Heal> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var x:a.entrySet()){
            var y=b.get(x.getKey());var z=x.getValue();
            if(z.amount!=y.amount||!exactRecipient(z.exact,y.exact))return false;
        }
        return true;
    }
    private static Result none(State s){return new Result(s,-1,0,null);}
    Result breathe(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return none(State.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-COOLDOWN-CAST||step==null)return none(State.INVALID);
        if(id<0||id<=serial)return none(State.REPLAY);
        serial=id;lastTick=tick;
        if(pending!=null&&tick>pending.first+pending.ordinal*INTERVAL){
            if(pending.ordinal==0&&tick<=pending.first+INTERVAL)
                pending=new Pending(pending.scope,pending.shape,pending.cast,pending.first,1);
            else pending=null;
        }
        if(step==Step.START&&(pending!=null||tick<ready))return none(State.NOT_READY);
        var saved=pending;
        if(step==Step.PULSE&&(saved==null||tick!=saved.first+saved.ordinal*INTERVAL))return none(State.NOT_READY);
        // Terminal scheduled ordinal before any native callback; no catch-up or duplicate delivery.
        if(step==Step.PULSE)pending=saved.ordinal==0?new Pending(saved.scope,saved.shape,saved.cast,saved.first,1):null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            var shape=a==null?null:check(a.priest,tick);
            if(shape==null){pending=null;return none(State.STALE);}
            if(saved!=null&&(saved.shape!=shape||!scope(saved.scope,a.priest)||!sameWeapon(saved.scope.hand,a.priest.hand))){
                pending=null;return none(State.STALE);
            }
            var first=step==Step.PULSE?cohort(a,shape,tick):null;
            var b=host.current(owner,tick,step);
            if(b==null||check(b.priest,tick)!=shape||!same(a.priest,b.priest)){pending=null;return none(State.STALE);}
            if(stopped)return none(State.OFF);
            if(step==Step.START){
                pending=new Pending(b.priest,shape,id,tick+CAST,0);ready=tick+CAST+COOLDOWN;
                return new Result(State.WINDUP,0,0,shape);
            }
            var second=cohort(b,shape,tick);
            if(!sameCohort(first,second)||!samePower(a.healing,b.healing))return none(State.STALE);
            if(second.isEmpty())return new Result(State.EMPTY,saved.ordinal,0,shape);
            var list=List.copyOf(second.values());
            try{
                var result=host.healPulseOnce(b,new Pulse(owner,saved.cast,saved.ordinal,shape,list));
                if(result==Commit.REFUSED)return none(State.STALE);
                if(result==Commit.APPLIED)return new Result(State.PULSED,saved.ordinal,list.size(),shape);
            }catch(RuntimeException ambiguous){/* do not grant later pulses after uncertain settlement */}
            stopped=true;pending=null;return none(State.UNKNOWN);
        }catch(RuntimeException unavailable){pending=null;return none(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){pending=null;stopped=true;}}
}
