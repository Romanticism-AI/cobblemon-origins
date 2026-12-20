package origins.population.signed;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Set;
import java.util.UUID;

/** An exclusive deny-only view of an exact signed wildlife scope. Open/close off the native thread. */
public final class SignedPopulationCaptureExclusion implements AutoCloseable {
    private final UUID deployment,world;
    private final Path source;
    private final SignedPopulationIdentityFence held;
    private final Set<UUID> excluded;
    private final Thread worker=Thread.currentThread();
    private volatile boolean closed;

    private SignedPopulationCaptureExclusion(SignedPopulationIdentityFence.Scope scope,
        SignedPopulationIdentityFence opened){
        deployment=scope.deployment();world=scope.retainedWorld();source=scope.canonicalFile();
        held=opened;excluded=opened.identities();
    }
    /** Caller must have independently attested the sealed private world's canonical identity fence. */
    public static SignedPopulationCaptureExclusion openPrivate(Path exactFence,UUID deployment,UUID world,
        boolean exactRetainedAttested)throws IOException{
        if(!exactRetainedAttested||!SignedPopulationJournal.real(deployment)||!SignedPopulationJournal.real(world)
            ||deployment.equals(world)||exactFence==null)throw new IOException("exact private retained identity fence required");
        Path nativeFence=SignedPopulationJournal.location(exactFence);
        var key=new SignedPopulationJournal.Key(deployment,world,SignedPopulationSite.RUSHWATER_F059);
        var scope=SignedPopulationIdentityFence.scope(nativeFence,key);
        if(!scope.canonicalFile().equals(nativeFence))throw new IOException("not the canonical signed identity fence");
        return new SignedPopulationCaptureExclusion(scope,SignedPopulationIdentityFence.open(scope));
    }
    /** Pure fence nonmatch is necessary, never sufficient, to collect capture evidence. */
    public boolean omits(UUID approvedDeployment,UUID approvedWorld,Path canonicalFence,UUID specimen){
        return !closed&&deployment.equals(approvedDeployment)&&world.equals(approvedWorld)&&source.equals(canonicalFence)
            &&SignedPopulationJournal.real(specimen)&&!excluded.contains(specimen);
    }
    @Override public void close()throws IOException{
        if(worker!=Thread.currentThread())throw new IOException("close signed population capture view on its worker");
        closed=true;
        held.close();
    }
}
