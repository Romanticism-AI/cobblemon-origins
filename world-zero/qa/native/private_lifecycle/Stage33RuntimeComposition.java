package origins.qa.lifecycle;
import java.util.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.io.IOException;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.class_3222;
import net.minecraft.class_3176;

/** Source-only single composition boundary. Partial registration is inert, not a playable release.
 * An independently reviewed active runtime (not the OFF staged archive) must be supplied by a
 * later release and every required adapter must share the same original authority/owner fence. */
final class Stage33RuntimeComposition {
    static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
    static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
    static final String PACKSET="8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873";
    private static final String ACTIVE_RUNTIME=null; // no verified active composition yet
    enum Kind{ORIGIN,CHARACTER_PROFILE,PARTY_DUNGEON,POPULATION,COMBAT_BOND,EQUIPMENT,REWARDS,CAPTURE,PROFESSION_ECONOMY,PRESENTATION}
    record Scope(UUID deployment,UUID world,String stage,String geometry,String packset,String activeRuntime){
        boolean valid(){return deployment!=null&&world!=null&&!deployment.equals(new UUID(0,0))&&!world.equals(new UUID(0,0))&&!deployment.equals(world)&&STAGE.equals(stage)&&GEOMETRY.equals(geometry)&&PACKSET.equals(packset)&&activeRuntime!=null&&activeRuntime.matches("[0-9a-f]{64}")&&!Set.of(STAGE,GEOMETRY,PACKSET,"0".repeat(64)).contains(activeRuntime);}
    }
    record Prepared(Kind kind,Scope scope,String adapterSha,Object exclusiveOwnerFence,Object activationReceipt){
        boolean valid(Scope s,Object fence){return kind!=null&&scope!=null&&scope.equals(s)&&adapterSha!=null&&adapterSha.matches("[0-9a-f]{64}")&&!adapterSha.equals("0".repeat(64))&&exclusiveOwnerFence==fence&&fence!=null&&activationReceipt!=null;}
    }
    interface Unit{
        /** No callback registration, lease, side effect or native mutation allowed here. */
        Prepared prepare(MinecraftServer server,Scope scope,Object sharedOwnerFence);
        /** Register the unit's exact native callbacks with the same inactive token. Must not call a writer yet. */
        boolean attach(MinecraftServer server,Token inactive,Prepared exact);
        void join(MinecraftServer server,class_3222 player,Token exact);
        void leave(MinecraftServer server,class_3222 player,Token exact);
        void tick(MinecraftServer server,Token exact);
        void retire();
    }
    interface Operator{
        /** Independently signed exact active installed runtime and licensed authenticated private test, never OFF metadata. */
        boolean current(MinecraftServer server,Scope scope,Map<Kind,String> exactAdapters,Object commonOwnerFence);
        boolean authenticated(MinecraftServer server,class_3222 player,Scope exact);
    }
    static final class Fence{
        private final AtomicBoolean active=new AtomicBoolean(false),spent=new AtomicBoolean(false),retired=new AtomicBoolean(false);
        boolean active(){return active.get()&&!retired.get();}
        void retire(){retired.set(true);active.set(false);}
        boolean attach(List<Runnable> callbacks){
            if(callbacks==null||callbacks.isEmpty()||!spent.compareAndSet(false,true)||retired.get())return false;
            try{for(var r:callbacks){if(r==null||retired.get())throw new IllegalStateException("registration interrupted");r.run();}if(retired.get())return false;active.set(true);return active();}
            catch(RuntimeException|LinkageError failure){retire();return false;}
        }
    }
    static final class Token{
        private final Scope scope;private final MinecraftServer server;private final Fence fence;
        private Token(Scope s,MinecraftServer server,Fence f){scope=s;this.server=server;fence=f;}
        boolean current(MinecraftServer s,Scope exact){return s!=null&&s==server&&s.method_18854()&&scope.equals(exact)&&fence.active();}
        boolean active(){return fence.active();}
    }
    private static final AtomicBoolean BURNED=new AtomicBoolean(false);
    private final Scope scope;private final MinecraftServer server;private final Operator operator;private final Map<Kind,Unit> units;private final Map<Kind,String> hashes;private final Object commonFence;private final Fence fence;private final Token token;
    private Stage33RuntimeComposition(Scope scope,MinecraftServer server,Operator op,Map<Kind,Unit> units,Map<Kind,String> hashes,Object f,Fence gate){this.scope=scope;this.server=server;operator=op;this.units=Map.copyOf(units);this.hashes=Map.copyOf(hashes);commonFence=f;fence=gate;token=new Token(scope,server,gate);}
    static boolean exactPrepared(Scope scope,Object common,Map<Kind,Prepared> parts){return scope!=null&&scope.valid()&&common!=null&&parts!=null&&parts.keySet().equals(EnumSet.allOf(Kind.class))&&parts.entrySet().stream().allMatch(e->e.getValue()!=null&&e.getValue().kind()==e.getKey()&&e.getValue().valid(scope,common))&&parts.values().stream().map(Prepared::adapterSha).distinct().count()==Kind.values().length&&parts.values().stream().map(Prepared::activationReceipt).distinct().count()==Kind.values().length;}
    private boolean current(){try{if(!fence.active()||!server.method_18854()||!operator.current(server,scope,hashes,commonFence)){retire();return false;}return true;}catch(RuntimeException|LinkageError e){retire();return false;}}
    private void join(class_3222 player){if(!current())return;try{if(player==null||!operator.authenticated(server,player,scope))return;for(var k:Kind.values())units.get(k).join(server,player,token);}catch(RuntimeException|LinkageError failure){retire();}}
    private void leave(class_3222 player){if(!current())return;try{for(var k:Kind.values())units.get(k).leave(server,player,token);}catch(RuntimeException|LinkageError failure){retire();}}
    private void tick(){if(!current())return;try{for(var k:Kind.values())units.get(k).tick(server,token);}catch(RuntimeException|LinkageError failure){retire();}}
    void retire(){fence.retire();if(commonFence instanceof Stage33NativeOwnerFence f)Stage33OwnerFreezeHooks.retire(server,f);for(var u:units.values())try{u.retire();}catch(RuntimeException|LinkageError refused){/* every unit must be retired independently */}}
    static Stage33RuntimeComposition register(boolean requested,MinecraftServer server,Scope scope,Operator op,Map<Kind,Unit> units,Object sharedOwnerFence)throws IOException{
        if(!requested)return null;
        if(ACTIVE_RUNTIME==null||scope==null||!scope.valid()||!ACTIVE_RUNTIME.equals(scope.activeRuntime()))throw new IOException("no independently approved active Stage33 composition");
        if(!(server instanceof class_3176)||!server.method_18854()||server.method_3788()!=0||!server.method_3828()||!server.method_43500()||server.method_3724()||op==null||!(sharedOwnerFence instanceof Stage33NativeOwnerFence ownerFence)||!ownerFence.accepts(server,scope)||units==null||!units.keySet().equals(EnumSet.allOf(Kind.class)))throw new IOException("native private zero-client reviewed activation required");
        var parts=new EnumMap<Kind,Prepared>(Kind.class);for(var k:Kind.values())parts.put(k,Objects.requireNonNull(units.get(k)).prepare(server,scope,sharedOwnerFence));if(!exactPrepared(scope,sharedOwnerFence,parts))throw new IOException("missing exact native integration dependencies");
        var hashes=new EnumMap<Kind,String>(Kind.class);for(var k:Kind.values())hashes.put(k,parts.get(k).adapterSha());if(!op.current(server,scope,hashes,sharedOwnerFence)||!BURNED.compareAndSet(false,true))throw new IOException("independent scope not approved or previous attempt");
        var fence=new Fence();var composition=new Stage33RuntimeComposition(scope,server,op,units,hashes,sharedOwnerFence,fence);var registrations=new ArrayList<Runnable>();
        registrations.add(()->{if(!Stage33OwnerFreezeHooks.attach(server,scope,ownerFence))throw new IllegalStateException("exact shared owner guard missing");});
        for(var k:Kind.values())registrations.add(()->{if(!units.get(k).attach(server,composition.token,parts.get(k)))throw new IllegalStateException("unit attach refused "+k);});
        registrations.add(()->ServerPlayConnectionEvents.JOIN.register((handler,sender,nativeServer)->{if(nativeServer==server&&fence.active())composition.join(handler.method_32311());}));
        registrations.add(()->ServerPlayConnectionEvents.DISCONNECT.register((handler,nativeServer)->{if(nativeServer==server&&fence.active())composition.leave(handler.method_32311());}));
        registrations.add(()->ServerTickEvents.END_SERVER_TICK.register(nativeServer->{if(nativeServer==server&&fence.active())composition.tick();}));
        registrations.add(()->{if(!op.current(server,scope,hashes,sharedOwnerFence))throw new IllegalStateException("operator scope changed during installation");});
        if(!fence.attach(registrations)){composition.retire();throw new IOException("partial native registration kept inert; no retry");}return composition;
    }
}
