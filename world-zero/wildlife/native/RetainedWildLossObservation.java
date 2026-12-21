package origins.nativeproof;

import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.UUID;
import origins.population.signed.SignedPopulationCaptureExclusion;
import origins.population.signed.SignedPopulationDefeatEligibility;
import origins.population.signed.SignedPopulationDefeatEligibility.Scope;

/** Private read-only adapter. No entrypoint, registration, scheduler or award path. */
public final class RetainedWildLossObservation {
    private static final String PKG="com.cobblemon.mod.common.";
    private static final String PIN="77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";

    public record Reservation(UUID encounter, UUID specimen, UUID participant, UUID battle,
                              String world, String species) {}
    public record Loss(Reservation original, String outcome) {}
    public interface Host {
        boolean privateOnlineServerThread();
        long nativeTick();
        default Scope approvedDefeatScope(){return null;}
        /**
         * Require exact same loaded native wild entity (no chunk loading), active qualifying
         * original authenticated player, and a still-held exact unpaid durable reservation.
         * The world identifier includes the exact save and boot; never infer it from encounter ID.
         */
        Optional<Reservation> resolve(Object player, Object originalEntity, UUID specimen, UUID participant, UUID battle);
    }

    /** Opaque and restricted to its creating inspector and immediate next tick. */
    public final class Candidate {
        private final RetainedWildLossObservation inspector=RetainedWildLossObservation.this;
        private final Object player,entity,exactPokemon;
        private final UUID exactEntityId;
        private final Reservation reservation;
        private final long observedTick;
        private boolean attempted;
        private Candidate(Object player,Object entity,Object exactPokemon,UUID exactEntityId,
                          Reservation reservation,long observedTick) {
            this.player=player;this.entity=entity;this.exactPokemon=exactPokemon;this.exactEntityId=exactEntityId;
            this.reservation=reservation;this.observedTick=observedTick;
        }
    }

    private final Host host;
    private final Class<?> eventClass,battleClass,playerActor,wildActor,pokemonEntity;
    private final Method registryGet;
    private final NativeBattleEndIngress ingress;
    private final SignedPopulationCaptureExclusion exclusion;
    private final Scope scope;

    private RetainedWildLossObservation(Host host,ClassLoader loader,
            SignedPopulationCaptureExclusion exclusion)throws Exception {
        this.host=Objects.requireNonNull(host);
        if(!host.privateOnlineServerThread()) throw new IllegalStateException("private online host only");
        this.exclusion=exclusion;
        scope=host.approvedDefeatScope();
        if(exclusion==null||scope==null)throw new IllegalStateException("exact retained defeat proof required");
        var events=Class.forName(PKG+"api.events.CobblemonEvents",false,loader);
        Path jar=source(events);
        var hash=MessageDigest.getInstance("SHA-256");
        try(var input=Files.newInputStream(jar)) {
            byte[] block=new byte[65536];
            for(int n;(n=input.read(block))!=-1;)hash.update(block,0,n);
        }
        if(!PIN.equals(HexFormat.of().formatHex(hash.digest()))) throw new IllegalStateException("unreviewed native jar");
        eventClass=exact("api.events.battles.BattleEndedEvent",loader,jar);
        battleClass=exact("api.battles.model.PokemonBattle",loader,jar);
        ingress=new NativeBattleEndIngress(battleClass,exact("api.reactive.ObservableSubscription",loader,jar),
                exact("api.reactive.SimpleObservable",loader,jar));
        playerActor=exact("battles.actor.PlayerBattleActor",loader,jar);
        wildActor=exact("battles.actor.PokemonBattleActor",loader,jar);
        pokemonEntity=exact("entity.pokemon.PokemonEntity",loader,jar);
        registryGet=exact("battles.BattleRegistry",loader,jar).getMethod("getBattle",UUID.class);
    }

    public static RetainedWildLossObservation openPrivate(Host host, ClassLoader loader) throws Exception {
        return new RetainedWildLossObservation(host,loader,null);
    }
    public static RetainedWildLossObservation openPrivate(Host host,ClassLoader loader,
            SignedPopulationCaptureExclusion exclusion)throws Exception{
        return new RetainedWildLossObservation(host,loader,exclusion);
    }

    private static Path source(Class<?> cls) throws Exception {
        var code=cls.getProtectionDomain().getCodeSource();
        if(code==null)throw new IllegalStateException("unknown native source");
        Path jar=Path.of(code.getLocation().toURI()).toRealPath();
        if(!Files.isRegularFile(jar)) throw new IllegalStateException("expected a pinned jar");
        return jar;
    }
    private static Class<?> exact(String name,ClassLoader loader,Path jar) throws Exception {
        var cls=Class.forName(PKG+name,false,loader);
        if(!jar.equals(source(cls)))throw new IllegalStateException("mixed native source");
        return cls;
    }
    private static Object call(Object target,String member) throws ReflectiveOperationException {
        return target==null?null:target.getClass().getMethod(member).invoke(target);
    }
    private static UUID id(Object object,String member) throws ReflectiveOperationException {
        Object v=call(object,member);
        return v instanceof UUID u && (u.getLeastSignificantBits()!=0||u.getMostSignificantBits()!=0)?u:null;
    }
    private static boolean yes(Object object,String member) throws ReflectiveOperationException {
        return Boolean.TRUE.equals(call(object,member));
    }
    private static boolean no(Object object,String member) throws ReflectiveOperationException {
        return Boolean.FALSE.equals(call(object,member));
    }

    private String originalSpecies(Object entity,UUID specimen) throws ReflectiveOperationException {
        if(entity==null||entity.getClass()!=pokemonEntity||!no(entity,"isBattleClone")
                ||!yes(entity,"method_5805")||!no(entity,"method_31481"))return null;
        Object original=call(entity,"getPokemon");
        Object store=call(original,"getStoreCoordinates");
        if(!specimen.equals(id(original,"getUuid"))||call(original,"getOwnerUUID")!=null||store==null||call(store,"get")!=null
                ||!(call(original,"getCurrentHealth") instanceof Integer hp)||hp<=0
                ||!(call(original,"getOriginalTrainerType") instanceof Enum<?> trainer)||!trainer.name().equals("NONE"))return null;
        Object species=call(original,"getSpecies"), form=call(original,"getForm"), name=call(species,"getResourceIdentifier");
        if(name==null||form==null||!form.equals(call(species,"getStandardForm")))return null;
        return name.toString().matches("cobblemon:[a-z][a-z0-9_]{0,63}")?name.toString():null;
    }

    private boolean populationNonmatch(Object entity,UUID pokemon)throws ReflectiveOperationException{
        return SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(exclusion,scope,id(entity,"method_5667"),pokemon)
            &&scope.equals(host.approvedDefeatScope());
    }
    static boolean isEligibleDirection(String result, boolean wildWinner, boolean playerLoser,
                                       boolean exactEndedPvW, boolean wasInterrupted) {
        return "VICTORY".equals(result)&&wildWinner&&playerLoser&&exactEndedPvW&&!wasInterrupted;
    }

    /** Capture only from an actual subscribed host event while that same battle is still registered. */
    public Optional<Candidate> capture(Object event) {
        if(!host.privateOnlineServerThread()||event==null||event.getClass()!=eventClass||!ingress.nativeStack())return Optional.empty();
        try {
            Object result=call(event,"getResult"), battle=call(event,"getBattle");
            if(!(result instanceof Enum<?> reason)||battle==null||battle.getClass()!=battleClass
               ||!NativeBattleEndIngress.exactResult(reason,call(battle,"getEndResult"))
               ||!(call(battle,"getWinners") instanceof List<?> winners)||winners.size()!=1
               ||!(call(battle,"getLosers") instanceof List<?> losers)||losers.size()!=1)return Optional.empty();
            Object wild=winners.getFirst(), player=losers.getFirst();
            if(!isEligibleDirection(reason.name(),wild!=null&&wild.getClass()==wildActor,
                    player!=null&&player.getClass()==playerActor,yes(event,"isPvW")&&yes(battle,"isPvW")&&yes(battle,"getEnded"),
                    !(no(event,"getWasCapture")&&no(event,"getWasForfeit")&&no(event,"getWasFled")&&no(event,"getWasStopped"))))
                return Optional.empty();
            UUID battleId=id(battle,"getBattleId"), participant=id(player,"getUuid");
            Object playerEntity=call(player,"getEntity"), wildEntity=call(wild,"getEntity");
            Object original=call(call(wild,"getPokemon"),"getOriginalPokemon");
            UUID specimen=id(original,"getUuid"),entityId=id(wildEntity,"method_5667");
            if(battleId==null||participant==null||specimen==null||wildEntity==null||playerEntity==null
                    ||registryGet.invoke(null,battleId)!=battle||!participant.equals(id(playerEntity,"method_5667"))
                    ||entityId==null||!WildDropEndObserver.exactOriginal(original,call(wildEntity,"getPokemon"))
                    ||!populationNonmatch(wildEntity,specimen))
                return Optional.empty();
            Object entityBattle=call(wildEntity,"getBattleId");
            if(entityBattle!=null&&!battleId.equals(entityBattle))return Optional.empty();
            String species=originalSpecies(wildEntity,specimen);
            long tick=host.nativeTick();
            if(species==null||tick<0||tick==Long.MAX_VALUE)return Optional.empty();
            var candidate=host.resolve(playerEntity,wildEntity,specimen,participant,battleId)
                    .filter(r->r.encounter()!=null&&r.world()!=null&&!r.world().isBlank()
                            &&specimen.equals(r.specimen())&&participant.equals(r.participant())
                            &&battleId.equals(r.battle())&&species.equals(r.species()))
                    .map(r->new Candidate(playerEntity,wildEntity,original,entityId,r,tick));
            return populationNonmatch(wildEntity,specimen)&&entityId.equals(id(wildEntity,"method_5667"))
                &&registryGet.invoke(null,battleId)==battle&&yes(battle,"getEnded")
                &&NativeBattleEndIngress.exactResult(reason,call(battle,"getEndResult"))
                &&WildDropEndObserver.currentTerminalActors(battle,wild,player)
                &&species.equals(originalSpecies(wildEntity,specimen))
                &&WildDropEndObserver.exactOriginal(original,call(wildEntity,"getPokemon"))?candidate:Optional.empty();
        } catch(ReflectiveOperationException|RuntimeException incompatible) {
            return Optional.empty();
        }
    }

    private boolean exactLossOriginal(Candidate c)throws ReflectiveOperationException{
        return c.exactEntityId.equals(id(c.entity,"method_5667"))
            &&WildDropEndObserver.exactOriginal(c.exactPokemon,call(c.entity,"getPokemon"));
    }

    /** On the next server tick only. Does not load entities, publish events, or mutate the battle or player. */
    public Optional<Loss> confirm(Candidate candidate) {
        if(!host.privateOnlineServerThread()||candidate==null||candidate.inspector!=this||candidate.attempted
                ||host.nativeTick()!=candidate.observedTick+1)return Optional.empty();
        candidate.attempted=true; // one exact next-tick confirmation attempt, even if denied
        var r=candidate.reservation;
        try {
            if(!exactLossOriginal(candidate)||!populationNonmatch(candidate.entity,r.specimen())||registryGet.invoke(null,r.battle())!=null||!no(candidate.entity,"isBattling")
                    ||call(candidate.entity,"getBattleId")!=null||!r.species().equals(originalSpecies(candidate.entity,r.specimen()))
                    ||!r.participant().equals(id(candidate.player,"method_5667"))
                    ||host.resolve(candidate.player,candidate.entity,r.specimen(),r.participant(),r.battle()).filter(r::equals).isEmpty()
                    ||!populationNonmatch(candidate.entity,r.specimen())||!exactLossOriginal(candidate))
                return Optional.empty();
            return Optional.of(new Loss(r,"PLAYER_DEFEATED"));
        } catch(ReflectiveOperationException|RuntimeException incompatible) {
            return Optional.empty();
        }
    }
}
