package origins.qa.lifecycle;

import java.io.IOException;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.nio.file.Path;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.HexFormat;
import java.util.Set;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.networking.v1.ServerPlayConnectionEvents;
import net.minecraft.class_2535;
import net.minecraft.class_3176;
import net.minecraft.class_3244;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_8609;
import net.minecraft.server.MinecraftServer;

/** Typed unregistered callback pair. Not a mod entry point. */
final class FabricPrivateLifecycle {
    private static final String HOSTED="865e134ae41bb38956b0c450110a9efe687b150a314ac51c755fcec0c727f2f6";
    private static final String LEVEL="ORIGINS-Private-Rehearsal";
    record Callbacks(ServerPlayConnectionEvents.Join join,ServerPlayConnectionEvents.Disconnect disconnect,
                     FabricArrivalClassSnapshot.Admission profileAdmission) {}
    record CombatCallbacks(Callbacks lifecycle,CombatLifecycleEvidence evidence) {}
    private final CombatLifecycleEvidence.Observer combatObserver;
    private final CurrentCombatCallbackFence combatFence=new CurrentCombatCallbackFence();
    static final class CurrentProof implements CombatLifecycleEvidence {
        private final FabricPrivateLifecycle owner;
        private CurrentProof(FabricPrivateLifecycle owner){this.owner=owner;}
        public boolean isCurrentFactory(){return owner.combatObserver!=null;}
        public String geometry(){return owner.geometry;}
        public String archive(){
            if(LateCommercialRehearsalAdmission.LEVEL.equals(owner.levelName))return LateCommercialRehearsalAdmission.ARCHIVE;
            if(LateWorkshopRehearsalAdmission.LEVEL.equals(owner.levelName))return LateWorkshopRehearsalAdmission.ARCHIVE;
            if(RegionalStagedRehearsalAdmission.LEVEL.equals(owner.levelName))return RegionalStagedRehearsalAdmission.ARCHIVE;
            return "";
        }
        public boolean boundTo(MinecraftServer s){return isCurrentFactory()&&s!=null&&s==owner.instance;}
        public boolean verifyJoin(MinecraftServer server,class_3244 handler,Object witness,int tick){
            var a=owner.combatFence.current();
            return owner.callbackExact(true,server,handler,witness,tick)&&a!=null&&a.actor() instanceof class_3222 actor
                &&actor.method_37908() instanceof class_3218 world&&owner.profileAdmission(server,world,actor,handler,tick)!=null;
        }
        public boolean verifyDisconnect(MinecraftServer server,class_3244 handler,Object witness,int tick){
            return owner.callbackExact(false,server,handler,witness,tick);
        }
        public boolean current(MinecraftServer server,class_3218 world,class_3222 actor,class_3244 handler,int tick){
            return owner.combatObserver!=null&&owner.profileAdmission(server,world,actor,handler,tick)!=null;
        }
    }
    static final class OffProof implements CombatLifecycleEvidence {
        private OffProof(){}
        public boolean isCurrentFactory(){return false;}
        public String geometry(){return "";}
        public boolean boundTo(MinecraftServer s){return false;}
        public boolean verifyJoin(MinecraftServer s,class_3244 h,Object w,int t){return false;}
        public boolean verifyDisconnect(MinecraftServer s,class_3244 h,Object w,int t){return false;}
        public boolean current(MinecraftServer s,class_3218 w,class_3222 p,class_3244 h,int t){return false;}
    }
    private final CombatLifecycleEvidence combatEvidence=new CurrentProof(this);
    private final MinecraftServer instance;
    private final Field playChannel;
    private final PrivateLifecycle state;
    private final Set<UUID> namedPrivateRoster;
    private final BooleanSupplier currentCustody;
    private final String levelName,geometry;

    private FabricPrivateLifecycle(MinecraftServer instance,Field playChannel,PrivateLifecycle state,Set<UUID> roster,BooleanSupplier currentCustody,CombatLifecycleEvidence.Observer combatObserver,String levelName,String geometry) {
        this.instance=instance; this.playChannel=playChannel; this.state=state; this.namedPrivateRoster=roster; this.currentCustody=currentCustody;this.combatObserver=combatObserver;this.levelName=levelName;this.geometry=geometry;
    }
    /** No event registration. Provisioning is a future explicitly authorized restricted host task.
     * independentlyReviewedDeployment must attest this actual launched save and enabled packs are the
     * reviewed staged build and the pinned native stack has no auth-bypassing mods/proxies.
     * Merely supplying the reviewed archive does not certify the active save. */
    static Callbacks candidateOnly(boolean armed, MinecraftServer instance,Path exactHostedArchive,
                boolean independentlyReviewedDeployment,Set<UUID> testRoster,UUID run,byte[] pseudonymKey,
                PrivateLifecycle.Sink sink) throws IOException,ReflectiveOperationException {
        if(!armed) return new Callbacks((handler,sender,server)->{},(handler,server)->{},(server,world,player,handler,elapsedTick)->null);
        if(!independentlyReviewedDeployment || !runtimePrivate(instance,LEVEL) || instance.method_3788()!=0
                || testRoster==null || testRoster.isEmpty() || testRoster.size()>4
                || testRoster.contains(new UUID(0,0)) || !hostedArchive(exactHostedArchive)
                || !loaded("minecraft","1.21.1") || !loaded("fabricloader","0.20.1")
                || !loaded("fabric-api","0.116.19+1.21.1") || !loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified private lifecycle deployment");
        return bridge(instance,testRoster,run,pseudonymKey,sink,()->true);
    }
    /** Separate exact current candidate; historical hostedArchive() remains unchanged. */
    static Callbacks currentCandidateOnly(boolean armed,MinecraftServer instance,Path exactCurrentArchive,
            CurrentRehearsalAdmission.Authority independentLiveCustody,Set<UUID> testRoster,UUID run,
            UUID savedWorld,byte[] pseudonymKey,PrivateLifecycle.Sink sink)
            throws IOException,ReflectiveOperationException {
        if(!armed)return candidateOnly(false,null,null,false,null,null,null,null);
        if(!runtimePrivate(instance,LEVEL)||instance.method_3788()!=0||testRoster==null||testRoster.isEmpty()
            ||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!archiveMatches(exactCurrentArchive,CurrentRehearsalAdmission.ARCHIVE)
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified current private lifecycle deployment");
        BooleanSupplier custody=()->CurrentRehearsalAdmission.verified(
            independentLiveCustody,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("current independent deployment custody missing");
        return bridge(instance,testRoster,run,pseudonymKey,sink,custody);
    }
    /** Current custody-only combat callback pair. The observer is invoked inside the same accepted lifecycle callback;
     * no callback is registered and historical factory never has a combat observer. */
    static CombatCallbacks currentCombatCandidateOnly(boolean armed,MinecraftServer instance,Path exactCurrentArchive,
            CurrentRehearsalAdmission.Authority independentLiveCustody,Set<UUID> testRoster,UUID run,
            UUID savedWorld,byte[] pseudonymKey,PrivateLifecycle.Sink sink,CombatLifecycleEvidence.Observer observer)
            throws IOException,ReflectiveOperationException {
        if(!armed)return new CombatCallbacks(candidateOnly(false,null,null,false,null,null,null,null),new OffProof());
        if(observer==null||!runtimePrivate(instance,LEVEL)||instance.method_3788()!=0||testRoster==null||testRoster.isEmpty()
            ||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!archiveMatches(exactCurrentArchive,CurrentRehearsalAdmission.ARCHIVE)
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified current combat lifecycle deployment");
        BooleanSupplier custody=()->CurrentRehearsalAdmission.verified(independentLiveCustody,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("current independent deployment custody missing");
        var bridge=createBridge(instance,testRoster,run,pseudonymKey,sink,custody,observer,LEVEL,CurrentRehearsalAdmission.GEOMETRY);
        return new CombatCallbacks(bridge.callbacks(),bridge.combatEvidence);
    }
    /** Independent expanded-target admission; the base current factory cannot accept expanded bytes. */
    static CombatCallbacks expandedCombatCandidateOnly(boolean armed,MinecraftServer instance,Path exactExpandedArchive,
            ExpandedRehearsalAdmission.Authority independentLiveCustody,Set<UUID> testRoster,UUID run,
            UUID savedWorld,byte[] pseudonymKey,PrivateLifecycle.Sink sink,CombatLifecycleEvidence.Observer observer)
            throws IOException,ReflectiveOperationException {
        if(!armed)return new CombatCallbacks(candidateOnly(false,null,null,false,null,null,null,null),new OffProof());
        if(observer==null||!runtimePrivate(instance,ExpandedRehearsalAdmission.LEVEL)||instance.method_3788()!=0
            ||testRoster==null||testRoster.isEmpty()||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!expandedArchive(exactExpandedArchive)
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified expanded private combat deployment");
        BooleanSupplier custody=()->ExpandedRehearsalAdmission.verified(
            independentLiveCustody,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("expanded independent deployment custody missing");
        var bridge=createBridge(instance,testRoster,run,pseudonymKey,sink,custody,observer,
            ExpandedRehearsalAdmission.LEVEL,ExpandedRehearsalAdmission.GEOMETRY);
        return new CombatCallbacks(bridge.callbacks(),bridge.combatEvidence);
    }
    /** Independent serial habitat successor; prior expanded bytes and V2 are not accepted. */
    static CombatCallbacks successorCombatCandidateOnly(boolean armed,MinecraftServer instance,Path exactSuccessorArchive,
            SuccessorRehearsalAdmission.Authority independentLiveCustody,Set<UUID> testRoster,UUID run,
            UUID savedWorld,byte[] pseudonymKey,PrivateLifecycle.Sink sink,CombatLifecycleEvidence.Observer observer)
            throws IOException,ReflectiveOperationException {
        if(!armed)return new CombatCallbacks(candidateOnly(false,null,null,false,null,null,null,null),new OffProof());
        if(observer==null||!runtimePrivate(instance,SuccessorRehearsalAdmission.LEVEL)||instance.method_3788()!=0
            ||testRoster==null||testRoster.isEmpty()||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!successorArchive(exactSuccessorArchive)
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified successor private combat deployment");
        BooleanSupplier custody=()->SuccessorRehearsalAdmission.verified(
            independentLiveCustody,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("successor independent deployment custody missing");
        var bridge=createBridge(instance,testRoster,run,pseudonymKey,sink,custody,observer,
            SuccessorRehearsalAdmission.LEVEL,SuccessorRehearsalAdmission.GEOMETRY);
        return new CombatCallbacks(bridge.callbacks(),bridge.combatEvidence);
    }
    /** Independent 29-pack staged regional scope; source disabled packs never authorize a host. */
    static CombatCallbacks regionalCombatCandidateOnly(boolean armed,MinecraftServer instance,Path exactRegionalArchive,
            RegionalStagedRehearsalAdmission.Authority independentLiveCustody,Set<UUID> testRoster,UUID run,
            UUID savedWorld,byte[] pseudonymKey,PrivateLifecycle.Sink sink,CombatLifecycleEvidence.Observer observer)
            throws IOException,ReflectiveOperationException {
        if(!armed)return new CombatCallbacks(candidateOnly(false,null,null,false,null,null,null,null),new OffProof());
        if(observer==null||!runtimePrivate(instance,RegionalStagedRehearsalAdmission.LEVEL)||instance.method_3788()!=0
            ||testRoster==null||testRoster.isEmpty()||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!regionalArchive(exactRegionalArchive)
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified regional private combat deployment");
        BooleanSupplier custody=()->RegionalStagedRehearsalAdmission.verified(
            independentLiveCustody,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("regional independent deployment custody missing");
        var bridge=createBridge(instance,testRoster,run,pseudonymKey,sink,custody,observer,
            RegionalStagedRehearsalAdmission.LEVEL,RegionalStagedRehearsalAdmission.GEOMETRY);
        return new CombatCallbacks(bridge.callbacks(),bridge.combatEvidence);
    }

    /** Separate 31-pack late stage scope; not an installer or load command. */
    static CombatCallbacks lateCommercialCombatCandidateOnly(boolean armed,MinecraftServer instance,Path exactArchive,
            LateCommercialRehearsalAdmission.Authority custodyAuthority,Set<UUID> testRoster,UUID run,
            UUID savedWorld,byte[] pseudonymKey,PrivateLifecycle.Sink sink,CombatLifecycleEvidence.Observer observer)
            throws IOException,ReflectiveOperationException {
        if(!armed)return new CombatCallbacks(candidateOnly(false,null,null,false,null,null,null,null),new OffProof());
        if(observer==null||!runtimePrivate(instance,LateCommercialRehearsalAdmission.LEVEL)||instance.method_3788()!=0
            ||testRoster==null||testRoster.isEmpty()||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!lateCommercialArchive(exactArchive)
            ||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified late commercial private combat deployment");
        if(!(custodyAuthority instanceof LateCommercialOperatorAuthority operator)||!operator.matches(testRoster,run,savedWorld))
            throw new IOException("separately provisioned exact signed operator/roster custody required");
        BooleanSupplier custody=()->LateCommercialRehearsalAdmission.verifiedLive(custodyAuthority,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("late commercial independent deployment custody missing");
        var bridge=createBridge(instance,testRoster,run,pseudonymKey,sink,custody,observer,
            LateCommercialRehearsalAdmission.LEVEL,LateCommercialRehearsalAdmission.GEOMETRY);
        return new CombatCallbacks(bridge.callbacks(),bridge.combatEvidence);
    }
    /** Exact late commercial native plain-command witness, no registration or command cancellation; same combat lifecycle proof. */
    static NativePlainExecutorWitness latePlainExecutorOnly(boolean armed,MinecraftServer instance,
            LateNativeLifecycleRegistration.Registered registered,origins.partybond.root.CurrentLifecycleCombatAdmissionBridge combat,
            NativePlainExecutorWitness.ScopeAuthority scopes,NativePlainExecutorWitness.Observer observer) throws IOException {
        if(!armed)return NativePlainExecutorWitness.candidateOnly(false,null,null,null,null,null,null);
        var evidence=registered==null?null:registered.evidence();
        if(!(evidence instanceof CurrentProof proof)||instance==null||!proof.boundTo(instance)
            ||!LateCommercialRehearsalAdmission.GEOMETRY.equals(proof.owner.geometry)
            ||!LateCommercialRehearsalAdmission.LEVEL.equals(proof.owner.levelName)
            ||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean()
            ||registered==null||!registered.current(instance,evidence,instance.method_3780())
            ||combat==null||!combat.latePlainBound(instance,evidence)||scopes==null||observer==null)
            throw new IOException("unverified registered late commercial plain executor lifecycle");
        var profile=FabricArrivalClassSnapshot.candidateOnly(true,instance,proof.owner::profileAdmission);
        return NativePlainExecutorWitness.candidateOnly(true,instance,registered,combat,profile,scopes,observer);
    }
    /** Distinct 32-pack registered arrival/class scope. Existing 31 command scope remains byte-specific. */
    static NativePlainExecutorWitness workshopPlainExecutorOnly(boolean armed,MinecraftServer instance,LateNativeLifecycleRegistration.Registered registered,
            origins.partybond.root.CurrentLifecycleCombatAdmissionBridge combat,NativePlainExecutorWitness.ScopeAuthority scopes,NativePlainExecutorWitness.Observer observer)throws IOException{
        if(!armed)return NativePlainExecutorWitness.workshopCandidateOnly(false,null,null,null,null,null,null);
        var evidence=registered==null?null:registered.evidence();
        if(!(evidence instanceof CurrentProof proof)||instance==null||!LateWorkshopRehearsalAdmission.ARCHIVE.equals(proof.archive())||!proof.boundTo(instance)
            ||!LateWorkshopRehearsalAdmission.GEOMETRY.equals(proof.geometry())||!LateWorkshopRehearsalAdmission.LEVEL.equals(proof.owner.levelName)
            ||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean()||!registered.current(instance,evidence,instance.method_3780())
            ||combat==null||!combat.lateWorkshopPlainBound(instance,evidence)||scopes==null||observer==null)throw new IOException("unverified registered 32 plain executor lifecycle");
        return NativePlainExecutorWitness.workshopCandidateOnly(true,instance,registered,combat,FabricArrivalClassSnapshot.candidateOnly(true,instance,proof.owner::profileAdmission),scopes,observer);
    }
    static NativeWorkshopPlainWitness workshopInputExecutorOnly(boolean armed,MinecraftServer instance,LateNativeLifecycleRegistration.Registered registered,
            origins.partybond.root.CurrentLifecycleCombatAdmissionBridge combat)throws IOException{
        if(!armed)return NativeWorkshopPlainWitness.candidateOnly(false,null,null,null);
        var evidence=registered==null?null:registered.evidence();
        if(!(evidence instanceof CurrentProof proof)||instance==null||!LateWorkshopRehearsalAdmission.ARCHIVE.equals(proof.archive())||!proof.boundTo(instance)
            ||!LateWorkshopRehearsalAdmission.LEVEL.equals(proof.owner.levelName)||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean()
            ||!registered.current(instance,evidence,instance.method_3780())||combat==null||!combat.lateWorkshopPlainBound(instance,evidence))
            throw new IOException("unverified registered 32 workshop input scope");
        return NativeWorkshopPlainWitness.candidateOnly(true,instance,registered,combat);
    }
    static GuardianSelectionLease lateGuardianSelectionOnly(boolean armed,MinecraftServer instance,
            CombatLifecycleEvidence evidence,GuardianSelectionLease.Authority authority) throws IOException {
        if(!armed)return GuardianSelectionLease.lateCandidateOnly(false,null,null,null);
        if(!(evidence instanceof CurrentProof proof)||instance==null||!proof.boundTo(instance)
            ||!LateCommercialRehearsalAdmission.GEOMETRY.equals(proof.owner.geometry)
            ||!LateCommercialRehearsalAdmission.LEVEL.equals(proof.owner.levelName)
            ||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean()||authority==null)
            throw new IOException("unverified late commercial Guardian selection deployment");
        return GuardianSelectionLease.lateCandidateOnly(true,instance,proof.owner::profileAdmission,authority);
    }
    static FabricHuntProgressionSnapshot lateHuntProgressionOnly(boolean armed,MinecraftServer instance,
            CombatLifecycleEvidence evidence) throws IOException {
        if(!armed)return FabricHuntProgressionSnapshot.candidateOnly(false,null,null);
        if(!(evidence instanceof CurrentProof proof)||instance==null||!proof.boundTo(instance)
            ||!LateCommercialRehearsalAdmission.GEOMETRY.equals(proof.owner.geometry)
            ||!LateCommercialRehearsalAdmission.LEVEL.equals(proof.owner.levelName)
            ||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean())
            throw new IOException("unverified late hunt progression lifecycle");
        return FabricHuntProgressionSnapshot.candidateOnly(true,instance,proof.owner::profileAdmission);
    }
    static CombatCallbacks lateWorkshopCombatCandidateOnly(boolean armed,MinecraftServer instance,Path exactArchive,
            LateWorkshopOperatorAuthority operator,Set<UUID> testRoster,UUID run,UUID savedWorld,byte[] pseudonymKey,
            PrivateLifecycle.Sink sink,CombatLifecycleEvidence.Observer observer)throws IOException,ReflectiveOperationException {
        if(!armed)return new CombatCallbacks(candidateOnly(false,null,null,false,null,null,null,null),new OffProof());
        if(observer==null||!runtimePrivate(instance,LateWorkshopRehearsalAdmission.LEVEL)||instance.method_3788()!=0
            ||operator==null||!operator.matches(testRoster,run,savedWorld)
            ||testRoster==null||testRoster.isEmpty()||testRoster.size()>2||testRoster.contains(new UUID(0,0))
            ||!lateWorkshopArchive(exactArchive)||!loaded("minecraft","1.21.1")||!loaded("fabricloader","0.20.1")
            ||!loaded("fabric-api","0.116.19+1.21.1")||!loaded("cobblemon","1.8.4+1.21.1"))
            throw new IOException("unverified distinct 32-pack private deployment");
        BooleanSupplier custody=()->LateWorkshopRehearsalAdmission.verifiedLive(operator,instance,run,savedWorld,instance.method_3780());
        if(!custody.getAsBoolean())throw new IOException("actual 32 native pack registry and independent operator custody missing");
        var bridge=createBridge(instance,testRoster,run,pseudonymKey,sink,custody,observer,LateWorkshopRehearsalAdmission.LEVEL,LateWorkshopRehearsalAdmission.GEOMETRY);
        return new CombatCallbacks(bridge.callbacks(),bridge.combatEvidence);
    }

    static GuardianSelectionLease workshopGuardianSelectionOnly(boolean armed,MinecraftServer instance,CombatLifecycleEvidence evidence,
            GuardianSelectionLease.Authority authority)throws IOException {
        if(!armed)return GuardianSelectionLease.lateCandidateOnly(false,null,null,null);
        if(!(evidence instanceof CurrentProof p)||instance==null||!p.boundTo(instance)
            ||!LateWorkshopRehearsalAdmission.ARCHIVE.equals(p.archive())||!LateWorkshopRehearsalAdmission.LEVEL.equals(p.owner.levelName)
            ||!runtimePrivate(instance,p.owner.levelName)||!p.owner.currentCustody.getAsBoolean()||authority==null)
            throw new IOException("unverified 32 Guardian lifecycle");
        return GuardianSelectionLease.lateCandidateOnly(true,instance,p.owner::profileAdmission,authority);
    }
    static FabricHuntProgressionSnapshot workshopHuntProgressionOnly(boolean armed,MinecraftServer instance,CombatLifecycleEvidence evidence)throws IOException {
        if(!armed)return FabricHuntProgressionSnapshot.candidateOnly(false,null,null);
        if(!(evidence instanceof CurrentProof p)||instance==null||!p.boundTo(instance)
            ||!LateWorkshopRehearsalAdmission.ARCHIVE.equals(p.archive())||!LateWorkshopRehearsalAdmission.LEVEL.equals(p.owner.levelName)
            ||!runtimePrivate(instance,p.owner.levelName)||!p.owner.currentCustody.getAsBoolean())
            throw new IOException("unverified 32 hunt progression lifecycle");
        return FabricHuntProgressionSnapshot.candidateOnly(true,instance,p.owner::profileAdmission);
    }

    /** The only regional Guardian lease source from an exact internally
     * created callback proof. No arbitrary caller-supplied admission interface. */
    static GuardianSelectionLease regionalGuardianSelectionOnly(boolean armed,MinecraftServer instance,
            CombatLifecycleEvidence evidence,GuardianSelectionLease.Authority authority) throws IOException {
        if(!armed)return GuardianSelectionLease.candidateOnly(false,null,null,null);
        if(!(evidence instanceof CurrentProof proof)||instance==null||!proof.boundTo(instance)
            ||!RegionalStagedRehearsalAdmission.GEOMETRY.equals(proof.owner.geometry)
            ||!RegionalStagedRehearsalAdmission.LEVEL.equals(proof.owner.levelName)
            ||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean()||authority==null)
            throw new IOException("unverified regional Guardian selection deployment");
        return GuardianSelectionLease.candidateOnly(true,instance,proof.owner::profileAdmission,authority);
    }
    /** Exact internal regional lifecycle custody, never a caller-provided fake profile admission. */
    static FabricHuntProgressionSnapshot regionalHuntProgressionOnly(boolean armed,MinecraftServer instance,
            CombatLifecycleEvidence evidence) throws IOException {
        if(!armed)return FabricHuntProgressionSnapshot.candidateOnly(false,null,null);
        if(!(evidence instanceof CurrentProof proof)||instance==null||!proof.boundTo(instance)
            ||!RegionalStagedRehearsalAdmission.GEOMETRY.equals(proof.owner.geometry)
            ||!RegionalStagedRehearsalAdmission.LEVEL.equals(proof.owner.levelName)
            ||!runtimePrivate(instance,proof.owner.levelName)||!proof.owner.currentCustody.getAsBoolean())
            throw new IOException("unverified regional hunt progression lifecycle");
        return FabricHuntProgressionSnapshot.candidateOnly(true,instance,proof.owner::profileAdmission);
    }
    private static Callbacks bridge(MinecraftServer instance,Set<UUID> testRoster,UUID run,
                byte[] pseudonymKey,PrivateLifecycle.Sink sink,BooleanSupplier currentCustody)
                throws IOException,ReflectiveOperationException {
        return createBridge(instance,testRoster,run,pseudonymKey,sink,currentCustody,null,LEVEL,"").callbacks();
    }
    private static FabricPrivateLifecycle createBridge(MinecraftServer instance,Set<UUID> testRoster,UUID run,
                byte[] pseudonymKey,PrivateLifecycle.Sink sink,BooleanSupplier currentCustody,CombatLifecycleEvidence.Observer observer,String levelName,String geometry)
                throws IOException,ReflectiveOperationException {
        Field f=class_8609.class.getDeclaredField("field_45013");
        if(f.getType()!=class_2535.class || !f.trySetAccessible()) throw new IOException("no exact native play channel");
        return new FabricPrivateLifecycle(instance,f,new PrivateLifecycle(run,pseudonymKey,sink),Set.copyOf(testRoster),currentCustody,observer,levelName,geometry);
    }
    private Callbacks callbacks(){
        return new Callbacks((handler,sender,server)->join(handler,server),this::leave,this::profileAdmission);
    }
    private boolean callbackExact(boolean join,MinecraftServer server,class_3244 handler,Object witness,int tick){
        if(combatObserver==null||server!=instance||tick!=server.method_3780()||!runtimePrivate(server,levelName)||!currentCustody.getAsBoolean())return false;
        try{return combatFence.matches(join,server,handler,playChannel.get(handler),witness,tick);}
        catch(ReflectiveOperationException | RuntimeException | LinkageError denied){return false;}
    }
    private void dispatchCombat(boolean isJoin,class_3244 handler,class_2535 channel,class_3222 actor,MinecraftServer server){
        if(combatObserver==null)return;
        var a=combatFence.enter(isJoin,server,handler,channel,actor,server.method_3780());
        if(a==null){state.invalidate();return;}
        try{
            if(isJoin)combatObserver.joined(combatEvidence,server,handler,a.witness(),a.tick());
            else combatObserver.disconnected(combatEvidence,server,handler,a.witness(),a.tick());
        }finally{if(!combatFence.finish(a))state.invalidate();}
    }
    private static boolean loaded(String id,String expected) {
        return FabricLoader.getInstance().getModContainer(id)
            .map(m->m.getMetadata().getVersion().getFriendlyString().equals(expected)).orElse(false);
    }
    static boolean hostedArchive(Path p) throws IOException { return archiveMatches(p,HOSTED); }
    static boolean expandedArchive(Path p) throws IOException { return archiveMatches(p,ExpandedRehearsalAdmission.ARCHIVE); }
    static boolean successorArchive(Path p) throws IOException { return archiveMatches(p,SuccessorRehearsalAdmission.ARCHIVE); }
    static boolean regionalArchive(Path p) throws IOException { return archiveMatches(p,RegionalStagedRehearsalAdmission.ARCHIVE); }
    static boolean lateCommercialArchive(Path p) throws IOException { return archiveMatches(p,LateCommercialRehearsalAdmission.ARCHIVE); }
    static boolean lateWorkshopArchive(Path p) throws IOException { return archiveMatches(p,LateWorkshopRehearsalAdmission.ARCHIVE); }
    private static boolean archiveMatches(Path p,String pin) throws IOException {
        if(p==null || !Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS) || Files.size(p)>96_000_000) return false;
        try(var stream=Files.newInputStream(p,LinkOption.NOFOLLOW_LINKS)) {
            var hash=MessageDigest.getInstance("SHA-256");
            var bytes=new byte[32768];
            long size=0;
            for(int got;(got=stream.read(bytes))!=-1;) {
                size+=got;
                if(size>96_000_000) return false;
                hash.update(bytes,0,got);
            }
            return pin.equals(HexFormat.of().formatHex(hash.digest()));
        } catch(NoSuchAlgorithmException e) { throw new IOException("SHA-256 unavailable"); }
    }
    private static boolean runtimePrivate(MinecraftServer server,String exactLevel) {
        if(!(server instanceof class_3176 dedicated) || !server.method_18854() || !server.method_3860()
                || !server.method_3828() || server.method_3724() || !server.method_43500()) return false;
        var p=dedicated.method_16705();
        return p.field_16813 && p.field_39018 && p.field_16805 && !p.field_16818 && !p.field_16819
            && !p.field_16806 && !p.field_44985 && "127.0.0.1".equals(p.field_16829)
            && "127.0.0.1".equals(server.method_3819()) && exactLevel.equals(p.field_16820)
            && server.method_3760().method_14614();
    }
    private void join(class_3244 handler,MinecraftServer server) {
        if(server!=instance || handler==null) return;
        try {
            if(!runtimePrivate(server,levelName)||!currentCustody.getAsBoolean()) { state.invalidate(); return; }
            var channel=(class_2535)playChannel.get(handler);
            var actor=handler.method_32311();
            if(channel==null || actor==null || actor.field_13987!=handler) return;
            if(state.join(channel,actor.method_5667(),server.method_3780(),facts(server,actor,channel)))dispatchCombat(true,handler,channel,actor,server);
        } catch(ReflectiveOperationException | RuntimeException | LinkageError failed) { state.invalidate(); }
    }
    private PrivateLifecycle.Facts facts(MinecraftServer server,class_3222 actor,class_2535 channel) {
        var profile=actor.method_7334();
        if(profile==null || !actor.method_5667().equals(profile.getId())) return null;
        var peer=channel.method_10755();
        var mgr=server.method_3760();
        boolean loop=peer instanceof InetSocketAddress ip && ip.getAddress()!=null && ip.getAddress().isLoopbackAddress();
        return new PrivateLifecycle.Facts(true,true,true,true,loop,channel.method_10758(),channel.method_10771(),
                    channel.method_10756(),mgr.method_14587(profile),mgr.method_14569(profile),
                    namedPrivateRoster.contains(profile.getId()));
    }
    private ArrivalClassSnapshot.Session profileAdmission(MinecraftServer server,class_3218 world,
                                    class_3222 actor,class_3244 handler,int elapsedTick) {
        if(server!=instance)return null;
        if(!runtimePrivate(server,levelName)){state.invalidate();return null;}
        if(world==null || actor==null || handler==null
                || elapsedTick!=server.method_3780() || server!=world.method_8503() || actor.method_37908()!=world
                || actor.field_13987!=handler || handler.method_32311()!=actor) return null;
        try {
            if(!currentCustody.getAsBoolean()){state.invalidate();return null;}
            var channel=(class_2535)playChannel.get(handler);
            var allowed=channel==null?null:facts(server,actor,channel);
            var seat=allowed==null || !allowed.eligible()?null:state.current(channel);
            return seat==null?null:new ArrivalClassSnapshot.Session(seat.actor(),seat.session());
        } catch(ReflectiveOperationException | RuntimeException | LinkageError failed) {
            state.invalidate(); return null;
        }
    }
    private void leave(class_3244 handler,MinecraftServer server) {
        if(server!=instance || handler==null) return;
        try {
            if(!runtimePrivate(server,levelName)||!currentCustody.getAsBoolean()) { state.invalidate(); return; }
            // The channel need not remain open/encrypted. Only an already admitted exact channel can leave.
            var channel=(class_2535)playChannel.get(handler);
            if(state.leave(channel,server.method_3780()))dispatchCombat(false,handler,channel,handler.method_32311(),server);
        } catch(ReflectiveOperationException | RuntimeException | LinkageError failed) { state.invalidate(); }
    }
}
