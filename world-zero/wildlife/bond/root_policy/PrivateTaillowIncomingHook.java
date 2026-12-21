package origins.partybond.root;
import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
/** Isolated OFF noncanceling player damage observer for exact F060 Guts crossing. No native HP/speed/damage mutation here. */
public final class PrivateTaillowIncomingHook{
    private static volatile PrivateTaillowIncomingHook active;private static boolean armedOnce,arming;
    record Scope(Object session,Object life,Object profile,Object bond,UUID root,Object room,boolean normalFlying){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&root!=null&&!root.equals(new UUID(0,0))&&room!=null&&normalFlying;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&root.equals(s.root)&&room==s.room;}}
    record Attack(UUID id,Object action,class_1309 mob,class_1282 source,int tick,boolean exactControlledHostile,boolean directOrdinary){
        boolean same(Attack a){return a!=null&&id!=null&&id.equals(a.id)&&action!=null&&action==a.action&&mob==a.mob&&source==a.source&&tick==a.tick&&exactControlledHostile&&a.exactControlledHostile&&directOrdinary&&a.directOrdinary;}}
    record Health(float hp,float max,float absorption){boolean valid(){return Float.isFinite(hp)&&Float.isFinite(max)&&Float.isFinite(absorption)&&hp>=0&&max>0&&hp<=max&&absorption>=0;}}
    private record Frame(class_1282 source,float received,Scope scope,Attack attack,Health before,int tick,Object connection){}
    static final class Proof{
        private final PrivateTaillowIncomingHook issuer;private final Frame frame;private final Health after;
        private Proof(PrivateTaillowIncomingHook issuer,Frame frame,Health after){this.issuer=issuer;this.frame=frame;this.after=after;}
        Scope scope(){return frame.scope;}Attack attack(){return frame.attack;}Health before(){return frame.before;}Health after(){return after;}int tick(){return frame.tick;}
        class_3222 player(){return issuer.player;}class_3218 world(){return issuer.world;}MinecraftServer server(){return issuer.server;}
    }
    interface Mount{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        boolean exclusiveCurrent(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Attack classify(Scope s,class_1282 source,int t);
        boolean settled(Proof proof,int t);
    }
    interface Sink{void crossed(PrivateTaillowIncomingHook hook,Proof exact);}
    private final MinecraftServer server;private final class_3218 world;private final class_3222 player;private final NativeRootBondEligibility eligibility;private final Mount authority;private final Sink sink;
    private final HashSet<UUID> attacks=new HashSet<>();private final IdentityHashMap<Object,Boolean> actions=new IdentityHashMap<>();
    private Frame pending;private Proof currentProof;private boolean taken,busy,closed;
    private PrivateTaillowIncomingHook(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Mount a,Sink sink){server=s;world=w;player=p;eligibility=e;authority=a;this.sink=sink;}
    static synchronized PrivateTaillowIncomingHook arm(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Mount a,Sink sink,Path roots,Path catalog)throws IOException{
        if(!on||armedOnce||arming||active!=null||s==null||w==null||p==null||admitted==null||a==null||sink==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!FabricLoader.getInstance().isModLoaded("origins_taillow_incoming_review")||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))return null;
        arming=true;try{var hook=new PrivateTaillowIncomingHook(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,sink);if(hook.current(s.method_3780())==null)return null;armedOnce=true;active=hook;return hook;}
        catch(RuntimeException|LinkageError e){return null;}finally{arming=false;}}
    private Scope current(int t){if(closed||!server.method_18854()||server.method_3780()!=t||player.method_37908()!=world||player.field_13987==null||player.field_13987.method_32311()!=player||player.field_13974.method_14257()!=class_1934.field_9216
        ||server.method_3760().method_14602(player.method_5667())!=player||!authority.exclusiveCurrent(server,world,player,t))return null;
        var s=authority.current(server,world,player,t);if(s==null||!s.valid())return null;var e=eligibility.observe(world,player,t,s.root);return e.role()==PlayerClass.ROGUE&&e.decision().reason()==Reason.BASE_ELIGIBLE&&"F060".equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session?s:null;}
    private Health health(){return new Health(player.method_6032(),player.method_6063(),player.method_6067());}
    static boolean crossed(Health before,Health after,float raw){
        return before!=null&&after!=null&&before.valid()&&after.valid()&&before.max==after.max&&before.hp>after.hp&&after.hp>0
            &&(double)before.hp*100>=(double)before.max*35&&(double)after.hp*100<(double)before.max*35
            &&NativeDamageReadback.bounded(before.hp,before.absorption,after.hp,after.absorption,raw);
    }
    private boolean nativeAttack(Attack a,class_1282 src,int t){if(a==null||src==null||a.id==null||a.id.equals(new UUID(0,0))||a.action==null||a.source!=src||a.tick!=t||!a.exactControlledHostile||!a.directOrdinary
        ||!src.method_49708(class_8111.field_42360)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_43116)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245))return false;
        var mob=a.mob;return mob!=null&&mob!=player&&src.method_5526()==mob&&src.method_5529()==mob&&mob.method_37908()==world&&mob.method_5805()&&!mob.method_31481()&&world.method_14190(mob.method_5667())==mob;}
    public static void head(class_1657 p,class_1282 src,float received){var h=active;if(h==null||h.player!=p||!h.server.method_18854())return;
        if(h.busy||h.pending!=null){h.close();return;}h.busy=true;
        try{int t=h.server.method_3780();var s=h.current(t);var hp=h.health();if(s==null||!hp.valid()||!Float.isFinite(received)||received<0){h.close();return;}
            var a=h.authority.classify(s,src,t);if(a!=null){if(!h.nativeAttack(a,src,t)||h.attacks.size()>=65536||!h.attacks.add(a.id)||h.actions.put(a.action,Boolean.TRUE)!=null){h.close();return;}}
            if(active!=h||h.closed)return;h.pending=new Frame(src,received,s,a,hp,t,h.player.field_13987);
        }catch(RuntimeException|LinkageError e){h.close();}finally{h.busy=false;}}
    public static void finish(class_1657 p,class_1282 src){var h=active;if(h==null||h.player!=p||!h.server.method_18854())return;
        if(h.busy||h.pending==null){h.close();return;}h.busy=true;var f=h.pending;
        try{int t=h.server.method_3780();if(f.source!=src||f.tick!=t||f.connection!=h.player.field_13987||!f.scope.same(h.current(t))){h.close();return;}
            if(f.attack==null)return;var a=h.authority.classify(f.scope,src,t);if(!f.attack.same(a)||!h.nativeAttack(a,src,t)){h.close();return;}var hp=h.health();
            if(!hp.valid()||hp.max!=f.before.max||!NativeDamageReadback.bounded(f.before.hp,f.before.absorption,hp.hp,hp.absorption,f.received)){h.close();return;}
            if(crossed(f.before,hp,f.received)){var proof=new Proof(h,f,hp);if(!h.authority.settled(proof,t)||active!=h||h.closed||!f.scope.same(h.current(t))){h.close();return;}
                h.currentProof=proof;h.taken=false;h.sink.crossed(h,proof);}
        }catch(RuntimeException|LinkageError e){h.close();}finally{h.pending=null;h.currentProof=null;h.taken=false;h.busy=false;}}
    /** Exact current proof can be consumed once only during synchronous approved callback, never minted by callers. */
    boolean take(Proof p){if(p==null||p.issuer!=this||!server.method_18854()||active!=this||closed||!busy||taken||currentProof!=p||pending!=p.frame||server.method_3780()!=p.tick())return false;if(p.frame.connection!=player.field_13987||!p.frame.scope.same(current(p.tick()))||!p.after.equals(health())||active!=this||closed)return false;taken=true;return true;}
    synchronized void close(){if(closed||!server.method_18854())return;closed=true;if(active==this)active=null;pending=null;currentProof=null;taken=true;}
}
