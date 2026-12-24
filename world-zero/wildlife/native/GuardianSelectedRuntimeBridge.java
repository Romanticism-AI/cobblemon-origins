package origins.nativeproof;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.fabricmc.fabric.api.event.player.UseBlockCallback;
import net.fabricmc.fabric.api.entity.event.v1.ServerLivingEntityEvents;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;

/** Explicit native event-driven selected guardian pipeline.
 * Actual signed installed-world/room/ledger authority stays independently
 * provisioned. Hooks register only when candidate explicitly armed.
 * Native thread never performs terminal/return receipt file I/O. */
final class GuardianSelectedRuntimeBridge implements AutoCloseable {
    interface Host{
        default boolean deploymentCurrent(class_3218 world,long savedTick){return false;}
        /** Independently precommitted exact native due tick; never retry if missed. */
        default boolean insertionDue(GuardianSelectedSpawnHost.Prepared prepared,long savedTick){return false;}
        default GuardianSelectedBattleSession battle(GuardianSelectedSpawnHost.Bound bound,long savedTick){return null;}
        default GuardianSelectedCompletion completion(GuardianSelectedBattleSession.Terminal terminal,long savedTick){return null;}
        default void retired(String run){}
        default void heldFailure(GuardianSelectedSpawnHost.Bound bound,String reason){}
        default boolean retirementConfirmed(GuardianSelectedSpawnHost.Bound bound,long now){return false;}
        default void unreturned(GuardianSelectedBattleSession.Terminal terminal,long now){}
        default void completed(String run){}
    }
    private static final Map<MinecraftServer,GuardianSelectedRuntimeBridge> ACTIVE=new IdentityHashMap<>();
    private static boolean hooks,poisoned;
    private record Work(String run,GuardianSelectedBattleSession battle,GuardianSelectedCompletion completion,AtomicBoolean busy,CorrectedPartyDungeonCompositionUnit.RoomGeometry room){}
    private final class_3218 world;private final GuardianSelectedSpawnHost spawn;private final Host host;
    private final Map<String,GuardianSelectedSpawnHost.Prepared> prepared=new HashMap<>();private final Map<String,GuardianSelectedSpawnHost.Bound> bound=new HashMap<>();
    private final Map<String,Work> active=new HashMap<>();private final Map<String,GuardianSelectedSpawnHost.Bound> failed=new HashMap<>();private final Map<String,GuardianSelectedBattleSession.Terminal> terminalHeld=new HashMap<>();private final Set<String> consumed=new HashSet<>();
    private final ThreadPoolExecutor receipts=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(9),r->{var t=new Thread(r,"origins-selected-receipts");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
    private boolean closed;
    private GuardianSelectedRuntimeBridge(class_3218 w,GuardianSelectedSpawnHost s,Host h){world=w;spawn=s;host=h;}
    static synchronized GuardianSelectedRuntimeBridge arm(boolean explicit,class_3218 w,GuardianSelectedSpawnHost s,Host h){
        if(!explicit||w==null||s==null||h==null||!Stage33ReturnEventExporter.context(w)||!h.deploymentCurrent(w,w.method_8510())||ACTIVE.containsKey(w.method_8503())||poisoned)return null;
        try{
            if(!hooks){
                poisoned=true;
                ServerTickEvents.END_WORLD_TICK.register(actual->{var x=ACTIVE.get(actual.method_8503());if(x!=null&&x.world==actual)x.tick();});
                UseBlockCallback.EVENT.register((actor,level,hand,hit)->{if(level instanceof class_3218 actual){var x=ACTIVE.get(actual.method_8503());if(x!=null&&x.world==actual)x.use(actor,level,hand,hit);}return class_1269.field_5811;});
                ServerLifecycleEvents.SERVER_STOPPING.register(server->{var x=ACTIVE.get(server);if(x!=null)x.close();});
                ServerLivingEntityEvents.AFTER_DEATH.register((entity,source)->{if(entity instanceof class_3222 actor&&actor.method_37908() instanceof class_3218 actual){var x=ACTIVE.get(actual.method_8503());if(x!=null)x.interruptOriginal(actor,"loss");}});
                hooks=true;poisoned=false;
            }
            var x=new GuardianSelectedRuntimeBridge(w,s,h);ACTIVE.put(w.method_8503(),x);return x;
        }catch(RuntimeException|LinkageError declined){return null;}
    }
    /** Actual independently authorized native survey host invokes prepare.
     * Result only enters queue if exact original selected scope/cells accepted. */
    GuardianSelectedSpawnHost.Prepared prepare(Map<String,String> scope,byte[] permit,String tag,byte[] pair,byte[] solo,byte[] lower,byte[] geometry,List<class_3222> actors){
        if(closed||!world.method_8503().method_18854()||!host.deploymentCurrent(world,world.method_8510())||prepared.size()+bound.size()+active.size()+failed.size()+terminalHeld.size()>=9)return null;
        var p=spawn.prepare(scope,permit,tag,pair,solo,lower,geometry,actors);if(p==null)return null;
        String site=p.permit().site();if(consumed.contains(p.permit().run())||prepared.values().stream().anyMatch(x->x.permit().site().equals(site))||bound.values().stream().anyMatch(x->x.prepared().permit().site().equals(site))||active.values().stream().anyMatch(x->x.battle().bound().prepared().permit().site().equals(site))||failed.values().stream().anyMatch(x->x.prepared().permit().site().equals(site))||terminalHeld.values().stream().anyMatch(x->x.bound().prepared().permit().site().equals(site))||prepared.putIfAbsent(p.permit().run(),p)!=null){spawn.abandon(p);return null;}return p;
    }
    CorrectedPartyDungeonCompositionUnit.RoomGeometry originalRoom(class_3222 actor,int tick){
        if(closed||actor==null||!world.method_8503().method_18854()||world.method_8503().method_3780()!=tick||!host.deploymentCurrent(world,world.method_8510()))return null;
        CorrectedPartyDungeonCompositionUnit.RoomGeometry found=null;
        for(var w:active.values())if(w.completion()==null&&w.room()!=null&&w.battle().roomCurrent(actor,tick)&&w.room().actorInside(actor)){
            if(found!=null)return null;found=w.room();
        }
        return found;
    }
    private boolean seats(GuardianSelectedNativeScope.Permit p,UUID actor){return p.seats().stream().anyMatch(x->x.actor().equals(actor));}
    boolean holdsActor(UUID actor){return prepared.values().stream().anyMatch(p->seats(p.permit(),actor))||bound.values().stream().anyMatch(b->seats(b.prepared().permit(),actor))||active.values().stream().anyMatch(w->seats(w.battle().bound().prepared().permit(),actor))||failed.values().stream().anyMatch(b->seats(b.prepared().permit(),actor))||terminalHeld.values().stream().anyMatch(t->seats(t.bound().prepared().permit(),actor));}
    String originalRoomRun(CorrectedPartyDungeonCompositionUnit.RoomGeometry g){if(g==null)return null;for(var w:active.values())if(w.room()==g)return w.run();return null;}
    void interruptOriginal(class_3222 actor){interruptOriginal(actor,"disconnect");}
    private void interruptOriginal(class_3222 actor,String reason){if(closed||actor==null||!world.method_8503().method_18854())return;for(var w:List.copyOf(active.values()))if(w.completion()==null)w.battle().interruptOriginal(actor,reason);}
    private void use(class_1657 a,class_1937 level,class_1268 hand,class_3965 hit){
        if(closed||!world.method_8503().method_18854()||!host.deploymentCurrent(world,world.method_8510()))return;
        for(var w:List.copyOf(active.values()))if(w.completion()!=null)w.completion().use(a,level,hand,hit);
    }
    private void holdFailure(GuardianSelectedSpawnHost.Bound b,String reason){
        if(b==null)return;String run=b.prepared().permit().run();if(failed.putIfAbsent(run,b)==null)host.heldFailure(b,reason);
    }
    private void holdTerminal(GuardianSelectedBattleSession.Terminal t,long now){
        if(t==null)return;String run=t.bound().prepared().permit().run();
        if(terminalHeld.putIfAbsent(run,t)==null)host.unreturned(t,now);
    }
    private boolean absent(GuardianSelectedSpawnHost.Bound b){
        var originals=new ArrayList<GuardianSelectedIdleAbsence.Original>();for(int i=0;i<b.entities().size();i++){var id=b.prepared().identities().get(i);originals.add(new GuardianSelectedIdleAbsence.Original(b.entities().get(i),id.entity(),id.pokemon()));}
        return GuardianSelectedIdleAbsence.absent(world,GuardianSelectedIdleAbsence.identities(originals));
    }
    private void tick(){
        if(closed||!world.method_8503().method_18854())return;long now=world.method_8510();
        if(!host.deploymentCurrent(world,now)){close();return;}
        for(var q:List.copyOf(failed.entrySet())){var b=q.getValue();if(host.retirementConfirmed(b,now)&&absent(b)){spawn.forgetCompleted(b);failed.remove(q.getKey(),b);host.retired(q.getKey());}}
        for(var q:List.copyOf(terminalHeld.entrySet())){var t=q.getValue();var b=t.bound();if(host.retirementConfirmed(b,now)&&absent(b)){spawn.forgetCompleted(b);terminalHeld.remove(q.getKey(),t);host.retired(q.getKey());}}
        for(var q:List.copyOf(prepared.entrySet())){
            var p=q.getValue();if(now>=p.permit().expires()){prepared.remove(q.getKey(),p);consumed.add(q.getKey());spawn.abandon(p);host.retired(q.getKey());continue;}
            if(host.insertionDue(p,now)){
                prepared.remove(q.getKey(),p);consumed.add(q.getKey());var b=spawn.insert(p);if(b!=null)bound.put(q.getKey(),b);else {spawn.abandon(p);host.retired(q.getKey());}
            }
        }
        for(var q:List.copyOf(bound.entrySet())){
            var b=q.getValue();if(now>=b.prepared().permit().expires()){bound.remove(q.getKey(),b);holdFailure(b,"uncertain-cleanup");continue;}
            if(!spawn.structurallyReady(b))continue; // native first entity tick + durable bound; ground requested only at exact due callback
            var session=host.battle(b,now);if(session==null)continue;
            if(!session.belongs(b)){bound.remove(q.getKey(),b);holdFailure(b,"uncertain-cleanup");continue;}
            bound.remove(q.getKey(),b);if(session.dispatch()==GuardianSelectedBattleSession.Dispatch.STARTED)active.put(q.getKey(),new Work(q.getKey(),session,null,new AtomicBoolean(),CorrectedPartyDungeonCompositionUnit.RoomGeometry.create(b.prepared().selected())));else {session.abortUnsuccessful();holdFailure(b,"uncertain-cleanup");}
        }
        for(var q:List.copyOf(active.entrySet())){
            var w=q.getValue();
            if(w.completion()==null&&w.battle().failedOrExpired()){String reason=w.battle().interruptionReason();w.battle().abortUnsuccessful();active.remove(q.getKey(),w);holdFailure(w.battle().bound(),reason);continue;}
            if(w.completion()==null){
                var terminal=w.battle().publishedTerminal();
                if(terminal!=null){
                    var c=host.completion(terminal,now);if(c!=null&&c.belongs(terminal)){w=new Work(w.run(),w.battle(),c,w.busy(),w.room());active.put(q.getKey(),w);}
                    else if(now-terminal.tick()>1200){active.remove(q.getKey(),w);holdTerminal(terminal,now);continue;}
                }
                if(w.completion()==null&&w.battle().hasPendingTerminal())submit(w);
            }
            if(w.completion()!=null){
                w.completion().tick(world);if(w.completion().hasPending())submit(w);
                // Published is not durable completion. Retain the original
                // successful terminal until exact worker seat closure and
                // actual loaded alias absence, or a terminal-only abandon.
                if(w.completion().completePublished()||w.completion().expired(now)){
                    w.completion().close();active.remove(q.getKey(),w);var terminal=w.battle().publishedTerminal();if(terminal!=null)holdTerminal(terminal,now);else holdFailure(w.battle().bound(),"uncertain-cleanup");
                }
            }
        }
    }
    private void submit(Work work){
        if(!work.busy().compareAndSet(false,true))return;
        try{receipts.execute(()->{try{if(work.completion()==null)work.battle().publishPending();else work.completion().publishPending();}finally{work.busy().set(false);}});}
        catch(RejectedExecutionException held){work.busy().set(false);}
    }
    @Override public void close(){
        if(closed)return;if(!world.method_8503().method_18854())throw new IllegalStateException("native thread");
        closed=true;ACTIVE.remove(world.method_8503());for(var p:prepared.keySet())host.retired(p);for(var b:bound.keySet())host.retired(b);
        for(var a:active.values()){a.battle().abortUnsuccessful();if(a.completion()!=null)a.completion().close();host.retired(a.run());}
        prepared.clear();bound.clear();active.clear();failed.clear();terminalHeld.clear();receipts.shutdown();spawn.close();
    }

 boolean attached(){return !closed&&world.method_8503().method_18854()&&ACTIVE.get(world.method_8503())==this&&host.deploymentCurrent(world,world.method_8510());}
}
