package origins.partybond;

import java.lang.reflect.*;
import java.nio.file.Files;
import java.security.MessageDigest;
import java.util.*;
import net.fabricmc.api.ModInitializer;
import net.fabricmc.loader.api.FabricLoader;

/** Private, opt-in party ownership provider. No battle or reward authority; optional synchronous private practice dispatch only. */
public final class PidgeyPartyBond implements ModInitializer {
    static final String OPT = "origins.native.bond.private";
    static final String PIN = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";
    static final String OFF = "owbo.reset", REQUEST = "owbo.request", READY = "owbo.ready", TESTER = "owbo.tester";
    static final String PULSE = "owbo.tick";
    static final String ATTACK = "owbq.request", CAST = "owbq.native_cast";
    record Lead(UUID partyOwner, UUID pokemonOwner, UUID pokemon, String species) {}
    static final String ABRA_REQUEST = "owba.request", ABRA_TESTER = "owba.tester";
    record Session(Object player,Object channel) {
        boolean same(Session other) { return other!=null && player==other.player && channel==other.channel; }
    }
    record Lease(UUID pokemon,Session session) {}
    record Decision(Lease lease,boolean cast) {}
    private final Map<UUID,Lease> bound = new HashMap<>();
    private Object lastServer;
    private boolean failed;

    @Override public void onInitialize() {
        if (!"true".equals(System.getProperty(OPT))) return;
        try {
            var loader=FabricLoader.getInstance();
            if (!"intermediary".equals(loader.getMappingResolver().getCurrentRuntimeNamespace())) return;
            var paths=loader.getModContainer("cobblemon").orElseThrow().getOrigin().getPaths();
            if (paths.size()!=1 || !Files.isRegularFile(paths.getFirst())) return;
            var digest=MessageDigest.getInstance("SHA-256");
            try (var in=Files.newInputStream(paths.getFirst())) {
                byte[] buf=new byte[65536];
                for (int n;(n=in.read(buf))>0;) digest.update(buf,0,n);
            }
            if (!PIN.equals(HexFormat.of().formatHex(digest.digest()))) return;
            var events=Class.forName("net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents");
            var type=Class.forName(events.getName()+"$EndTick");
            Object callback=Proxy.newProxyInstance(type.getClassLoader(),new Class<?>[]{type},(self,m,args) -> {
                if (m.getDeclaringClass()==Object.class) return switch(m.getName()) {
                    case "toString" -> "OriginsPidgeyPartyBond";
                    case "hashCode" -> System.identityHashCode(self);
                    case "equals" -> self==args[0];
                    default -> null;
                };
                if (args!=null && args.length==1) tick(args[0]);
                return null;
            });
            Class.forName("net.fabricmc.fabric.api.event.Event").getMethod("register",Object.class)
                .invoke(events.getField("END_SERVER_TICK").get(null),callback);
        } catch (Exception | LinkageError ignored) { failed=true; }
    }

    static UUID binding(UUID player, UUID existing, boolean request, Lead observed) {
        if (ownedRoot(player,observed,"cobblemon:pidgey")==null) return null;
        if (existing==null) return request ? observed.pokemon() : null;
        return existing.equals(observed.pokemon()) ? existing : null;
    }

    private static UUID ownedRoot(UUID player,Lead observed,String exactSpecies) {
        return observed==null || player==null || !player.equals(observed.partyOwner()) ||
            !player.equals(observed.pokemonOwner()) || !exactSpecies.equals(observed.species()) ?
            null : observed.pokemon();
    }

    static UUID observeAbra(UUID player,Lead observed) {
        return ownedRoot(player,observed,"cobblemon:abra");
    }

    /** Production tick consumes the same state transition tested offline. No lease crosses a play connection. */
    static Decision advance(UUID player, Lease old, Session session, boolean reset,
                            boolean request, boolean attack, Lead observed) {
        if (reset || session==null || session.player()==null || session.channel()==null)
            return new Decision(null,false);
        Lease incumbent=old!=null && session.same(old.session()) ? old : null;
        UUID pokemon=binding(player,incumbent==null?null:incumbent.pokemon(),request,observed);
        return pokemon==null ? new Decision(null,false)
            : new Decision(new Lease(pokemon,session),attack && incumbent!=null);
    }

    static Object invoke(Object target, String method) throws ReflectiveOperationException {
        return target.getClass().getMethod(method).invoke(target);
    }

    static Lead lead(Object player) throws ReflectiveOperationException {
        var cobblemon=Class.forName("com.cobblemon.mod.common.Cobblemon");
        Object storage=invoke(cobblemon.getField("INSTANCE").get(null),"getStorage");
        Object party=storage.getClass().getMethod("getParty",Class.forName("net.minecraft.class_3222")).invoke(storage,player);
        Object poke=party.getClass().getMethod("get",int.class).invoke(party,0);
        if (poke==null) return null;
        return new Lead((UUID)invoke(party,"getPlayerUUID"),(UUID)invoke(poke,"getOwnerUUID"),(UUID)invoke(poke,"getUuid"),
                        invoke(invoke(poke,"getSpecies"),"getResourceIdentifier").toString());
    }

    static boolean authenticated(Object player) throws ReflectiveOperationException {
        return openPlayChannel(player)!=null;
    }

    static Object openPlayChannel(Object player) throws ReflectiveOperationException {
        var klass=Class.forName("net.minecraft.class_3222");
        Object mode=invoke(klass.getField("field_13974").get(player),"method_14257");
        if (!Integer.valueOf(2).equals(invoke(mode,"method_8379"))
            || !Boolean.TRUE.equals(invoke(player,"method_5805"))) return null;
        var field=Class.forName("net.minecraft.class_8609").getDeclaredField("field_45013");
        if (!field.trySetAccessible()) return null;
        Object channel=field.get(klass.getField("field_13987").get(player));
        return channel!=null && Boolean.FALSE.equals(invoke(channel,"method_10756"))
            && Boolean.TRUE.equals(invoke(channel,"method_10758")) ? channel : null;
    }

    private static void practice(Object server,Object player,UUID id) throws ReflectiveOperationException {
        // Constant function, synchronous on the validated dedicated thread. No general command insertion.
        var remove=player.getClass().getMethod("method_5738",String.class);
        var add=player.getClass().getMethod("method_5780",String.class);
        remove.invoke(player,CAST);
        try {
            add.invoke(player,CAST);
            Object manager=invoke(server,"method_3734");
            manager.getClass().getMethod("method_44252",Class.forName("net.minecraft.class_2168"),String.class)
                .invoke(manager,invoke(server,"method_3739"),
                    "execute as "+id+" at @s run function origins_pidgey_quick_practice:cast");
        } finally { remove.invoke(player,CAST); }
    }

    /** Separate private client status gate; does not change the Pidgey practice pilot. */
    private static boolean authenticatedAbraStatus(Object server,Object player,UUID playerId) throws ReflectiveOperationException {
        if (!Boolean.TRUE.equals(invoke(server,"method_3860"))
                || !Boolean.TRUE.equals(invoke(server,"method_43500"))
                || !Boolean.FALSE.equals(invoke(server,"method_3724"))
                || !"127.0.0.1".equals(invoke(server,"method_3819"))) return false;
        var channel=openPlayChannel(player);
        if (channel==null || !Boolean.TRUE.equals(invoke(channel,"method_10771"))
                || !(invoke(channel,"method_10755") instanceof java.net.InetSocketAddress peer)
                || peer.getAddress()==null || !peer.getAddress().isLoopbackAddress()) return false;
        var players=invoke(server,"method_3760");
        var profile=invoke(player,"method_7334");
        if (profile==null || !playerId.equals(invoke(profile,"getId"))
                || !Boolean.TRUE.equals(invoke(players,"method_14614"))) return false;
        var type=Class.forName("com.mojang.authlib.GameProfile");
        return Boolean.FALSE.equals(players.getClass().getMethod("method_14569",type).invoke(players,profile))
            && Boolean.TRUE.equals(players.getClass().getMethod("method_14587",type).invoke(players,profile));
    }

    private static void reportAbra(Object server,Object player,UUID id) throws ReflectiveOperationException {
        boolean owned=observeAbra(id,lead(player))!=null;
        String text=owned
            ? "Owned lead Abra confirmed for this session. Ownership alone does not unlock Rift Ring Blink; Psychic affinity and an eligible Rift Ring are not verified."
            : "Lead Abra ownership was not verified. Check your own lead party slot.";
        // Constant feedback only; no tag, attribute, ring, or permission is created.
        Object manager=invoke(server,"method_3734");
        manager.getClass().getMethod("method_44252",Class.forName("net.minecraft.class_2168"),String.class)
            .invoke(manager,invoke(server,"method_3739"),"tellraw "+id+" {\"text\":\""+text+"\"}");
    }

    private static void reportAbraIfTrusted(Object server,Object player,UUID playerId) {
        try {
            if (authenticatedAbraStatus(server,player,playerId)) reportAbra(server,player,playerId);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ignored) {
            // A missing optional Abra ABI must not disable the separate Pidgey practice.
        }
    }

    private void tick(Object server) {
        try {
            if (server!=lastServer) { bound.clear(); lastServer=server; }
            boolean enabled=!failed && Boolean.TRUE.equals(invoke(server,"method_18854"))
                && Class.forName("net.minecraft.class_3176").isInstance(server)
                && Boolean.TRUE.equals(invoke(server,"method_3828"));
            Set<UUID> online=new HashSet<>();
            for (Object p:(Iterable<?>)invoke(invoke(server,"method_3760"),"method_14571")) {
                UUID uid=(UUID)invoke(p,"method_5667");
                online.add(uid);
                Set<?> tags=(Set<?>)invoke(p,"method_5752");
                boolean observeAbra=tags.contains(ABRA_REQUEST) && tags.contains(ABRA_TESTER);
                boolean attack=tags.contains(ATTACK) && tags.contains("owbq.practice");
                boolean request=tags.contains(REQUEST), reset=tags.contains(OFF) || !enabled || !tags.contains(TESTER) || !tags.contains(PULSE);
                var remover=p.getClass().getMethod("method_5738",String.class);
                remover.invoke(p,REQUEST); remover.invoke(p,OFF); remover.invoke(p,READY); remover.invoke(p,PULSE);
                remover.invoke(p,ATTACK); remover.invoke(p,CAST);
                remover.invoke(p,ABRA_REQUEST);
                if (enabled && observeAbra) reportAbraIfTrusted(server,p,uid);
                if (reset) { bound.remove(uid); continue; }
                if (!request && !bound.containsKey(uid)) continue;
                Object play=openPlayChannel(p);
                Session session=play==null ? null : new Session(p,play);
                Decision result=advance(uid,bound.get(uid),session,false,request,attack,
                                        session==null?null:lead(p));
                if (result.lease()==null) { bound.remove(uid); continue; }
                bound.put(uid,result.lease());
                p.getClass().getMethod("method_5780",String.class).invoke(p,READY);
                if (result.cast()) practice(server,p,uid);
            }
            bound.keySet().retainAll(online);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
            failed=true; bound.clear();
            try {
                for (Object p:(Iterable<?>)invoke(invoke(server,"method_3760"),"method_14571"))
                    p.getClass().getMethod("method_5738",String.class).invoke(p,READY);
            } catch (ReflectiveOperationException | RuntimeException | LinkageError ignored) { }
        }
    }
}
