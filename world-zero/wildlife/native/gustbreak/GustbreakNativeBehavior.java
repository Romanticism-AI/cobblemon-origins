package origins.gustbreak;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import com.cobblemon.mod.common.pokemon.OriginalTrainerType;
import java.lang.reflect.Field;
import java.util.Objects;
import net.minecraft.class_1937;
import net.minecraft.class_2535;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8609;

/** Unregistered typed read-only adapter against pinned Minecraft/Cobblemon. */
final class GustbreakNativeBehavior {
    interface PrivateHost {
        /**
         * Supplies an exact authenticated participant, matching issued Stage I Zapdos seat,
         * post-arrival Adventure scope, original specimen/site lease and verified native terrain
         * receipt from the live private instance. Never derives authority from tags or packets.
         */
        GustbreakBehavior.Lease current(class_3218 world,class_3222 player,PokemonEntity original);
        /** Revalidates the exact loaded nine native support/clearance columns, no chunk tickets. */
        boolean exactLoadedUnoccupiedBed(class_3218 world,GustbreakBehavior.Site site,PokemonEntity original);
    }

    record Snapshot(GustbreakBehavior.Lease lease,GustbreakBehavior.Read read,boolean reverseVisible) { }

    private final GustbreakBehavior policy;
    private final PrivateHost host;
    private final Field connection;
    private GustbreakNativeBehavior(boolean armed,PrivateHost host,Field connection) {
        policy=new GustbreakBehavior(armed);this.host=host;this.connection=connection;
    }
    static GustbreakNativeBehavior candidateOnly(boolean armed,PrivateHost host) throws ReflectiveOperationException {
        if(!armed) return new GustbreakNativeBehavior(false,null,null);
        Objects.requireNonNull(host);
        var connection=class_8609.class.getDeclaredField("field_45013");
        if(connection.getType()!=class_2535.class || !connection.trySetAccessible())
            throw new IllegalStateException("Exact native play channel unavailable");
        return new GustbreakNativeBehavior(true,host,connection);
    }
    private static double length(double x,double y,double z) { return Math.sqrt(x*x+y*y+z*z); }
    GustbreakBehavior.Intent observe(class_3218 world,class_3222 player,PokemonEntity original) {
        var state=snapshot(world,player,original,false);
        return state==null?null:policy.read(state.lease(),state.read());
    }
    Snapshot snapshot(class_3218 world,class_3222 player,PokemonEntity original,boolean auditReverseSight) {
        if(host==null || world==null || player==null || original==null) return null;
        try {
            var server=world.method_8503();
            if(!server.method_18854() || !server.method_3828() || !server.method_3860()
                    || !world.method_27983().equals(class_1937.field_25179)
                    || player.method_37908()!=world || original.method_37908()!=world
                    || player.field_13974.method_14257().method_8379()!=2) return null;
            var channel=(class_2535)connection.get(player.field_13987);
            if(channel==null || channel.method_10756() || !channel.method_10758()) return null;
            var lease=host.current(world,player,original);
            if(lease==null || lease.instance()!=world || lease.site()==null
                    || !player.method_5667().equals(lease.actor()) || !original.method_5667().equals(lease.specimen())) return null;
            var p=original.getPokemon();var site=lease.site();
            if(!site.species.equals(p.getSpecies().getResourceIdentifier().toString()) || p.getLevel()!=site.level) return null;
            double px=player.method_23317(),py=player.method_23318(),pz=player.method_23321();
            double ex=original.method_23317(),ey=original.method_23318(),ez=original.method_23321();
            return new Snapshot(lease,new GustbreakBehavior.Read(server.method_3780(),true,player.method_5805(),
                original.method_5805() && p.getCurrentHealth()>0,p.getOwnerUUID()!=null
                || p.getOriginalTrainer()!=null || p.getOriginalTrainerType()!=OriginalTrainerType.NONE,
                original.getBattleId()!=null || original.isBattling(),player.method_6057(original),
                host.exactLoadedUnoccupiedBed(world,site,original),length(px-ex,py-ey,pz-ez),
                length(px-site.x,py-site.y,pz-site.z),length(ex-site.x,ey-site.y,ez-site.z)),auditReverseSight && original.method_6057(player));
        } catch(ReflectiveOperationException | RuntimeException | LinkageError unavailable) {return null;}
    }
}
