package origins.nativeproof;

import java.io.InputStream;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.util.HexFormat;
import java.util.List;
import java.util.Objects;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.function.Consumer;
import origins.population.signed.SignedPopulationBoundDefeat;
import origins.population.signed.SignedPopulationCaptureExclusion;
import origins.population.signed.SignedPopulationDefeatEligibility;
import origins.population.signed.SignedPopulationDefeatEligibility.Scope;

/** Optional, pinned observer only. Nothing registers it or consumes its observations. */
public final class WildDropEndObserver {
    private static final String PREFIX = "com.cobblemon.mod.common.";
    private static final String JAR_SHA = "77c4866b2e4c38afb488ed09b62ffd2729ce291dc793fca9c055c087f0b03978";

    public record ManagedBinding(UUID encounter, UUID originalSpecimen, UUID exactParticipant,
                                 UUID exactBattle, String instance, String nativeSpecies) {}
    public record Observation(UUID encounter, UUID battle, UUID participant, UUID originalSpecimen,
                              String instance, String nativeSpecies) {}

    public static final class SignedObservation {
        private final String instance;
        private final SignedPopulationBoundDefeat.Claim consumedClaim;
        private final String consumedSerial,composedArchive,composedLocalPin;
        private final boolean laterMap,currentMap,commercialMap;
        private SignedObservation(Observation fields,SignedPopulationBoundDefeat bound){
            instance=fields.instance();consumedClaim=bound.claim();this.consumedSerial=bound.consumptionSerial();
            composedArchive=bound.composedArchive();composedLocalPin=bound.composedLocalPin();
            laterMap=bound.laterMap();currentMap=bound.currentMap();commercialMap=bound.commercialMap();
        }
        public String instance(){return instance;}
        public SignedPopulationBoundDefeat.Claim consumedClaim(){return consumedClaim;}
        public boolean laterMap(){return laterMap;}
        public boolean commercialMap(){return commercialMap;}
        public boolean currentMap(){return currentMap;}
        public String composedArchive(){return composedArchive;}
        public String composedLocalPin(){return composedLocalPin;}
        public String consumedSerial(){return consumedSerial;}
    }

    public interface Host {
        boolean privateSandbox();
        boolean serverThread();
        default Scope approvedDefeatScope(){return null;}
        /** Separate independent native PvW admission; negative by default, not inferred from site B. */
        default boolean approvedSignedDefeat(SignedPopulationBoundDefeat.Claim claim,Object exactNativePlayer,
                Object exactWildEntity,Object exactNativeBattle){return false;}
        default boolean approvedComposedMap(SignedPopulationBoundDefeat.Claim claim,String archive,String localPin){return false;}
        default boolean approvedCommercialMap(SignedPopulationBoundDefeat.Claim claim,String archive,String localPin){return false;}
        default boolean approvedCurrentMap(SignedPopulationBoundDefeat.Claim claim,String archive,String localPin){return false;}
        /** No payout or ordinary observer fallthrough; the production consumer is deliberately absent. */
        default void observedSigned(SignedObservation proof){}
        /**
         * Must check the passed native player and wild entities together against the same
         * live server instance; confirm the active exact reservation in durable storage
         * and admission of the live player. No callback registration is provided here.
         */
        Optional<ManagedBinding> current(Object nativePlayer, Object nativeWildEntity,
                                         UUID originalSpecimen, UUID participant, UUID battle);
        /** Observation only; not proof of delivery, authority to award, or an inventory write. */
        void observed(Observation exact);
    }

    private final Host host;
    private final Class<?> ended,battleClass,playerActor,wildActor,entityClass;
    private final Method registeredBattle;
    private final NativeBattleEndIngress ingress;
    private final SignedPopulationCaptureExclusion exclusion;
    private final Scope scope;
    private final SignedPopulationBoundDefeat bound;
    private boolean closed, inspecting;

    private WildDropEndObserver(Host host,ClassLoader loader,Path source,
            SignedPopulationCaptureExclusion exclusion,Scope scope,SignedPopulationBoundDefeat bound)throws Exception {
        this.bound=bound;
        this.exclusion=exclusion;
        this.scope=scope;
        this.host = host;
        ended = sameSource("api.events.battles.BattleEndedEvent",loader,source);
        playerActor = sameSource("battles.actor.PlayerBattleActor",loader,source);
        wildActor = sameSource("battles.actor.PokemonBattleActor",loader,source);
        battleClass=sameSource("api.battles.model.PokemonBattle",loader,source);
        ingress=new NativeBattleEndIngress(battleClass,sameSource("api.reactive.ObservableSubscription",loader,source),
                sameSource("api.reactive.SimpleObservable",loader,source));
        entityClass=sameSource("entity.pokemon.PokemonEntity",loader,source);
        registeredBattle=sameSource("battles.BattleRegistry",loader,source).getMethod("getBattle",UUID.class);
    }

    /** Existing controlled negative fixture: subscribes explicitly, but can never consult payout authority. */
    public static AutoCloseable openPrivate(Host host,ClassLoader loader)throws Exception {
        return open(host,loader,null,null,false);
    }

    public static AutoCloseable openPrivate(Host host,ClassLoader loader,
            SignedPopulationCaptureExclusion held)throws Exception{
        return open(host,loader,held,null,true);
    }

    public static AutoCloseable openSignedPrivate(Host host,ClassLoader loader,
            SignedPopulationBoundDefeat consumed)throws Exception{
        if(consumed==null)throw new IllegalStateException("consumed signed defeat proof is required");
        if(consumed.laterMap()||consumed.currentMap()||consumed.commercialMap())throw new IllegalStateException("composed map requires separate approval");
        return open(host,loader,null,consumed,true);
    }
    public static AutoCloseable openSignedLaterMapPrivate(Host host,ClassLoader loader,
            SignedPopulationBoundDefeat consumed)throws Exception{
        if(consumed==null||!consumed.laterMap()||consumed.commercialMap())throw new IllegalStateException("exact composed map proof required");
        return open(host,loader,null,consumed,true);
    }

    public static AutoCloseable openSignedCurrentMapPrivate(Host host,ClassLoader loader,
            SignedPopulationBoundDefeat consumed)throws Exception{
        if(consumed==null||!consumed.currentMap()||consumed.laterMap()||consumed.commercialMap()||!consumed.nativeStartBound())throw new IllegalStateException("exact current map proof required");
        return open(host,loader,null,consumed,true);
    }

    public static AutoCloseable openSignedCommercialMapPrivate(Host host,ClassLoader loader,
            SignedPopulationBoundDefeat consumed)throws Exception{
        if(consumed==null||!consumed.commercialMap()||consumed.laterMap()||consumed.currentMap()||!consumed.nativeStartBound())
            throw new IllegalStateException("exact commercial native-start proof required");
        return open(host,loader,null,consumed,true);
    }

    private static AutoCloseable open(Host host,ClassLoader loader,SignedPopulationCaptureExclusion held,
                                      SignedPopulationBoundDefeat bound,
                                      boolean proofRequested)throws Exception {
        Objects.requireNonNull(host);
        if (!host.privateSandbox() || !host.serverThread()) throw new IllegalStateException("private server only");
        Scope scope=proofRequested?host.approvedDefeatScope():null;
        if(proofRequested&&(scope==null||(held==null&&bound==null)))
            throw new IllegalStateException("exact retained defeat proof required");
        if(bound!=null&&(!bound.scopeIs(scope.deployment(),scope.world(),scope.canonicalIdentityFence())||!mapApproved(host,bound)))
            throw new IllegalStateException("wrong or spent signed defeat proof");
        var events = Class.forName(PREFIX+"api.events.CobblemonEvents",false,loader);
        Path jar = source(events);
        if (!Files.isRegularFile(jar)) throw new IllegalStateException("Cobblemon pin needs the actual loaded jar");
        byte[] digest;
        try (InputStream stream = Files.newInputStream(jar)) {
            MessageDigest hasher = MessageDigest.getInstance("SHA-256");
            byte[] buffer = new byte[65536];
            for (int length; (length=stream.read(buffer))!=-1;) hasher.update(buffer,0,length);
            digest = hasher.digest();
        }
        if (!JAR_SHA.equals(HexFormat.of().formatHex(digest))) throw new IllegalStateException("unreviewed Cobblemon");
        var observer=new WildDropEndObserver(host,loader,jar,held,scope,bound);
        Object signal = events.getField("BATTLE_ENDED").get(null);
        Method unsubscribe = signal.getClass().getMethod("unsubscribe",
            sameSource("api.reactive.ObservableSubscription",loader,jar));
        Method subscribe=signal.getClass().getMethod("subscribe",Consumer.class);
        // Resolve and authenticate the entire release before spending the one-shot
        // in-memory arm. A failed class/release/ABI preflight cannot consume it.
        if(!host.privateSandbox()||!host.serverThread()||(proofRequested&&!scope.equals(host.approvedDefeatScope()))
                ||bound!=null&&(!bound.scopeIs(scope.deployment(),scope.world(),scope.canonicalIdentityFence())||!mapApproved(host,bound)||!bound.armOnce()))
            throw new IllegalStateException("wrong or spent signed defeat proof");
        Object token = subscribe.invoke(signal,(Consumer<Object>)observer::finish);
        return () -> {
            if (!host.serverThread()) throw new IllegalStateException("close on server thread");
            if (!observer.closed) {
                observer.closed = true;
                unsubscribe.invoke(signal,token);
            }
        };
    }

    private static Path source(Class<?> type) throws Exception {
        var provenance = type.getProtectionDomain().getCodeSource();
        if (provenance == null) throw new IllegalStateException("unknown Cobblemon source");
        return Path.of(provenance.getLocation().toURI()).toRealPath();
    }

    private static Class<?> sameSource(String key, ClassLoader loader, Path jar) throws Exception {
        Class<?> cls = Class.forName(PREFIX+key,false,loader);
        if (!jar.equals(source(cls))) throw new IllegalStateException("inconsistent Cobblemon source");
        return cls;
    }

    private static Object call(Object o, String method) throws ReflectiveOperationException {
        return o == null ? null : o.getClass().getMethod(method).invoke(o);
    }

    private static boolean yes(Object o, String method) throws ReflectiveOperationException {
        return Boolean.TRUE.equals(call(o,method));
    }

    private static UUID uuid(Object o, String method) throws ReflectiveOperationException {
        Object v = call(o,method);
        return v instanceof UUID id && (id.getMostSignificantBits()!=0 || id.getLeastSignificantBits()!=0) ? id : null;
    }

    private void finish(Object event) {
        if(closed||inspecting||event==null||event.getClass()!=ended||!ingress.nativeStack())return;
        inspecting=true;
        try{
            Optional<Observation> snapshot;
            try{
                if(!host.privateSandbox()||!host.serverThread())return;
                snapshot=inspect(event);
                // An independent host can close/revoke during a synchronous native
                // callback. Never deliver a snapshot computed before that revocation.
                if(closed||snapshot.isEmpty()||!host.privateSandbox()||!host.serverThread()
                        ||scope==null||!scope.equals(host.approvedDefeatScope())
                        ||bound!=null&&!mapApproved(host,bound)||closed||!scope.equals(host.approvedDefeatScope())||closed)return;
            }catch(ReflectiveOperationException|RuntimeException incompatible){
                return;
            }
            // Preserve delivery failures to the actual host rather than silently
            // treating them as absent. No ordinary fallthrough or second issuance.
            if(bound==null)host.observed(snapshot.get());
            else if(bound.scopeIs(scope.deployment(),scope.world(),scope.canonicalIdentityFence())
                    &&!closed&&bound.issueOnce())
                host.observedSigned(new SignedObservation(snapshot.get(),bound));
        }finally{inspecting=false;}
    }

    private boolean populationNonmatch(UUID entity,UUID pokemon){
        return SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(exclusion,scope,entity,pokemon)
            &&scope.equals(host.approvedDefeatScope());
    }
    private static boolean mapApproved(Host host,SignedPopulationBoundDefeat bound){
        return (!bound.laterMap()||host.approvedComposedMap(bound.claim(),bound.composedArchive(),bound.composedLocalPin()))
            &&(!bound.currentMap()||bound.nativeStartBound()&&host.approvedCurrentMap(bound.claim(),bound.composedArchive(),bound.composedLocalPin()))
            &&(!bound.commercialMap()||bound.nativeStartBound()&&host.approvedCommercialMap(bound.claim(),bound.composedArchive(),bound.composedLocalPin()));
    }
    private boolean signedMatch(UUID entity,UUID pokemon,UUID participant,UUID battleId,String species,
            Object player,Object wild,Object battle,Object original){
        if(bound==null||scope==null)return false;
        var exact=bound.claim();
        return (!bound.commercialMap()||bound.commercialNativeBattleMatches(battle))
            &&bound.matches(entity,pokemon,exact.encounter(),participant,battleId,species)
            &&bound.scopeIs(scope.deployment(),scope.world(),scope.canonicalIdentityFence())
            &&scope.equals(host.approvedDefeatScope())&&mapApproved(host,bound)&&host.approvedSignedDefeat(exact,player,wild,battle)
            &&!closed&&scope.equals(host.approvedDefeatScope())&&mapApproved(host,bound)
            &&(!bound.commercialMap()||bound.commercialNativeBattleMatches(battle))
            &&bound.matches(entity,pokemon,exact.encounter(),participant,battleId,species)
            &&currentOriginal(wild,original,entity,pokemon)&&exactSignedSpecimen(original);
    }
    private boolean exactSignedSpecimen(Object original){
        try{return Boolean.TRUE.equals(call(original,"isUncatchable"))&&Integer.valueOf(6).equals(call(original,"getLevel"));}
        catch(ReflectiveOperationException incompatible){return false;}
    }
    static boolean sameTerminalActors(List<?> winners,List<?> losers,Object winner,Object loser){
        return winners!=null&&losers!=null&&winner!=null&&loser!=null&&winner!=loser&&winners.size()==1&&losers.size()==1
            &&winners.getFirst()==winner&&losers.getFirst()==loser;
    }
    static boolean currentTerminalActors(Object battle,Object winner,Object loser)throws ReflectiveOperationException{
        return call(battle,"getWinners") instanceof List<?> wins&&call(battle,"getLosers") instanceof List<?> losses
            &&sameTerminalActors(wins,losses,winner,loser);
    }
    private static boolean exactDefeated(Object battle,Object player,Object wild,Object defeated,Object original){
        try{return currentTerminalActors(battle,player,wild)&&call(wild,"getPokemon")==defeated
            &&call(defeated,"getOriginalPokemon")==original&&Integer.valueOf(0).equals(call(defeated,"getHealth"))
            &&call(defeated,"getFaintedAt")!=null;}
        catch(ReflectiveOperationException incompatible){return false;}
    }
    private boolean sameTerminalResult(Object battle,Object exact){
        try{return NativeBattleEndIngress.exactResult(exact,call(battle,"getEndResult"))&&yes(battle,"getEnded");}
        catch(ReflectiveOperationException incompatible){return false;}
    }
    private boolean registeredBattleStillExact(UUID id,Object battle){
        try{return registeredBattle.invoke(null,id)==battle;}
        catch(ReflectiveOperationException incompatible){return false;}
    }

    static boolean exactOriginal(Object battleOriginal,Object entityOriginal){
        return battleOriginal!=null&&battleOriginal==entityOriginal;
    }
    private boolean currentOriginal(Object entity,Object original,UUID entityId,UUID pokemonId) {
        try{
            Object store=call(original,"getStoreCoordinates");
            return exactOriginal(original,call(entity,"getPokemon"))&&entityId.equals(uuid(entity,"method_5667"))
                &&pokemonId.equals(uuid(original,"getUuid"))&&call(original,"getOwnerUUID")==null
                &&store!=null&&call(store,"get")==null;
        }catch(ReflectiveOperationException incompatible){return false;}
    }

    private Optional<Observation> inspect(Object event) throws ReflectiveOperationException {
        if (!yes(event,"isPvW") || !(call(event,"getResult") instanceof Enum<?> result)
                || !result.name().equals("VICTORY")
                || !Boolean.FALSE.equals(call(event,"getWasCapture"))
                || !Boolean.FALSE.equals(call(event,"getWasForfeit"))
                || !Boolean.FALSE.equals(call(event,"getWasFled"))
                || !Boolean.FALSE.equals(call(event,"getWasStopped"))) return Optional.empty();
        Object battle = call(event,"getBattle");
        UUID battleId = uuid(battle,"getBattleId");
        if (battleId==null||battle.getClass()!=battleClass||!NativeBattleEndIngress.exactResult(result,call(battle,"getEndResult"))||!yes(battle,"isPvW")||!yes(battle,"getEnded")
                ||registeredBattle.invoke(null,battleId)!=battle
                || !(call(battle,"getWinners") instanceof List<?> winners) || winners.size()!=1
                || !(call(battle,"getLosers") instanceof List<?> losers) || losers.size()!=1) return Optional.empty();
        Object player = winners.getFirst(), wild = losers.getFirst();
        if (player == null || wild == null || player.getClass()!=playerActor || wild.getClass()!=wildActor)
            return Optional.empty();
        UUID participant = uuid(player,"getUuid");
        Object playerEntity = call(player,"getEntity"), entity = call(wild,"getEntity");
        if (participant==null||!participant.equals(uuid(playerEntity,"method_5667"))||entity==null||entity.getClass()!=entityClass
                || !Boolean.FALSE.equals(call(entity,"isBattleClone"))) return Optional.empty();
        Object defeated = call(wild,"getPokemon"), original = call(defeated,"getOriginalPokemon");
        UUID specimen = uuid(original,"getUuid");
        UUID entityId=uuid(entity,"method_5667");
        if (entityId==null||specimen==null||!currentOriginal(entity,original,entityId,specimen)
                || !(call(original,"getOriginalTrainerType") instanceof Enum<?> trainer) || !trainer.name().equals("NONE")
                || !Integer.valueOf(0).equals(call(defeated,"getHealth"))
                || call(defeated,"getFaintedAt")==null) return Optional.empty();
        if (!(call(player,"getPokemonList") instanceof List<?> roster)) return Optional.empty();
        boolean faced = false;
        for (Object mon : roster) {
            if (call(mon,"getFacedOpponents") instanceof Set<?> opponents
                    && opponents.stream().anyMatch(opponent -> opponent == defeated)) faced = true;
        }
        Object species = call(original,"getSpecies"), form = call(original,"getForm");
        Object identifier = call(species,"getResourceIdentifier");
        if (!faced || identifier==null || form==null || !form.equals(call(species,"getStandardForm"))) return Optional.empty();
        String canonicalSpecies = identifier.toString();
        if (!canonicalSpecies.matches("cobblemon:[a-z][a-z0-9_]{0,63}")) return Optional.empty();
        if(bound==null){
            if(!populationNonmatch(entityId,specimen))return Optional.empty();
        }else if(!exactSignedSpecimen(original)
                ||!signedMatch(entityId,specimen,participant,battleId,canonicalSpecies,playerEntity,entity,battle,original))
            return Optional.empty();
        Optional<ManagedBinding> current = host.current(playerEntity,entity,specimen,participant,battleId);
        return current.filter(b -> b.encounter()!=null && b.instance()!=null && !b.instance().isBlank()
                && battleId.equals(b.exactBattle()) && participant.equals(b.exactParticipant())
                && specimen.equals(b.originalSpecimen()) && canonicalSpecies.equals(b.nativeSpecies()))
            .filter(b->bound==null?populationNonmatch(entityId,specimen)
                :b.encounter().equals(bound.claim().encounter())
                 &&signedMatch(entityId,specimen,participant,battleId,canonicalSpecies,playerEntity,entity,battle,original))
            .filter(b->currentOriginal(entity,original,entityId,specimen)&&registeredBattleStillExact(battleId,battle)
                &&sameTerminalResult(battle,result)&&exactDefeated(battle,player,wild,defeated,original))
            .map(b -> new Observation(b.encounter(),battleId,participant,specimen,b.instance(),canonicalSpecies));
    }
}
