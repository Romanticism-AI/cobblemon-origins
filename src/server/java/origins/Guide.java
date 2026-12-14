package origins;

import java.util.*;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.BlockPos;
import static origins.OriginsServer.game;

/** One next action, calculated from current progress and live world registrations. */
final class Guide {
    static String next(ServerPlayerEntity player) {
        var world = player.getServerWorld();
        var state = RealmState.of(world.getServer());
        var h = state.hero(player.getUuid());
        var miner = h.miner();
        if (world != world.getServer().getOverworld()) return "Regresa al mundo principal para continuar";
        if (miner.durability()==0) return "Usa /origins pico para reparar tu herramienta";
        long now = world.getTime();
        Comparator<BlockPos> nearest = Comparator.comparingDouble(pos -> player.squaredDistanceTo(pos.toCenterPos()));
        if (h.level()>=2 && h.bond()==null) {
            var target = state.habitats.entrySet().stream().filter(e -> {
                var site = e.getValue();
                var f = game.bonds().encounter(site.realm(),site.species());
                return f.bindable() && game.bonds().cap(h.profile(), site.species())>0
                        && !state.reserve(player.getUuid()).contains(game.bonds().canonical(site.species()));
            }).min(Comparator.<Map.Entry<BlockPos,RealmState.Habitat>,Boolean>comparing(e -> e.getValue().readyAt()>now)
                    .thenComparing(Map.Entry::getKey,nearest));
            if (target.isEmpty() && !state.reserve(player.getUuid()).isEmpty()) return "Recupera un compañero con /origins reserva";
            if (target.isEmpty()) return "Falta un hábitat compatible en el mapa. Avisa al administrador";
            var site = target.get().getValue();
            return "Busca " + site.species() + " cerca de " + target.get().getKey().toShortString()
                    + ". Mano vacía para consultar, agáchate al interactuar para pactar" + delay(site.readyAt(),now);
        }
        String goal = "Extrae mineral para llegar al nivel 2";
        if (h.bond()!=null) {
            if (h.item()==null && miner.stock().total()>=2) return "Fabrica tu primera pieza con /origins forjar";
            if (h.item()!=null && !h.equipped()) return "Activa tu pieza con /origins equipar";
            if (h.item()!=null && !h.item().usable() && miner.stock().total()>=2)
                return "Repara tu pieza con /origins reparar";
            if (!h.learned() && h.bond().basisPoints()>=1000) return "Desbloquea la técnica con /origins aprender";
            if (h.learned() && h.bond().basisPoints()>=2500 && Talents.linkFree(h)>0 && h.bond().path().isEmpty())
                return "Elige una senda de "+h.bond().species()+" con /origins arbol";
            if (h.item()!=null && h.item().usable() && h.learned())
                return "Usa /origins tecnica" + delay(h.readyAt(), now) + ". " + evolution(h);
            goal = "Extrae mineral para mejorar el vínculo y mantener el equipo";
        }
        var node = state.veins.entrySet().stream().filter(e -> e.getValue().tier()<=miner.pick()
                && (e.getValue().owner()==null || player.getUuid().equals(e.getValue().owner())))
                .min(Comparator.<Map.Entry<BlockPos,Vein>,Boolean>comparing(e -> e.getValue().readyAt()>now)
                        .thenComparing(Map.Entry::getKey,nearest));
        if (node.isEmpty()) return goal + ". No hay vetas aptas libres. Busca una veta de cobre registrada";
        var vein = node.get().getValue();
        return goal + ". Da " + (vein.tier()+2-vein.hits()) + " golpes separados en "
                + node.get().getKey().toShortString() + delay(vein.readyAt(),now);
    }

    private static String delay(long tick, long now) {
        return tick <= now ? "" : " (disponible en " + ((tick-now+19)/20) + " s)";
    }
    private static String evolution(Adventure.Hero h) {
        int stage = game.gear().require(h.item().design()).stage()+1;
        if (stage>game.bonds().family(h.bond().family()).stages().size()) return "Pieza en su última etapa";
        return "Próxima mejora con /origins forjar al " + (stage-1)*25 + "% y " + 2*stage
                + " minerales Q" + stage + " o superiores";
    }
}
