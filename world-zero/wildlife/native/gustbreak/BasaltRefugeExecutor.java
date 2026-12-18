package origins.gustbreak;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import java.util.ArrayList;
import java.util.List;
import java.util.Objects;
import net.minecraft.class_7;
import net.minecraft.class_9;
import net.minecraft.class_11;
import net.minecraft.class_238;
import net.minecraft.class_1309;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import static origins.gustbreak.GustbreakBehavior.*;

/** One unregistered, explicitly armed, same-entity native refuge-step consumer. */
final class BasaltRefugeExecutor {
    enum Outcome { NONE, WARNING_CUE_ONLY, REQUESTED_NATIVE_REFUGE_STEP, CANCELLED_OWN_NAVIGATION }
    // 3x7 exact basalt slab with three blocks of native clear headroom per column.
    static final int X=2349, Y=167, NORTH=-841, SOUTH=-835, HOME=-836;
    private final GustbreakNativeBehavior authority;
    private final BasaltRefugePolicy policy;
    private Flight active;
    private record Flight(PokemonEntity entity,Lease lease,class_11 nativePath,int destination,long lastAllowed,long lastSeen) { }

    private BasaltRefugeExecutor(GustbreakNativeBehavior authority) {
        this.authority=authority;policy=new BasaltRefugePolicy(authority!=null);
    }
    static BasaltRefugeExecutor candidateOnly(boolean armed,GustbreakNativeBehavior.PrivateHost privateHost)
            throws ReflectiveOperationException {
        // No callback installed, no attempt or reflection if off.
        return new BasaltRefugeExecutor(armed?GustbreakNativeBehavior.candidateOnly(true,
                     Objects.requireNonNull(privateHost)):null);
    }

    private static boolean wildOriginal(PokemonEntity entity) {
        var p=entity.getPokemon();
        return entity.method_5805() && p.getCurrentHealth()>0 &&
            p.getOwnerUUID()==null && p.getOriginalTrainer()==null &&
            p.getOriginalTrainerType()==OriginalTrainerType.NONE && entity.getBattleId()==null &&
            !entity.isBattling() && entity.method_5968()==null &&
            p.getLevel()==8 && p.getSpecies().getResourceIdentifier().toString().equals("cobblemon:geodude");
    }
    private static boolean nativeThread(class_3218 world) {return world.method_8503().method_18854();}
    private static boolean corridor(class_3218 world) {
        // Check chunk presence for every column before querying any block.
        // No getChunk/createChunk or navigator pathfinding request.
        for(int x=X-1;x<=X+1;x++)for(int z=NORTH;z<=SOUTH;z++)
            if(!world.method_8398().method_12123(x>>4,z>>4))return false;
        for(int x=X-1;x<=X+1;x++)for(int z=NORTH;z<=SOUTH;z++) {
            var f=world.method_8320(new class_2338(x,Y-1,z)).method_26204();
            if(!"minecraft:basalt".equals(class_7923.field_41175.method_10221(f).toString()))return false;
            for(int y=Y;y<Y+3;y++)if(!world.method_8320(new class_2338(x,y,z)).method_26215())return false;
        }
        return true;
    }
    private static int row(PokemonEntity entity) {return (int)Math.floor(entity.method_23321());}
    private static boolean insideRefuge(PokemonEntity e) {
        var b=e.method_5829();
        return e.method_23317()>=X+.15 && e.method_23317()<=X+.85 &&
            Math.abs(e.method_23318()-Y)<=.12 && b.field_1323>=X-1 && b.field_1320<=X+2 &&
            b.field_1321>=NORTH && b.field_1324<=SOUTH+1 && row(e)>=NORTH && row(e)<=SOUTH;
    }
    private static boolean noPlayerNear(class_3218 world,int start,int end) {
        // Entire segment (including continuous between-node motion), not only its endpoint.
        double front=Math.min(start,end)+.1, back=Math.max(start,end)+.9;
        for(var p:world.method_18456())if(p.method_5805()) {
            double z=Math.max(front,Math.min(back,p.method_23321()));
            double dx=Math.max(0,Math.abs(p.method_23317()-(X+.5))-.4);
            double dy=p.method_23318()-Y, dz=p.method_23321()-z;
            if(!Double.isFinite(dx+dy+dz) || (Math.abs(dy)<3 && dx*dx+dz*dz<9))return false;
        }
        return true;
    }
    private static boolean noLivingEntityOnStep(class_3218 world,PokemonEntity original,int start,int end) {
        var volume=new class_238(X-.55,Y,Math.min(start,end)-.05,X+1.55,Y+2,Math.max(start,end)+1.05);
        return world.method_8333(original,volume,e->e instanceof class_1309 && e.method_5805()).isEmpty();
    }
    private static class_9 node(int z) {
        var v=new class_9(X,Y,z);
        v.field_41=class_7.field_12; // audited WALKABLE, never OPEN (OmniPath can take flight for OPEN)
        return v;
    }
    private Outcome releaseOwnPath(class_3218 world,PokemonEntity original) {
        var flight=active;
        if(flight==null || flight.entity()!=original || original.method_37908()!=world)return Outcome.NONE;
        active=null;
        // Stop only our still-equal Path on the same bound, unowned specimen.
        // A native battle/ownership/AI replacement belongs to its own authority.
        if(wildOriginal(original) && original.getNavigation().method_6345()==flight.nativePath()) {
            original.getNavigation().method_6340();
            return Outcome.CANCELLED_OWN_NAVIGATION;
        }
        return Outcome.NONE;
    }

    /**
     * Invoke on same-world host shutdown or an authenticated-seat revocation,
     * even when the original player object no longer exists. Exact lease
     * identity is mandatory; other seats cannot stop someone else's path.
     */
    Outcome revoke(class_3218 world,Lease lease) {
        if(authority==null || world==null || lease==null || !nativeThread(world) ||
                lease.instance()!=world)return Outcome.NONE;
        var previous=active;
        if(previous!=null && !BasaltRefugePolicy.same(lease,previous.lease()))return Outcome.NONE;
        if(!policy.revokeLease(lease) && previous==null)return Outcome.NONE;
        if(previous!=null) {
            try {return releaseOwnPath(world,previous.entity());}
            catch(RuntimeException | LinkageError cannotCancel){active=null;}
        }
        return Outcome.NONE;
    }

    /** Invoke at most once per server tick by the independently approved host; never a registration here. */
    Outcome tick(class_3218 world,class_3222 actor,PokemonEntity original) {
        if(authority==null||world==null||actor==null||original==null)return Outcome.NONE;
        boolean onServerThread=false;
        // Another actor/world/entity cannot cancel or service the occupied execution slot.
        var bound=active;
        try {
            onServerThread=nativeThread(world);
            if(!onServerThread)return Outcome.NONE;
            if(bound!=null && (bound.entity()!=original || bound.lease().instance()!=world ||
                    !bound.lease().actor().equals(actor.method_5667()))) {
                // A different caller may not mutate a bound path. Once that
                // same path is genuinely gone, drop only our private reference.
                if(bound.lease().instance()==world && (!bound.entity().method_5805() ||
                        bound.entity().getNavigation().method_6345()!=bound.nativePath()))active=null;
                return Outcome.NONE;
            }
            var snapshot=authority.snapshot(world,actor,original,true);
            if(snapshot==null || !BasaltRefugePolicy.eligible(snapshot.lease(),snapshot.read()) ||
                    !wildOriginal(original)) {
                policy.revoke();
                return releaseOwnPath(world,original);
            }
            var lease=snapshot.lease();var observation=snapshot.read();
            if(bound!=null && !BasaltRefugePolicy.same(lease,bound.lease())) {
                // Socket/credential/lease change is not an old continuation.
                policy.revoke();
                return releaseOwnPath(world,original);
            }
            boolean canUse=insideRefuge(original) && original.method_24828() && corridor(world);
            var nav=original.getNavigation();
            int z=row(original), next=z+Integer.compare(HOME,z);
            boolean ownValid=canUse && z!=HOME && noPlayerNear(world,z,next) && noLivingEntityOnStep(world,original,z,next);
            var intent=policy.read(lease,observation,snapshot.reverseVisible(),ownValid);
            if(bound!=null) {
                if(nav.method_6345()!=bound.nativePath() || nav.method_6357()) {
                    active=null;  // completed/replaced; never overwrite another goal.
                    return Outcome.NONE;
                }
                if(observation.tick()==bound.lastSeen())return Outcome.NONE;
                if(observation.tick()!=bound.lastSeen()+1 || observation.tick()>bound.lastAllowed()
                        || !canUse || nav.method_6355()!=null || !noPlayerNear(world,z,bound.destination())
                        || !noLivingEntityOnStep(world,original,z,bound.destination())) {
                    policy.revoke();
                    return releaseOwnPath(world,original);
                }
                active=new Flight(original,lease,bound.nativePath(),bound.destination(),bound.lastAllowed(),observation.tick());
                return Outcome.NONE;
            }
            if(intent==BasaltRefugePolicy.Action.WARN)return Outcome.WARNING_CUE_ONLY;
            if(intent!=BasaltRefugePolicy.Action.RETURN_STEP || !ownValid ||
                    !nav.method_6357() || nav.method_6345()!=null || nav.method_6355()!=null)return Outcome.NONE;
            // Two already checked cardinal nodes, one effective adjacent step.
            // No unbounded vanilla search, target pointer, location force or new chunk ticket.
            var path=new class_11(new ArrayList<>(List.of(node(z),node(next))),new class_2338(X,Y,next),true);
            active=new Flight(original,lease,path,next,Math.min(observation.tick()+12,lease.deadline()),observation.tick());
            boolean requested=nav.method_6334(path,.65);
            if(nav.method_6345()!=path){active=null;return Outcome.NONE;}
            if(!requested)return releaseOwnPath(world,original);
            return Outcome.REQUESTED_NATIVE_REFUGE_STEP;
        } catch(RuntimeException | LinkageError unavailable) {
            if(!onServerThread)return Outcome.NONE;
            policy.revoke();
            try {return releaseOwnPath(world,original);}
            catch(RuntimeException | LinkageError cannotCancel){active=null;return Outcome.NONE;}
        }
    }
}
