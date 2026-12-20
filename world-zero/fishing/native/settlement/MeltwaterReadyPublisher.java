package origins.fishing;

import java.lang.reflect.Field;
import java.util.Objects;
import java.util.UUID;
import net.minecraft.class_1268;
import net.minecraft.class_1297;
import net.minecraft.class_1536;
import net.minecraft.class_1802;
import net.minecraft.class_1937;
import net.minecraft.class_3218;
import net.minecraft.class_3222;

/** Unregistered trusted candidate: native observation and immutable journal requests only. */
final class MeltwaterReadyPublisher implements FrostpineScopedSettlementCallback.ManagedHost {
    private final PrivateMeltwaterLeaseService service;
    private final class_3218 world;
    private final UUID deployment,actor;
    private final Field connection;
    private final PrivateSeat seat;
    private final boolean worldClock;
    private final MeltwaterReadyWindow window=new MeltwaterReadyWindow();
    private PrivateMeltwaterLeaseService.Frame burned;
    private boolean retired;
    private class_3222 departed;

    interface PrivateSeat {
        /** Server-owned reviewed build and active private admission incarnation. Must match this
         * authenticated owner/native world; revoked or exempt returns null. Not a player value. */
        UUID currentAdmission(class_3218 level,class_3222 player);
    }

    private MeltwaterReadyPublisher(PrivateMeltwaterLeaseService service,class_3218 world,
            UUID deployment,UUID actor,PrivateSeat seat,Field connection,boolean worldClock) {
        this.service=service; this.world=world; this.deployment=deployment; this.actor=actor;
        this.seat=seat; this.connection=connection; this.worldClock=worldClock;
    }
    static MeltwaterReadyPublisher candidateOnly(boolean enabled,PrivateMeltwaterLeaseService service,
        class_3218 world,UUID deployment,UUID actor,PrivateSeat seat) throws ReflectiveOperationException {
        if(!enabled) return null;
        return new MeltwaterReadyPublisher(Objects.requireNonNull(service),Objects.requireNonNull(world),
            Objects.requireNonNull(deployment),Objects.requireNonNull(actor),Objects.requireNonNull(seat),
            FabricFrostpineReel.exactConnectionField(),false);
    }
    /** Fresh V2 candidate only. No host invokes this factory or registers it. */
    static MeltwaterReadyPublisher worldClockCandidateOnly(boolean enabled,PrivateMeltwaterLeaseService service,
        class_3218 world,UUID deployment,UUID actor,PrivateSeat seat) throws ReflectiveOperationException {
        if(!enabled) return null;
        return new MeltwaterReadyPublisher(Objects.requireNonNull(service),Objects.requireNonNull(world),
            Objects.requireNonNull(deployment),Objects.requireNonNull(actor),Objects.requireNonNull(seat),
            FabricFrostpineReel.exactConnectionField(),true);
    }

    /** Invoke only from the isolated host at one end-of-world-tick for this exact world. */
    void endTick(class_3218 exact) {
        if(exact!=world||!isThread()||retired) return;
        try {
            var p=onlinePlayer();
            refresh(p,p==null?null:p.field_7513);
            window.tryRequest(frame -> service.request(frame));
        } catch(RuntimeException | LinkageError unavailable) { revoke(); }
    }
    /** Host should call on disconnect/retirement; tick and cutover independently recheck identity. */
    void disconnected(class_3222 player) {
        if(player!=null&&isThread()&&actor.equals(player.method_5667())) { departed=player; revoke(); }
    }
    void disarm() { if(isThread()) { retired=true; revoke(); } }
    private void revoke() {
        burned=null;
        try { window.revokeAt(tick()); }
        catch(RuntimeException | LinkageError unavailable) { window.revoke(); }
        finally { service.publish(null); }
    }

    @Override public boolean allows(class_3222 owner,class_3218 level,class_1536 hook) {
        if(level!=world||!isThread()||retired) return false;
        try {
            var admission=admitted(owner);
            if(admission==null||hook==null||hook.method_37908()!=world||hook.method_6947()!=owner) return false;
            if(burned!=null&&burned.tick()==tick()&&burned.admission().equals(admission)
                &&burned.owner()==owner&&burned.hook()==hook&&burned.bobber().equals(hook.method_5667())
                &&hook.method_31481()&&hook.method_35049()==class_1297.class_5529.field_26999&&owner.field_7513==null)
                return true; // post-discard verification, never another READY request
            return liveHook(owner,hook)&&FrostpineNativeBite.readyFromNative(owner,hook)>0;
        } catch(RuntimeException | LinkageError unavailable) { return false; }
    }
    @Override public boolean burnOnce(class_3222 owner,class_3218 level,class_1536 hook) {
        if(level!=world||!isThread()||retired) return false;
        // Real UseItemCallback may precede entity/end tick. Refresh memory from actual native
        // state before the CAS, but never queue a new request from the click itself.
        var frame=refresh(owner,hook);
        if(frame==null||!service.burnOnce(frame)) return false;
        burned=frame;
        return true;
    }
    @Override public F005ManagedHandoff.Reservation takeCommittedMeltwaterLease(class_3222 owner,class_3218 level,
            class_1536 hook,long tick) {
        if(level!=world||!isThread()||retired||tick!=tick()||!allows(owner,level,hook)||owner.field_7513!=null
            ||burned==null||burned.owner()!=owner||burned.hook()!=hook||burned.tick()!=tick) return null;
        return service.take(burned);
    }
    // Publisher never creates or issues anything. Only the optional separate provider may
    // consume the relay's synchronous offer in the scoped callback.
    @Override public void onMeltwaterAuthorization(class_3222 owner,class_3218 level,class_1536 hook,
            F005ManagedHandoff.Reservation reservation) {}

    private PrivateMeltwaterLeaseService.Frame refresh(class_3222 owner,class_1536 hook) {
        var admission=admitted(owner);
        if(admission==null||!liveHook(owner,hook)) { revoke(); return null; }
        var ready=FrostpineNativeBite.readyFromNative(owner,hook);
        if(ready<1) { revoke(); return null; }
        var physical=FrostpinePsyduckReadiness.candidateOnly(true,
            (p,w,h)->p==owner&&w==world&&h==hook&&admission.equals(admitted(p)));
        if(!PsyduckPlacementGate.Status.PREPARED_NOT_SETTLED.name().equals(physical.inspect(owner,world,hook))) {
            revoke();
            return null;
        }
        if(burned!=null&&burned.tick()!=tick()) burned=null;
        long worldTick=worldClock?world.method_8510():-1L;
        if(worldClock&&worldTick<0) { revoke(); return null; }
        var frame=window.sample(deployment,world,owner,hook,admission,actor,hook.method_5667(),tick(),ready,worldTick);
        service.publish(frame);
        return frame;
    }
    private boolean isThread() { return world.method_8503().method_18854(); }
    private long tick() { return world.method_8503().method_3780(); }
    private class_3222 onlinePlayer() { return world.method_8503().method_3760().method_14602(actor); }
    private UUID admitted(class_3222 p) {
        try {
            if(p==null||p==departed||p!=onlinePlayer()||!actor.equals(p.method_5667())||p.method_37908()!=world
                ||!class_1937.field_25179.equals(world.method_27983())||!p.method_24828()
                ||!FabricFrostpineReel.onAuthenticatedAdventure(connection,p,world)
                ||(!p.method_5998(class_1268.field_5808).method_31574(class_1802.field_8378)
                  &&!p.method_5998(class_1268.field_5810).method_31574(class_1802.field_8378))
                ||score(p,"owz_realm")!=1||score(p,"owpa_home")!=1||score(p,"owz_entry_safe")!=0
                ||score(p,"owzp_lv")<1||!bank(p)||!FrostpinePsyduckReadiness.geometry(world)) return null;
            int role=score(p,"owzp_class");
            return role>=1&&role<=5?seat.currentAdmission(world,p):null;
        } catch(IllegalAccessException | RuntimeException | LinkageError refused) { return null; }
    }
    private int score(class_3222 p,String objective) {
        var board=world.method_8503().method_3845();
        var obj=board.method_1170(objective);
        var value=obj==null?null:board.method_55430(p,obj);
        return value==null?-1:value.method_55397();
    }
    private boolean bank(class_3222 p) {
        int x=(int)Math.floor(p.method_23317()),y=(int)Math.floor(p.method_23318()),z=(int)Math.floor(p.method_23321());
        if(y!=105||!((x==-1289&&z==-441)||(x==-1287&&z==-440))) return false;
        return FrostpinePsyduckReadiness.is(FrostpinePsyduckReadiness.block(world,x,104,z),"minecraft:tuff")
            &&FrostpinePsyduckReadiness.is(FrostpinePsyduckReadiness.block(world,x,105,z),"minecraft:air")
            &&FrostpinePsyduckReadiness.is(FrostpinePsyduckReadiness.block(world,x,106,z),"minecraft:air")
            &&FrostpinePsyduckReadiness.is(FrostpinePsyduckReadiness.block(world,x,107,z),"minecraft:air");
    }
    private boolean liveHook(class_3222 p,class_1536 hook) {
        if(hook==null||p.field_7513!=hook||hook.method_37908()!=world||hook.method_31481()
            ||hook.method_6947()!=p||hook.method_26957()!=null||!hook.method_5799()) return false;
        var cell=new FrostpineReelGate.Cell((int)Math.floor(hook.method_23317()),(int)Math.floor(hook.method_23318()),
            (int)Math.floor(hook.method_23321()));
        return FrostpineReelGate.POOL.contains(cell);
    }
}
