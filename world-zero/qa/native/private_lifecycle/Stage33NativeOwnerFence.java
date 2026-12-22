package origins.qa.lifecycle;

import java.net.InetSocketAddress;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.class_1934;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7822;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Single native owner lock shared by every Stage33 mutation lane. No watcher/command registration.
 * A restarted writer never receives a second native-write token for an unresolved old operation. */
public final class Stage33NativeOwnerFence {
    private static final String ACTIVE_RUNTIME=null;
    interface Host{
        boolean exactDeployment(MinecraftServer s,class_3218 w,Stage33RuntimeComposition.Scope scope);
        boolean originalAuthenticated(MinecraftServer s,class_3218 w,class_3222 p,Stage33OwnerPermit.Plan plan);
        default boolean safeToFreeze(class_3218 w,class_3222 p,Stage33OwnerPermit.Plan plan){return false;}
        default boolean exactPaidThrowInput(class_3218 w,class_3222 p,Stage33OwnerPermit.Plan plan,int selected,String unitFingerprint){return false;}
        default boolean exactPaidReturnPickup(class_3218 w,class_3222 p,Stage33OwnerPermit.Plan plan,net.minecraft.class_1542 object,String unitFingerprint){return false;}
        boolean durableRecovered(Stage33OwnerPermit.Permit permit);
        boolean durableReleased(Stage33OwnerPermit.Permit permit);
    }
    private enum Phase{RESERVED,STARTED,QUARANTINED}
    private static final class Entry {
        final Stage33OwnerPermit.Plan plan;final Object generation=new Object();
        Phase phase=Phase.RESERVED;boolean used,inputClaimed;class_3222 player;class_7822 session;class_2535 connection;
        Entry(Stage33OwnerPermit.Plan p){plan=p;}
    }
    public static final class WriteToken {
        private final Stage33NativeOwnerFence owner;private final UUID actor;private final Object generation;private final String lane,intent;private final UUID nonce;
        private WriteToken(Stage33NativeOwnerFence owner,Entry e){this.owner=owner;actor=e.plan.owner();generation=e.generation;lane=e.plan.lane();intent=e.plan.intent();nonce=e.plan.nonce();}
        public UUID owner(){return actor;}public String lane(){return lane;}public UUID nonce(){return nonce;}public String intentSha(){return intent;}
    }
    private final MinecraftServer server;private final class_3218 world;private final Stage33RuntimeComposition.Scope scope;private final SecretKey coordinator;private final Host host;
    private final Map<UUID,Entry> locks=new HashMap<>();
    private Stage33NativeOwnerFence(MinecraftServer s,class_3218 w,Stage33RuntimeComposition.Scope scope,SecretKey k,Host h){server=s;world=w;this.scope=scope;coordinator=k;host=h;}
    static Stage33NativeOwnerFence candidate(boolean requested,MinecraftServer s,class_3218 w,Stage33RuntimeComposition.Scope scope,SecretKey coordinator,Host host){
        if(!requested)return null;
        if(ACTIVE_RUNTIME==null||scope==null||!scope.valid()||!ACTIVE_RUNTIME.equals(scope.activeRuntime())||s==null||w==null||coordinator==null||host==null||
            !s.method_18854()||s.method_3760().method_14571().size()!=0||!host.exactDeployment(s,w,scope))
            throw new IllegalStateException("no reviewed exact owner fence runtime");
        return new Stage33NativeOwnerFence(s,w,scope,coordinator,host);
    }
    boolean accepts(MinecraftServer s,Stage33RuntimeComposition.Scope exact){return s==server&&scope.equals(exact)&&current();}
    private boolean current(){
        return server!=null&&world!=null&&server.method_18854()&&world.method_8503()==server&&host.exactDeployment(server,world,scope);
    }
    private Stage33OwnerPermit.Permit exact(byte[] raw,byte[] seal){
        if(!current())return null;var p=Stage33OwnerPermit.verify(raw,seal,coordinator);
        return p!=null&&scope.world().equals(p.plan().world())&&scope.deployment().equals(p.plan().deployment())?p:null;
    }
    private class_2535 connection(class_3222 p){
        try{var field=class_8609.class.getDeclaredField("field_45013");return field.trySetAccessible()?(class_2535)field.get(p.field_13987):null;}
        catch(ReflectiveOperationException|RuntimeException e){return null;}
    }
    private boolean actor(class_3222 p,Stage33OwnerPermit.Plan plan,class_7822 ss,class_2535 conn){
        if(p==null||ss==null||conn==null||ss.method_51466()||!plan.owner().equals(p.method_5667())||!plan.session().equals(ss.comp_1085())||
            p.method_45163()!=ss||connection(p)!=conn||p.field_13987==null||p.field_13987.method_32311()!=p||p.method_37908()!=world||
            !p.method_5805()||p.method_31481()||p.field_13974.method_14257()!=class_1934.field_9216||!conn.method_10758()||!conn.method_10771()||conn.method_10756())return false;
        var profile=p.method_7334();var mgr=server.method_3760();var peer=conn.method_10755();
        return profile!=null&&plan.owner().equals(profile.getId())&&mgr.method_14602(plan.owner())==p&&mgr.method_14587(profile)&&!mgr.method_14569(profile)&&
            peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress()&&host.originalAuthenticated(server,world,p,plan);
    }
    synchronized boolean installReserved(byte[] raw,byte[] seal,class_3222 p){
        var q=exact(raw,seal);if(q==null||!"RESERVED".equals(q.phase())||p==null||locks.containsKey(q.plan().owner())||
            world.method_8510()<q.tick()||world.method_8510()>q.plan().expires())return false;
        var ss=p.method_45163();var conn=connection(p);if(!actor(p,q.plan(),ss,conn)||p.field_7512!=p.field_7498||!p.field_7512.method_34255().method_7960()||p.method_6115()||p.method_5765()||!host.safeToFreeze(world,p,q.plan()))return false;
        var e=new Entry(q.plan());e.player=p;e.session=ss;e.connection=conn;locks.put(q.plan().owner(),e);return true;
    }
    synchronized boolean advance(byte[] raw,byte[] seal){
        var q=exact(raw,seal);if(q==null||!"STARTED".equals(q.phase()))return false;var e=locks.get(q.plan().owner());
        if(e==null||e.phase!=Phase.RESERVED||!e.plan.equals(q.plan())||world.method_8510()<q.tick()||world.method_8510()>q.plan().expires()||
            !actor(e.player,e.plan,e.session,e.connection))return false;
        e.phase=Phase.STARTED;return true;
    }
    synchronized boolean hydrate(byte[] raw,byte[] seal){
        var q=exact(raw,seal);if(q==null||locks.containsKey(q.plan().owner())||!Set.of("RESERVED","STARTED").contains(q.phase())||
            !host.durableRecovered(q)||!host.durableRecovered(q))return false;
        var e=new Entry(q.plan());e.phase="STARTED".equals(q.phase())?Phase.QUARANTINED:Phase.RESERVED;
        e.used=e.phase==Phase.QUARANTINED;locks.put(q.plan().owner(),e);return true;
    }
    synchronized boolean paidThrowInput(class_3222 p,net.minecraft.class_1268 hand){
        if(!current()||p==null||hand!=net.minecraft.class_1268.field_5808)return false;
        var e=locks.get(p.method_5667());
        if(e==null||e.phase!=Phase.STARTED||e.used||e.inputClaimed||!e.plan.lane().equals("CAPTURE_STOCK")||e.player!=p||
            !actor(p,e.plan,e.session,e.connection))return false;
        var inv=p.method_31548();int selected=inv.field_7545;
        if(selected<0||selected>8||inv.method_5438(selected)!=p.method_5998(hand))return false;
        var unit=origins.nativeproof.ModeCaptureBallFingerprint.fingerprint(inv.method_5438(selected),world.method_30349());
        if(!Stage33OwnerPermit.hash(unit)||!origins.nativeproof.ModeCaptureNativeObserver.paidUseExact(p,hand)||!host.exactPaidThrowInput(world,p,e.plan,selected,unit)||!host.exactPaidThrowInput(world,p,e.plan,selected,unit))return false;
        e.inputClaimed=true;return true;
    }
    synchronized boolean paidReturnPickup(class_3222 p,net.minecraft.class_1542 object){
        if(!current()||p==null||object==null||object.method_37908()!=world||object.method_31481()||world.method_14190(object.method_5667())!=object)return false;
        var e=locks.get(p.method_5667());
        if(e==null||e.phase!=Phase.STARTED||e.used||e.inputClaimed||!e.plan.lane().equals("CAPTURE_STOCK")||e.player!=p||
            !actor(p,e.plan,e.session,e.connection))return false;
        var stack=object.method_6983();if(stack==null||stack.method_7960()||stack.method_7947()!=1)return false;
        var unit=origins.nativeproof.ModeCaptureBallFingerprint.fingerprint(stack,world.method_30349());
        if(!Stage33OwnerPermit.hash(unit)||!origins.nativeproof.ModeCaptureNativeObserver.paidMissReturnExact(object,p)||!host.exactPaidReturnPickup(world,p,e.plan,object,unit)||!host.exactPaidReturnPickup(world,p,e.plan,object,unit))return false;
        e.inputClaimed=true;return true;
    }
    public synchronized WriteToken claim(class_3222 p,String lane,UUID nonce,String intentSha){
        if(!current()||p==null||lane==null||nonce==null||!Stage33OwnerPermit.hash(intentSha))return null;var e=locks.get(p.method_5667());
        if(e==null||e.phase!=Phase.STARTED||e.used||!e.plan.lane().equals(lane)||!e.plan.nonce().equals(nonce)||!e.plan.intent().equals(intentSha)||e.player!=p||
            !actor(p,e.plan,e.session,e.connection))return null;
        e.used=true;return new WriteToken(this,e);
    }
    /** Worker-safe identity check; never dereferences a live player/world on another thread. */
    public synchronized boolean stillFrozen(WriteToken t){
        if(t==null||t.owner!=this)return false;var e=locks.get(t.actor);
        return e!=null&&e.used&&e.generation==t.generation&&e.plan.nonce().equals(t.nonce)&&e.plan.lane().equals(t.lane)&&e.phase==Phase.STARTED;
    }
    public synchronized void quarantine(WriteToken t){
        if(t==null||t.owner!=this)return;var e=locks.get(t.actor);
        if(e!=null&&e.generation==t.generation&&e.used&&e.phase==Phase.STARTED)e.phase=Phase.QUARANTINED;
    }
    synchronized void lost(UUID owner){
        var e=locks.get(owner);if(e==null)return;
        if(e.phase==Phase.STARTED)e.phase=Phase.QUARANTINED;
        e.player=null;e.session=null;e.connection=null;
    }
    synchronized boolean release(byte[] raw,byte[] seal){
        var q=exact(raw,seal);if(q==null||world.method_8510()<q.tick()||!Set.of("SETTLED","EXPIRED").contains(q.phase()))return false;
        var e=locks.get(q.plan().owner());if(e==null||!e.plan.equals(q.plan())||!host.durableReleased(q)||!host.durableReleased(q))return false;
        if("EXPIRED".equals(q.phase())&&e.phase!=Phase.RESERVED||"SETTLED".equals(q.phase())&&e.phase==Phase.RESERVED)return false;
        locks.remove(q.plan().owner());return true;
    }
    synchronized boolean anyFrozen(){return !locks.isEmpty();}
    synchronized void externalMutation(UUID owner){var e=locks.get(owner);if(e!=null&&e.phase==Phase.STARTED)e.phase=Phase.QUARANTINED;}
    public synchronized boolean frozen(UUID owner){return owner!=null&&locks.containsKey(owner);}
}
