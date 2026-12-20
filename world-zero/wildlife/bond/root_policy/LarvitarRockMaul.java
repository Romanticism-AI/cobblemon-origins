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

/** OFF Moltres F076 Dirt Brace and Rock Maul. No terrain break, movement lock, or native damage writer. */
final class LarvitarRockMaul {
    private static final String PIN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String RAM="origins_signature:f076/strata_ram";
    static final int BRACE_CAST=13,MAUL_CAST=11,CD=160,GRIT_LIFE=140,BARRIER_LIFE=60,EXTRA_RECOVERY=4;
    enum Affinity { ROCK, GROUND, OTHER }
    enum Step { BRACE_AIM, BRACE_FINISH, MAUL_AIM, MAUL_FINISH }
    enum State { OFF, INVALID, REPLAY, STALE, NOT_READY, WINDUP, BRACED, MAULED, REFUSED, UNKNOWN }
    enum Shape { BASE(3.5,35), WEDGE(2.85,50);
        final double range,edge;
        Shape(double r,double d){range=r;edge=Math.cos(Math.toRadians(d));}
    }
    enum Commit { APPLIED, REFUSED }
    record Weapon(String key,UUID instance,UUID generation,UUID owner,Object equipped,boolean verified) {}
    record Warrior(Read root,PlayerClass role,Affinity affinity,UUID larvitar,Object bond,Object life,Object profile,Object room,
                   V feet,V eye,double fx,double fz,boolean alive,boolean grounded,boolean weaponKnown,Weapon hand) {}
    record Rival(UUID id,Object actor,Object room,V at,boolean living,boolean admittedHostile,boolean visible,boolean loaded) {}
    record Pose(Object evaluator,Object actor,Object life,Object room,long cast,int from,int to,double voluntaryDistance,
                boolean continuous,boolean displacedIllegally) {}
    record Frame(Warrior warrior,boolean requestWedge,int offensivePowerB,boolean complete,List<Rival> rivals) {}
    record Barrier(UUID owner,long cast,Frame exact,Pose motion,int hpUnits,int until) {}
    record Swing(UUID owner,long cast,Frame exact,Shape shape,boolean grit,List<Rival> targets,int recoveryUntil) {}
    record Result(State state,boolean grit,Shape shape,int count,int recoveryUntil) {}
    interface Host {
        Frame current(UUID owner,int tick,Step step);
        Pose nativeMotionSince(Frame exact,long cast,int from,int tick);
        /** Independent real barrier issuance boundary; not a second write or local ground change. */
        Commit barrierOnce(Barrier exact);
        Commit maulOnce(Swing exact);
    }
    private record Pending(Warrior caster,long id,int begin,int due,Step kind,Shape shape) {}
    private final RootBondPolicy roots;
    private final Object server;
    private final UUID owner;
    private final Host host;
    private final Thread worker=Thread.currentThread();
    private Pending pending;
    private Warrior gritOwner;
    private int gritUntil,braceReady,maulReady,recovery,lastTick=-1;
    private long serial=-1;
    private boolean stopped,busy;
    private LarvitarRockMaul(RootBondPolicy roots,Object server,UUID owner,Host host){
        this.roots=roots;this.server=server;this.owner=owner;this.host=host;
    }
    static LarvitarRockMaul candidateOnly(boolean on,RootBondPolicy roots,Object server,UUID owner,Host host,Path source)throws IOException{
        if(!on)return new LarvitarRockMaul(null,null,null,null);
        if(roots==null||server==null||!id(owner)||host==null||source==null)throw new IllegalArgumentException("missing F076 scope");
        if(!PIN.equals(RootBondPolicy.digest(source)))throw new IOException("unreviewed F076");
        return new LarvitarRockMaul(roots,server,owner,host);
    }
    private static boolean id(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
    private boolean valid(Warrior w,int tick){
        if(w==null||w.root==null||w.root.server()!=server||!owner.equals(w.root.account())||w.role!=PlayerClass.WARRIOR
            ||(w.affinity!=Affinity.ROCK&&w.affinity!=Affinity.GROUND)||!id(w.larvitar)||w.bond==null||w.life==null
            ||w.profile==null||w.room==null||w.feet==null||!w.feet.valid()||w.eye==null||!w.eye.valid()
            ||w.feet.distance2(w.eye)>9||!w.alive||!w.grounded||!w.weaponKnown||!"cobblemon:larvitar".equals(w.root.species()))
            return false;
        double n=Math.hypot(w.fx,w.fz);
        if(!Double.isFinite(n)||Math.abs(n-1)>1e-6)return false;
        var d=roots.assess(w.role,tick,w.larvitar,w.root,w.root);
        return d.reason()==Reason.BASE_ELIGIBLE&&"F076".equals(d.family());
    }
    private Shape shape(Frame f){
        var g=f.warrior.hand;
        if(g!=null&&RAM.equals(g.key)&&(!id(g.instance)||!id(g.generation)||!owner.equals(g.owner)||g.equipped==null||!g.verified))return null;
        if(!f.requestWedge)return Shape.BASE;
        return g!=null&&RAM.equals(g.key)&&gritOwner!=null?Shape.WEDGE:null;
    }
    private static boolean scope(Warrior a,Warrior b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()&&a.larvitar.equals(b.larvitar)
            &&a.affinity==b.affinity&&a.bond==b.bond&&a.life==b.life&&a.profile==b.profile&&a.room==b.room;
    }
    private static boolean gear(Weapon a,Weapon b){return a==null||b==null?a==b:a.equals(b)&&a.equipped==b.equipped;}
    private static boolean exact(Warrior a,Warrior b){
        return a.root.same(b.root)&&scope(a,b)&&a.eye.equals(b.eye)&&a.feet.equals(b.feet)&&a.fx==b.fx&&a.fz==b.fz&&gear(a.hand,b.hand);
    }
    private static boolean validPose(Pose p,Frame f,Pending cast,int tick){
        var w=f.warrior;
        return p!=null&&p.evaluator!=null&&p.actor==w.root.player()&&p.life==w.life&&p.room==w.room&&p.cast==cast.id
            &&p.from==cast.begin&&p.to==tick&&Double.isFinite(p.voluntaryDistance)&&p.voluntaryDistance>=0
            &&p.voluntaryDistance<=.5&&p.continuous&&!p.displacedIllegally;
    }
    private static boolean samePose(Pose a,Pose b){
        return a.equals(b)&&a.evaluator==b.evaluator&&a.actor==b.actor&&a.life==b.life&&a.room==b.room;
    }
    private static boolean sameRival(Rival a,Rival b){return a.equals(b)&&a.actor==b.actor&&a.room==b.room;}
    private Map<UUID,Rival> scan(Frame f,Shape s){
        if(!f.complete||f.rivals==null)return null;
        var found=new TreeMap<UUID,Rival>();var unique=new IdentityHashMap<Object,UUID>();var w=f.warrior;
        for(var t:new ArrayList<>(f.rivals)){
            if(t==null||!id(t.id)||t.actor==null||t.room!=w.room||!t.living||!t.admittedHostile||!t.visible||!t.loaded
                ||t.actor==w.root.player()||t.actor==w.root.pokemon()||owner.equals(t.id)||w.larvitar.equals(t.id)
                ||t.at==null||!t.at.valid()||w.eye.distance2(t.at)>s.range*s.range)continue;
            double x=t.at.x()-w.eye.x(),z=t.at.z()-w.eye.z(),d=Math.hypot(x,z);
            if(d<=1e-6||x*w.fx+z*w.fz<s.edge*d)continue;
            var a=found.putIfAbsent(t.id,t);var b=unique.putIfAbsent(t.actor,t.id);
            if((a!=null&&!sameRival(a,t))||(b!=null&&!t.id.equals(b)))return null;
        }
        return found;
    }
    private static boolean sameScan(Map<UUID,Rival> a,Map<UUID,Rival> b){
        if(a==null||b==null||!a.keySet().equals(b.keySet()))return false;
        for(var x:a.entrySet())if(!sameRival(x.getValue(),b.get(x.getKey())))return false;
        return true;
    }
    private void clear(){pending=null;gritOwner=null;}
    private Result out(State s){return new Result(s,gritOwner!=null,null,0,recovery);}
    Result act(long id,int tick,Step step){
        if(roots==null||stopped||busy||Thread.currentThread()!=worker)return new Result(State.OFF,false,null,0,0);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-CD||step==null)return out(State.INVALID);
        if(id<0||id<=serial)return out(State.REPLAY);
        serial=id;lastTick=tick;
        if(gritOwner!=null&&tick>=gritUntil)gritOwner=null;
        if(pending!=null&&tick>pending.due)pending=null;
        boolean aiming=step==Step.BRACE_AIM||step==Step.MAUL_AIM,brace=step==Step.BRACE_AIM||step==Step.BRACE_FINISH;
        if(aiming&&(pending!=null||tick<recovery||tick<(brace?braceReady:maulReady)))return out(State.NOT_READY);
        var p=pending;
        if(!aiming&&(p==null||p.due!=tick||p.kind!=(brace?Step.BRACE_AIM:Step.MAUL_AIM)))return out(State.NOT_READY);
        if(!aiming)pending=null;
        busy=true;
        try{
            var a=host.current(owner,tick,step);
            if(a==null||!valid(a.warrior,tick)){clear();return out(State.STALE);}
            if(gritOwner!=null&&!scope(gritOwner,a.warrior))gritOwner=null;
            if(!aiming&&!scope(p.caster,a.warrior))return out(State.STALE);
            var s=brace?Shape.BASE:shape(a);
            if(s==null||(!aiming&&!brace&&(p.shape!=s||!gear(p.caster.hand,a.warrior.hand)
                ||p.caster.fx!=a.warrior.fx||p.caster.fz!=a.warrior.fz)))return out(State.STALE);
            if(brace&&a.offensivePowerB<=0)return out(State.INVALID);
            var motion=!aiming&&brace?host.nativeMotionSince(a,p.id,p.begin,tick):null;
            var first=!aiming&&!brace?scan(a,s):null;
            var b=host.current(owner,tick,step);
            if(b==null||!valid(b.warrior,tick)||!exact(a.warrior,b.warrior)||(!brace&&shape(b)!=s)){clear();return out(State.STALE);}
            if(stopped)return out(State.OFF);
            if(aiming){pending=new Pending(b.warrior,id,tick,tick+(brace?BRACE_CAST:MAUL_CAST),step,s);return out(State.WINDUP);}
            if(brace){
                var verified=host.nativeMotionSince(b,p.id,p.begin,tick);
                if(stopped)return out(State.OFF);
                if(!validPose(motion,a,p,tick)||!validPose(verified,b,p,tick)||!samePose(motion,verified)
                    ||a.offensivePowerB!=b.offensivePowerB)return out(State.STALE);
                int hp=(int)((long)b.offensivePowerB*30/100L);
                try{
                    var result=host.barrierOnce(new Barrier(owner,p.id,b,verified,hp,tick+BARRIER_LIFE));
                    if(result==Commit.REFUSED)return out(State.REFUSED);
                    if(result==Commit.APPLIED){gritOwner=b.warrior;gritUntil=tick+GRIT_LIFE;braceReady=tick+CD;return out(State.BRACED);}
                }catch(RuntimeException ambiguous){/* barrier may have applied */}
            }else{
                var second=scan(b,s);
                if(!sameScan(first,second))return out(State.STALE);
                boolean boosted=gritOwner!=null;
                try{
                    var status=host.maulOnce(new Swing(owner,p.id,b,s,boosted,List.copyOf(second.values()),tick+(boosted?EXTRA_RECOVERY:0)));
                    if(status==Commit.REFUSED)return out(State.REFUSED);
                    if(status==Commit.APPLIED){
                        gritOwner=null;maulReady=tick+CD;recovery=tick+(boosted?EXTRA_RECOVERY:0);
                        return new Result(State.MAULED,false,s,second.size(),recovery);
                    }
                }catch(RuntimeException ambiguous){/* never repeat uncertain hit or spend */}
            }
            clear();stopped=true;return out(State.UNKNOWN);
        }catch(RuntimeException unavailable){clear();return out(State.STALE);}
        finally{busy=false;}
    }
    void revoke(){if(Thread.currentThread()==worker){stopped=true;clear();}}
}
