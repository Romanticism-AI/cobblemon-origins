package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import net.minecraft.class_3218;
import net.minecraft.server.MinecraftServer;
import net.minecraft.class_3222;
import origins.equipment.EquippedProfileFence.Slot;
import origins.equipment.NativeEquippedBondProfile;

/** OFF F028 native armor join. Subject, session and profile must be the very same independently verified objects. */
final class NativeSwinubEquippedMark {
    private NativeSwinubEquippedMark(){}
    /** Equipped branch only. Never falls back to a default mark on an unknown or missing armor proof. */
    static SwinubScentMark candidateOnly(boolean enabled,MinecraftServer server,class_3218 world,class_3222 actor,
            RootBondPolicy roots,NativeEquippedBondProfile equipped,SwinubScentMark.Authority independentlyReadFrame,
            int reviewedCooldown,Path pinnedCatalog)throws IOException {
        if(!enabled)return SwinubScentMark.candidateOnly(false,null,null,null,null,0,null);
        if(server==null||world==null||actor==null||roots==null||equipped==null||independentlyReadFrame==null||!server.method_18854()
            ||world.method_8503()!=server||actor.method_37908()!=world)throw new IllegalArgumentException("missing private exact F028 actor");
        return SwinubScentMark.candidateOnly(true,roots,server,actor.method_5667(),(id,t)->
            shortScent(equipped,world,actor,t,independentlyReadFrame.current(id,t)),reviewedCooldown,pinnedCatalog);
    }
    static SwinubScentMark.Frame shortScent(NativeEquippedBondProfile scope,class_3218 w,class_3222 actor,int tick,SwinubScentMark.Frame base){
        if(scope==null||w==null||actor==null||base==null||base.root()==null||base.root().player()!=actor||base.root().world()!=w
           ||base.root().tick()!=tick||base.role()!=RootBondPolicy.PlayerClass.HUNTER)return null;
        var gear=scope.exact(w,actor,Slot.FEET,tick);
        if(gear==null||gear.tick()!=tick||gear.authenticatedSession()!=base.root().session()
           ||gear.loadedProfileRevision()!=base.profileRevision()||!actor.method_5667().equals(gear.durable().owner())
           ||gear.durable().earned().role()!=3)return null;
        var sight=NativeSwinubMarkSight.visible(w.method_8503(),w,actor,tick,base);
        if(sight==null)return null;
        var d=gear.durable();
        var worn=new SwinubScentMark.Feet(d.slot().item,d.instance(),d.generation(),d.owner(),gear.exactPhysicalSlot(),d.slot().grade);
        // Preserve independently witnessed controlled hostile geometry, affinity and companion authorization untouched.
        return new SwinubScentMark.Frame(base.root(),base.role(),base.affinity(),base.bondedPokemon(),base.activeBond(),base.profileRevision(),
            base.speciesAuthorized(),base.encounter(),base.target(),base.targetId(),sight.eye(),sight.contact(),sight.box(),
            base.controlledLivingHostile(),true,true,true,worn,true);
    }
}
