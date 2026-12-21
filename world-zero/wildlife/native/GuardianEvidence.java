package origins.nativeproof;

import java.lang.reflect.Method;
import java.lang.reflect.Field;
import java.time.Instant;
import java.time.Duration;
import java.util.*;
import java.util.function.Consumer;

/** Private reader for the pinned Fabric Cobblemon 1.8.4 ABI. Nothing self-registers. */
public final class GuardianEvidence {
    public record Binding(String encounterId, String world, UUID guardian, UUID pokemon,
                          Set<UUID> enrolled, Instant expires) {
        public Binding { Objects.requireNonNull(encounterId); Objects.requireNonNull(world);
                         Objects.requireNonNull(guardian); Objects.requireNonNull(pokemon);
                         Objects.requireNonNull(expires); enrolled = Set.copyOf(enrolled); }
    }
    public record Proof(String eventId, String encounterId, UUID actor, String phase, String source,
                        Instant observedAt, UUID guardianEntity, Set<UUID> participants) {
        public Proof { participants=Set.copyOf(participants); }
    }
    /** Objects originate only in the pinned native start callback. */
    public record NativeStart(UUID guardian, UUID pokemon, Object entity, Object world, Set<UUID> participants) {
        public NativeStart {
            Objects.requireNonNull(guardian); Objects.requireNonNull(pokemon);
            Objects.requireNonNull(entity); Objects.requireNonNull(world);
            participants=Set.copyOf(participants);
        }
        boolean matches(Object authoritativeEntity,Object authoritativeWorld) {
            return entity==authoritativeEntity && world==authoritativeWorld;
        }
    }
    public interface Authority {
        // The server-owned scheduler must return only the current bound run for these native IDs.
        Optional<Binding> lookup(UUID guardianEntity, UUID pokemon);
        // Includes online, same instance, world, party membership, and respawn protection.
        boolean eligible(Binding run, UUID player);
        default Optional<Binding> lookupAtStart(NativeStart start) { return Optional.empty(); }
        // Persist and deduplicate atomically before driving the scheduler; may reject stale bindings.
        void submit(Binding run, Proof proof);
        boolean serverThread();
        Instant now();
    }
    record PlayerSession(Object actor, Object nativePlayer, Object listener, Object connection, Object signedSession, Object world) {
        boolean same(PlayerSession now) {
            return now!=null && actor!=null && nativePlayer!=null && listener!=null && connection!=null && signedSession!=null && world!=null
                && actor==now.actor && nativePlayer==now.nativePlayer && listener==now.listener
                && connection==now.connection && signedSession==now.signedSession && world==now.world;
        }
    }
    record BattleIdentity(Object battle, Object wildActor, Object battlePokemon, Object originalPokemon) {
        boolean same(BattleIdentity now) {
            return now!=null && battle!=null && wildActor!=null && battlePokemon!=null && originalPokemon!=null
                && battle==now.battle && wildActor==now.wildActor && battlePokemon==now.battlePokemon
                && originalPokemon==now.originalPokemon;
        }
    }
    record Active(Binding run, Map<UUID,PlayerSession> players, BattleIdentity identity) {
        Active { players=Map.copyOf(players); }
    }
    static boolean registeredStart(Map<UUID,Active> active,UUID key,Object b,Object registered) {
        return valid(key) && b!=null && b==registered && !active.containsKey(key);
    }
    static Active takeTerminal(Map<UUID,Active> active,UUID key,Object exactBattle,Object registered) {
        var current=active.get(key);
        if(current==null||exactBattle==null||registered!=exactBattle||current.identity.battle()!=exactBattle)return null;
        active.remove(key); // an authentic terminal event consumes the handoff even on denial
        return current;
    }
    /** In-memory same-session outcome from the exact post-close callback, not a persisted grant. */
    static final class NativeVictoryObservation {
        private final Binding binding;
        private final Proof proof;
        private final UUID battle;
        private final long worldTick;
        private final Object world;
        private final Map<UUID,PlayerSession> seats;

        private NativeVictoryObservation(Binding binding,Proof proof,UUID battle,long worldTick,
                                         Object world,Map<UUID,PlayerSession> seats) {
            this.binding=binding;this.proof=proof;this.battle=battle;
            this.worldTick=worldTick;this.world=world;this.seats=Map.copyOf(seats);
        }
        Binding binding(){return binding;}
        Proof proof(){return proof;}
        UUID battle(){return battle;}
        long worldTick(){return worldTick;}
        Object world(){return world;}
        Map<UUID,PlayerSession> seats(){return seats;}
    }
    record Terminal(Active active,Proof proof,int faintedAt) {
        boolean unexpired(Instant now) {
            return !now.isBefore(proof.observedAt()) && active.run.expires.isAfter(now)
                && Duration.between(proof.observedAt(),now).compareTo(Duration.ofSeconds(2))<0;
        }
    }
    static boolean exactActors(Collection<?> actual,Collection<?> expected) {
        if (actual.size()!=expected.size() || actual.isEmpty()) return false;
        Set<Object> remaining=Collections.newSetFromMap(new IdentityHashMap<>());
        remaining.addAll(expected);
        if (remaining.size()!=expected.size() || remaining.contains(null)) return false;
        for (Object actor:actual) if (!remaining.remove(actor)) return false;
        return remaining.isEmpty();
    }
    static boolean exactSides(Active active,Collection<?> winners,Collection<?> losers) {
        return exactActors(winners,active.players.values().stream().map(PlayerSession::actor).toList())
            && exactActors(losers,List.of(active.identity.wildActor()));
    }
    private static final StackWalker FRAMES=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
    record CallSite(Class<?> owner,String method,String descriptor,int bci) {}
    enum Phase { START, END, VICTORY }
    record Publishers(Class<?> observable,Class<?> subscription,Class<?> emitter,Class<?> registry,
                       Class<?> nativeBattle,Class<?> winInstruction) {
        private static final String START="(Lcom/cobblemon/mod/common/battles/BattleFormat;Lcom/cobblemon/mod/common/battles/BattleSide;Lcom/cobblemon/mod/common/battles/BattleSide;Z)Lcom/cobblemon/mod/common/battles/BattleStartResult;";
        boolean direct(Phase phase,List<CallSite> frames){
            // The first adapter frame must lead directly to the matching real publisher;
            // a foreign nested emission cannot borrow an outer native battle frame.
            for(int i=0;i<frames.size();i++){
                var frame=frames.get(i);
                if(frame.owner()!=observable||!frame.method().equals("subscribe$lambda$0"))continue;
                return i+3<frames.size()
                    && frame.equals(new CallSite(observable,"subscribe$lambda$0","(Ljava/util/function/Consumer;Ljava/lang/Object;)Lkotlin/Unit;",2))
                    && frames.get(i+1).equals(new CallSite(subscription,"handle","(Ljava/lang/Object;)V",5))
                    && frames.get(i+2).equals(new CallSite(emitter,"emit","([Ljava/lang/Object;)V",112))
                    && frames.get(i+3).equals(switch(phase){
                         case START -> new CallSite(registry,"startBattle",START,261);
                         case END -> new CallSite(nativeBattle,"end","()V",2611);
                         case VICTORY -> new CallSite(winInstruction,"invoke$lambda$12",
                             "(Lcom/cobblemon/mod/common/api/battles/model/PokemonBattle;Ljava/util/List;Ljava/util/List;Z)Lkotlin/Unit;",57);
                       });
            }
            return false;
        }
        boolean current(Phase phase){
            return FRAMES.walk(s->direct(phase,s.limit(14).map(f->new CallSite(
                f.getDeclaringClass(),f.getMethodName(),f.getDescriptor(),f.getByteCodeIndex())).toList()));
        }
    }

    private final Map<UUID,Active> battle = new HashMap<>();
    private final Map<UUID,Terminal> terminal = new HashMap<>();
    private final Authority host;
    private final Consumer<NativeVictoryObservation> observer;
    private final Class<?> wildType, playerType, startEvent, endEvent, victoryEvent;
    private final Field playerListener, listenerConnection;
    private final Method registeredBattle;
    private final Object singlesFormat;
    private final Publishers publishers;
    private final List<Runnable> close = new ArrayList<>();

    private GuardianEvidence(Authority host, ClassLoader l,Consumer<NativeVictoryObservation> observer) throws ReflectiveOperationException {
        this.host = Objects.requireNonNull(host);this.observer=observer;
        wildType = Class.forName("com.cobblemon.mod.common.battles.actor.PokemonBattleActor", false, l);
        playerType = Class.forName("com.cobblemon.mod.common.battles.actor.PlayerBattleActor", false, l);
        startEvent=Class.forName("com.cobblemon.mod.common.api.events.battles.BattleStartedEvent$Post",false,l);
        endEvent=Class.forName("com.cobblemon.mod.common.api.events.battles.BattleEndedEvent",false,l);
        victoryEvent=Class.forName("com.cobblemon.mod.common.api.events.battles.BattleVictoryEvent",false,l);
        var registry=Class.forName("com.cobblemon.mod.common.battles.BattleRegistry",false,l);
        registeredBattle=registry.getMethod("getBattle",UUID.class);
        var format=Class.forName("com.cobblemon.mod.common.battles.BattleFormat",false,l);
        var companion=format.getField("Companion").get(null);
        singlesFormat=call(companion,"getGEN_9_SINGLES");
        publishers=new Publishers(
            Class.forName("com.cobblemon.mod.common.api.reactive.Observable",false,l),
            Class.forName("com.cobblemon.mod.common.api.reactive.ObservableSubscription",false,l),
            Class.forName("com.cobblemon.mod.common.api.reactive.SimpleObservable",false,l),registry,
            Class.forName("com.cobblemon.mod.common.api.battles.model.PokemonBattle",false,l),
            Class.forName("com.cobblemon.mod.common.battles.interpreter.instructions.WinInstruction",false,l));
        playerListener=Class.forName("net.minecraft.class_3222",false,l).getField("field_13987");
        listenerConnection=Class.forName("net.minecraft.class_8609",false,l).getDeclaredField("field_45013");
        if(!listenerConnection.trySetAccessible()) throw new IllegalAccessException("native session evidence unavailable");
    }
    // Pass the pinned Cobblemon classloader ONLY from an opt-in private server integration.
    public static AutoCloseable openPrivate(Authority host, ClassLoader l) throws ReflectiveOperationException {
        return subscribePrivate(new GuardianEvidence(host,l,null),l);
    }
    // No shipped entry point calls this. Future hosts must separately
    // authorize their exact guardian species, world/room, owner and lease.
    // Observation is exclusive of the legacy receipt submission path.
    static AutoCloseable openPrivateObservation(Authority host,ClassLoader l,
            Consumer<NativeVictoryObservation> observer) throws ReflectiveOperationException {
        return subscribePrivate(new GuardianEvidence(host,l,Objects.requireNonNull(observer)),l);
    }
    private static AutoCloseable subscribePrivate(GuardianEvidence r,ClassLoader l) throws ReflectiveOperationException {
        var events = Class.forName("com.cobblemon.mod.common.api.events.CobblemonEvents", true, l);
        try {
            r.subscribe(events, "BATTLE_STARTED_POST", r::start);
            r.subscribe(events, "BATTLE_ENDED", r::finish);
            r.subscribe(events, "BATTLE_VICTORY", r::victory);
        } catch (ReflectiveOperationException | RuntimeException e) { r.close(); throw e; }
        return r::close;
    }
    private void subscribe(Class<?> events, String name, Consumer<Object> consumer) throws ReflectiveOperationException {
        Object signal = events.getField(name).get(null);
        Method unsubscribe = signal.getClass().getMethod("unsubscribe", Class.forName(
            "com.cobblemon.mod.common.api.reactive.ObservableSubscription", false, events.getClassLoader()));
        Object token = signal.getClass().getMethod("subscribe", Consumer.class).invoke(signal, consumer);
        close.add(() -> { try { unsubscribe.invoke(signal, token); }
                          catch (ReflectiveOperationException e) { throw new IllegalStateException(e); } });
    }
    private boolean closed;
    private void close() {
        if(closed)return;closed=true;battle.clear();terminal.clear();
        for(var unsubscribe:List.copyOf(close))try{unsubscribe.run();}catch(RuntimeException|LinkageError ignored){}
        close.clear();
    }
    private static Object call(Object o, String method) throws ReflectiveOperationException {
        return o.getClass().getMethod(method).invoke(o);
    }
    private static UUID id(Object o, String method) throws ReflectiveOperationException { return (UUID) call(o, method); }
    private PlayerSession nativeSession(Object actor,UUID expected) throws ReflectiveOperationException {
        Object player=call(actor,"getEntity");
        if(!valid(expected) || player==null || !expected.equals(id(player,"method_5667"))) return null;
        Object listener=playerListener.get(player), world=call(player,"method_37908");
        if(listener==null || world==null || call(listener,"method_32311")!=player) return null;
        Object connection=listenerConnection.get(listener), signed=call(player,"method_45163");
        if(connection==null||signed==null||!Boolean.FALSE.equals(call(signed,"method_51466"))
            ||!valid(id(signed,"comp_1085")))return null;
        Object server=call(world,"method_8503");
        if(server==null||!onlineNonlocal(call(server,"method_3860"),call(server,"method_3828"),
                call(connection,"method_10758"),call(connection,"method_10756")))return null;
        Object manager=call(server,"method_3760");
        if(manager==null||manager.getClass().getMethod("method_14602",UUID.class).invoke(manager,expected)!=player)
            return null;
        return new PlayerSession(actor,player,listener,connection,signed,world);
    }
    static boolean soloFormat(Object expected,Object observed,Object actors,Object slots){
        return expected!=null&&expected.equals(observed)&&Integer.valueOf(1).equals(actors)&&Integer.valueOf(1).equals(slots);
    }
    static boolean onlineNonlocal(Object dedicated,Object online,Object open,Object local){
        return Boolean.TRUE.equals(dedicated)&&Boolean.TRUE.equals(online)&&Boolean.TRUE.equals(open)&&Boolean.FALSE.equals(local);
    }
    private static boolean valid(UUID id){return id!=null&&(id.getLeastSignificantBits()!=0||id.getMostSignificantBits()!=0);}
    private static boolean yes(Object o,String name) throws ReflectiveOperationException {
        return Boolean.TRUE.equals(call(o,name));
    }
    private void start(Object event) {
        if(closed || event==null || event.getClass()!=startEvent || !publishers.current(Phase.START) || !host.serverThread())return;
        try {
            Object b=call(event,"getBattle");
            var nativeFormat=call(b,"getFormat");var nativeType=call(nativeFormat,"getBattleType");
            if(!yes(b,"isPvW") || !Boolean.FALSE.equals(call(b,"getEnded"))
                ||!soloFormat(singlesFormat,nativeFormat,call(nativeType,"getActorsPerSide"),call(nativeType,"getSlotsPerActor")))return;
            UUID id = id(b, "getBattleId"), guardian = null, pokemon = null;
            // The exact pinned start callback is dispatched after insertion.
            // A repeated or foreign start object cannot preempt this specimen.
            if(!valid(id) || !registeredStart(battle,id,b,registeredBattle.invoke(null,id))) return;
            Object wild=null, wildEntity=null, wildWorld=null, battlePokemon=null, originalPokemon=null;
            var players = new HashMap<UUID,PlayerSession>();
            for (Object a : (Iterable<?>) call(b, "getActors")) {
                if (a.getClass() == playerType) {
                    UUID playerId=id(a,"getUuid");
                    PlayerSession session=nativeSession(a,playerId);
                    if(session==null || ((Collection<?>)call(a,"getPokemonList")).size()!=1 || players.putIfAbsent(playerId,session)!=null) return;
                } else if (a.getClass() == wildType && wild == null) {
                    Object bp = call(a, "getPokemon"), e = call(a, "getEntity");
                    if (e == null || !Boolean.TRUE.equals(call(e, "isUncatchable"))
                        || !Boolean.FALSE.equals(call(e, "isBattleClone"))) return;
                    Object original = call(bp,"getOriginalPokemon");
                    if (original==null || original!=call(e,"getPokemon") || call(original,"getOwnerUUID")!=null
                        || !Boolean.FALSE.equals(call(original,"isBattleClone")) || call(original,"getOriginalTrainer")!=null
                        || call(call(original,"getStoreCoordinates"),"get")!=null ||
                        !(call(original,"getOriginalTrainerType") instanceof Enum<?> trainer) || !"NONE".equals(trainer.name())) return;
                    guardian=id(e,"method_5667");
                    pokemon=id(original,"getUuid");
                    wildEntity=e;
                    wildWorld=call(e,"method_37908");
                    if(wildWorld==null||!valid(guardian)||!valid(pokemon)
                        ||wildWorld.getClass().getMethod("method_14190",UUID.class).invoke(wildWorld,guardian)!=e)return;
                    battlePokemon=bp;
                    originalPokemon=original;
                    wild=a;
                } else return;
            }
            if(wild==null || wildWorld==null || !valid(guardian) || !valid(pokemon) || players.size()!=1) return;
            for(var session:players.values()) if(session.world()!=wildWorld) return;
            Instant now = host.now();
            battle.values().removeIf(x -> !x.run.expires.isAfter(now));
            terminal.values().removeIf(x -> !x.unexpired(now));
            var observed=new NativeStart(guardian,pokemon,wildEntity,wildWorld,players.keySet());
            if (battle.size()+terminal.size() >= 128 || terminal.containsKey(id)
                || battle.values().stream().anyMatch(x -> x.run.guardian.equals(observed.guardian()))
                || terminal.values().stream().anyMatch(x -> x.active.run.guardian.equals(observed.guardian()))) return;
            Binding run=host.lookupAtStart(observed).orElse(null);
            if (run == null || !run.guardian.equals(guardian) || !run.pokemon.equals(pokemon)
                || !run.expires.isAfter(now) || !run.enrolled.containsAll(players.keySet())
                || players.keySet().stream().anyMatch(p -> !host.eligible(run,p))) return;
            battle.putIfAbsent(id,new Active(run,players,new BattleIdentity(b,wild,battlePokemon,originalPokemon)));
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ignored) { /* Incompatible ABI: no proof. */ }
    }
    // The native on-end handlers run between BATTLE_ENDED and
    // BATTLE_VICTORY. Keep the exact defeated opponent and faint marker
    // authoritative across that boundary, not just its actor/UUID.
    private static Integer defeated(Active match,Object wildActor) throws ReflectiveOperationException {
        Object mon=call(wildActor,"getPokemon");
        if(mon==null)return null;
        Object original=call(mon,"getOriginalPokemon");
        if(original==null||!match.identity.same(new BattleIdentity(match.identity.battle(),wildActor,mon,original))
                ||!match.run.pokemon.equals(id(original,"getUuid"))||call(original,"getOwnerUUID")!=null
                || !Boolean.FALSE.equals(call(original,"isBattleClone")) || call(original,"getOriginalTrainer")!=null
                || call(call(original,"getStoreCoordinates"),"get")!=null
                ||!(call(original,"getOriginalTrainerType") instanceof Enum<?> kind)||!"NONE".equals(kind.name())
                ||!Integer.valueOf(0).equals(call(mon,"getHealth")))return null;
        return call(mon,"getFaintedAt") instanceof Integer tick&&tick>=0?tick:null;
    }
    static boolean sameDefeat(Terminal t,Object wildActor) throws ReflectiveOperationException {
        return t!=null&&wildActor!=null&&Objects.equals(t.faintedAt,defeated(t.active,wildActor));
    }
    private void finish(Object event) {
        if(closed || event==null || event.getClass()!=endEvent || !publishers.current(Phase.END) || !host.serverThread())return;
        try {
            Object b=call(event,"getBattle");
            UUID id=id(b,"getBattleId");
            if(!valid(id) || !yes(b,"getEnded"))return;
            // The pinned terminal signal fires before registry close; absent/replaced entries confer no authority.
            Active match=takeTerminal(battle,id,b,registeredBattle.invoke(null,id));
            if(match==null)return;
            if(!(call(event,"getResult") instanceof Enum<?> result) || !"VICTORY".equals(result.name())
                || !yes(event,"isPvW") || !yes(b,"isPvW") || !yes(event,"getWasVictory")
                || !Boolean.FALSE.equals(call(event,"getWasCapture"))
                || !Boolean.FALSE.equals(call(event,"getWasForfeit"))
                || !Boolean.FALSE.equals(call(event,"getWasFled"))
                || !Boolean.FALSE.equals(call(event,"getWasStopped"))
                || call(event,"getForfeitedBy")!=null) return;
            Binding run = match.run;
            Instant now = host.now();
            if (!run.expires.isAfter(now) || !host.lookup(run.guardian,run.pokemon).filter(run::equals).isPresent()) return;
            List<?> losers = (List<?>) call(b,"getLosers");
            if(losers.size()!=1 || losers.getFirst().getClass()!=wildType) return;
            Object guardianPokemon=call(losers.getFirst(),"getPokemon");
            Object original=call(guardianPokemon,"getOriginalPokemon");
            if(!match.identity.same(new BattleIdentity(b,losers.getFirst(),guardianPokemon,original))
                || !run.pokemon.equals(id(original,"getUuid")) || call(original,"getOwnerUUID")!=null
                || !Boolean.FALSE.equals(call(original,"isBattleClone")) || call(original,"getOriginalTrainer")!=null
                || !(call(original,"getOriginalTrainerType") instanceof Enum<?> trainer) || !"NONE".equals(trainer.name())
                || call(call(original,"getStoreCoordinates"),"get")!=null) return;
            var winners = new HashSet<UUID>();
            var eligible = new HashSet<UUID>();
            for (Object a : (List<?>) call(b,"getWinners")) {
                if (a.getClass() != playerType) return;
                UUID player = id(a,"getUuid");
                var prior=match.players.get(player);
                if(!winners.add(player) || prior==null || !prior.same(nativeSession(a,player))
                    || !host.eligible(run,player)) return;
                for (Object p : (List<?>) call(a,"getPokemonList"))
                    if (((Set<?>)call(p,"getFacedOpponents")).stream().anyMatch(o->o==guardianPokemon)) eligible.add(player);
            }
            // Re-read the complete sides; a smaller or rewritten collection
            // cannot pass simply because all remaining actors still match.
            List<?> checkedWinners=List.copyOf((List<?>)call(b,"getWinners"));
            if (!exactSides(match,checkedWinners,(List<?>)call(b,"getLosers"))) return;
            for(Object a:checkedWinners){
                UUID player=id(a,"getUuid");
                var prior=match.players.get(player);
                if(prior==null || !prior.same(nativeSession(a,player))) return;
            }
            if (closed || registeredBattle.invoke(null,id)!=b) return;
            Integer faintedAt=defeated(match,losers.getFirst());
            if(faintedAt==null)return;
            Optional<Proof> proof=receipt(run,id,host.now(),match.players.keySet(),winners,eligible,true,true);
            // End is not itself a native showdown-win attestation. The
            // registered candidate is held only for the immediate native
            // instruction callback (which follows closeBattle in 1.8.4).
            proof.ifPresent(p -> terminal.putIfAbsent(id,new Terminal(match,p,faintedAt)));
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ignored) { /* Never synthesize missing data. */ }
    }
    private void victory(Object event) {
        if (closed || event==null || event.getClass()!=victoryEvent || !publishers.current(Phase.VICTORY) || !host.serverThread()) return;
        try {
            Object b=call(event,"getBattle");
            UUID id=id(b,"getBattleId");
            if (!valid(id)) return;
            var match=terminal.get(id);
            if (match==null || match.active.identity.battle()!=b || registeredBattle.invoke(null,id)!=null) return;
            // A callback for another object/too early cannot consume the
            // authentic candidate. The first exact post-close outcome can.
            terminal.remove(id);
            var run=match.active.run;
            List<?> outcomeLosers=List.copyOf((List<?>)call(event,"getLosers"));
            if (!match.unexpired(host.now()) || !yes(b,"getEnded") || !yes(b,"isPvW")
                || !Boolean.FALSE.equals(call(event,"getWasWildCapture"))
                || !host.lookup(run.guardian,run.pokemon).filter(run::equals).isPresent()
                || !exactSides(match.active,(List<?>)call(event,"getWinners"),outcomeLosers)
                || !exactSides(match.active,(List<?>)call(b,"getWinners"),(List<?>)call(b,"getLosers"))) return;
            for (var seat:match.active.players.entrySet()) {
                var frozen=seat.getValue();
                if (!frozen.same(nativeSession(frozen.actor(),seat.getKey())) || !host.eligible(run,seat.getKey())) return;
            }
            if(closed||registeredBattle.invoke(null,id)!=null||!match.unexpired(host.now())
                    ||!sameDefeat(match,outcomeLosers.getFirst()))return;
            if(observer==null){host.submit(run,match.proof);return;}
            // A lab/enrolled roster alone is not a winner set. Every exact
            // winner must have faced the original guardian and remain eligible.
            if(!match.proof.participants().equals(run.enrolled())
                    || !match.active.players.keySet().equals(run.enrolled()) || run.enrolled().size()>2)return;
            var seats=match.active.players;
            var world=seats.values().iterator().next().world();
            var entities=Collections.newSetFromMap(new IdentityHashMap<>());
            var listeners=Collections.newSetFromMap(new IdentityHashMap<>());
            var channels=Collections.newSetFromMap(new IdentityHashMap<>());
            for(var seat:seats.values()){
                if(seat.world()!=world||!entities.add(seat.nativePlayer())||!listeners.add(seat.listener())
                        ||!channels.add(seat.connection()))return;
            }
            // World game time survives process restarts. Never use a local
            // server tick, a wall clock, an exit stamp, or persisted UUIDs.
            if(!(call(world,"method_8510") instanceof Long tick)||tick<0)return;
            var evidence=new NativeVictoryObservation(run,match.proof,id,tick,world,seats);
            observer.accept(evidence);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ignored) { /* Deny unavailable native evidence. */ }
    }
    static Optional<Proof> receipt(Binding run, UUID id, Instant now, Set<UUID> start,
                                   Set<UUID> winners, Set<UUID> engaged, boolean exact, boolean fainted) {
        if (!exact || !fainted || !run.expires.isAfter(now) || !winners.equals(start)
            || engaged.isEmpty() || !winners.containsAll(engaged) || !run.enrolled.containsAll(winners)) return Optional.empty();
        UUID claimant = engaged.stream().min(Comparator.naturalOrder()).orElseThrow();
        return Optional.of(new Proof("cobblemon:" + id, run.encounterId, claimant, "guardian", "native-victory",
            now, run.guardian, Set.copyOf(engaged)));
    }
}
