package origins.population.signed;

import java.io.IOException;
import java.nio.channels.FileChannel;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Set;
import java.util.UUID;
import java.util.concurrent.atomic.AtomicReference;

import static java.nio.file.StandardOpenOption.*;
import static origins.population.signed.SignedPopulationJournal.*;
import static origins.population.signed.SignedPopulationSite.ICEWASH_F008;

/** One proof-only consumed bound identity. No actor grant, inventory write or replacement of ordinary drops. */
public final class SignedPopulationBoundDefeat implements AutoCloseable {
    public static final String APPROVED_NATIVE_SPECIES="cobblemon:bergmite";
    private static final String CONSUMPTION="origins-split-ice-wash-f008-defeat-consumed.v1";
    public record Claim(UUID deployment,UUID retainedWorld,UUID entity,UUID pokemon,
                        UUID encounter,UUID participant,UUID battle,long boundSavedTick) {
        boolean valid(){
            return real(deployment)&&real(retainedWorld)&&!deployment.equals(retainedWorld)
                &&real(entity)&&real(pokemon)&&real(encounter)&&real(participant)&&real(battle)
                // Match the downstream signed entitlement reader before irreversibly creating
                // the consumed marker. Native entity and Pokémon IDs may be aliases; these
                // independent ledger identities, however, must never alias one another.
                &&!pokemon.equals(encounter)&&!pokemon.equals(participant)&&!pokemon.equals(battle)
                &&!encounter.equals(participant)&&!encounter.equals(battle)&&!participant.equals(battle)
                &&boundSavedTick>=0&&boundSavedTick<=Long.MAX_VALUE-64;
        }
        @Override public String toString(){return "[private signed defeat claim]";}
    }
    private enum State { RESERVED, ACTIVE, USED, CLOSED }
    private final AtomicReference<State> state=new AtomicReference<>(State.RESERVED);
    private final Claim exact;
    private final Path canonicalFence;
    private final String consumptionSerial;
    private final boolean laterMap,currentMap,nativeStartBound;
    private final SignedPopulationJournal site;
    private final SignedPopulationIdentityFence fleet;
    private final Thread worker=Thread.currentThread();

    private SignedPopulationBoundDefeat(Claim exact,Path fence,String consumptionSerial,
            SignedPopulationJournal site,SignedPopulationIdentityFence fleet,boolean laterMap,boolean currentMap,boolean nativeStartBound){
        this.exact=exact;canonicalFence=fence;this.consumptionSerial=consumptionSerial;this.site=site;this.fleet=fleet;this.laterMap=laterMap;this.currentMap=currentMap;this.nativeStartBound=nativeStartBound;
    }
    /** Call on the retained proof worker after separate approval. Failure never falls back to ordinary drop. */
    public static SignedPopulationBoundDefeat consumePrivate(Path siteFile,Claim exact,
            boolean privateProofRequested,boolean independentlyAttested)throws IOException{
        return consume(siteFile,exact,privateProofRequested,independentlyAttested,false,false,false);
    }
    public static SignedPopulationBoundDefeat consumeReviewedLaterMap(Path siteFile,Claim exact,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval)throws IOException{
        require(independentMapApproval,"independent composed map review required");
        return consume(siteFile,exact,requested,independentlyAttested,true,false,false);
    }
    public static SignedPopulationBoundDefeat consumeReviewedCurrentMap(Path siteFile,Claim exact,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        require(independentMapApproval&&independentSiteApproval,"independent current map and site review required");
        return consume(siteFile,exact,requested,independentlyAttested,false,true,false);
    }
    /** Real accepted stock native challenge handoff, never a caller-supplied Claim.
     * Call on the retained worker after the challenge's B/fleet holder releases.
     * No terminal victory or entitlement inferred from a start. */
    static SignedPopulationBoundDefeat consumeReviewedCurrentMapFromStart(Path siteFile,IcewashNaturalChallenge.Started start,
            boolean requested,boolean independentlyAttested,boolean independentMapApproval,boolean independentSiteApproval)throws IOException{
        require(independentMapApproval&&independentSiteApproval&&start!=null&&start.currentMap(),
            "exact current map and real native start review required");
        Claim claim=start.currentDefeatClaim();
        require(claim!=null,"current native start was not actually delivered");
        return consume(siteFile,claim,requested,independentlyAttested,false,true,true);
    }
    private static SignedPopulationBoundDefeat consume(Path siteFile,Claim exact,boolean privateProofRequested,
            boolean independentlyAttested,boolean laterMap,boolean currentMap,boolean nativeStartBound)throws IOException{
        require(privateProofRequested&&independentlyAttested&&exact!=null&&exact.valid(),"exact signed defeat review required");
        var path=location(siteFile);
        var key=new Key(exact.deployment(),exact.retainedWorld(),ICEWASH_F008,laterMap,false,currentMap);
        var scope=SignedPopulationIdentityFence.scope(path,key);
        var spent=path.resolveSibling(CONSUMPTION);
        require(!path.equals(spent),"not the signed population journal");
        SignedPopulationJournal j=null;
        SignedPopulationIdentityFence f=null;
        boolean keep=false;
        try{
            j=SignedPopulationJournal.open(path,key,true);
            f=SignedPopulationIdentityFence.open(scope);
            Original o=j.original();
            require(j.phase()==Phase.BOUND&&o!=null&&o.savedTick()==exact.boundSavedTick()
                &&o.entity().equals(exact.entity())&&o.pokemon().equals(exact.pokemon())&&f.matches(ICEWASH_F008,o),
                "signed defeat requires exact bound site and fleet original");
            j.validateRetained();f.stable();
            String body=(currentMap?"ORIGINS-SIGNED-DEFEAT-CONSUMED-V4 ":laterMap?"ORIGINS-SIGNED-DEFEAT-CONSUMED-V2 ":"ORIGINS-SIGNED-DEFEAT-CONSUMED-V1 ")+key.deployment()+" "+key.retainedWorld()
                    +" "+key.site().id+" "+exact.entity()+" "+exact.pokemon()+" "+exact.boundSavedTick()
                    +" "+exact.encounter()+" "+exact.participant()+" "+exact.battle();
            if(laterMap)body+=" "+SignedPopulationLateMap.ARCHIVE+" "+SignedPopulationLateMap.localPin(ICEWASH_F008);
            if(currentMap)body+=" "+SignedPopulationCurrentMap.ARCHIVE+" "+SignedPopulationCurrentMap.localPin(ICEWASH_F008);
            try(var file=FileChannel.open(spent,Set.of(CREATE_NEW,WRITE,NOFOLLOW),
                            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
                var parent=FileChannel.open(spent.getParent(),READ,NOFOLLOW)){
                write(file,body);
                parent.force(true);
            }
            j.validateRetained();f.stable();
            var out=new SignedPopulationBoundDefeat(exact,scope.canonicalFile(),consumptionSerial(body),j,f,laterMap,currentMap,nativeStartBound);
            keep=true;
            return out;
        }finally{
            if(!keep)try{if(f!=null)f.close();}finally{if(j!=null)j.close();}
        }
    }
    private static String consumptionSerial(String body)throws IOException{
        try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(sealedRow(body)));}
        catch(NoSuchAlgorithmException unavailable){throw new IOException("SHA-256 unavailable",unavailable);}
    }
    public String consumptionSerial(){return consumptionSerial;}
    public boolean laterMap(){return laterMap;}
    public boolean currentMap(){return currentMap;}
    public boolean nativeStartBound(){return nativeStartBound;}
    public String composedArchive(){return currentMap?SignedPopulationCurrentMap.ARCHIVE:laterMap?SignedPopulationLateMap.ARCHIVE:null;}
    public String composedLocalPin(){return currentMap?SignedPopulationCurrentMap.localPin(ICEWASH_F008):laterMap?SignedPopulationLateMap.localPin(ICEWASH_F008):null;}
    public Claim claim(){return exact;}
    public boolean scopeIs(UUID deployment,UUID world,Path canonical){
        return state.get()!=State.CLOSED&&exact.deployment().equals(deployment)
            &&exact.retainedWorld().equals(world)&&canonicalFence.equals(canonical);
    }
    public boolean armOnce(){return state.compareAndSet(State.RESERVED,State.ACTIVE);}
    public boolean matches(UUID entity,UUID pokemon,UUID encounter,UUID participant,UUID battle,String species){
        return state.get()==State.ACTIVE&&APPROVED_NATIVE_SPECIES.equals(species)
            &&exact.entity().equals(entity)&&exact.pokemon().equals(pokemon)&&exact.encounter().equals(encounter)
            &&exact.participant().equals(participant)&&exact.battle().equals(battle);
    }
    public boolean issueOnce(){return state.compareAndSet(State.ACTIVE,State.USED);}
    @Override public void close()throws IOException{
        if(worker!=Thread.currentThread())throw new IOException("close bound proof scope on its worker");
        state.set(State.CLOSED);
        try{fleet.close();}finally{site.close();}
    }
}
