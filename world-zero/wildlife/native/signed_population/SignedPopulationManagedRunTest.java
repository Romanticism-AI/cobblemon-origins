package origins.population.signed;

import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import static origins.population.signed.SignedPopulationManagedRun.*;
import static origins.population.signed.SignedPopulationQueue.Phase.*;

public final class SignedPopulationManagedRunTest {
    static int n;
    static void require(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier value)throws InterruptedException{
        long until=System.nanoTime()+5_000_000_000L;
        while(!value.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        require(value.getAsBoolean());
    }
    public static void main(String[] args)throws Exception{
        require(SignedPopulationManagedRun.start(false,null,null,null,6)==null);
        require(SignedPopulationManagedRun.start(true,null,null,null,6)==null);
        long target=1L<<34;
        for(var phase:SignedPopulationQueue.Phase.values()){
            require(due(target-1,target,phase,false)==(phase==PREPARE||phase==READY?Due.WAIT:Due.FENCE));
            require(due(target,target,phase,false)==(phase==READY?Due.ATTEMPT:Due.FENCE));
            require(due(target+1,target,phase,false)==Due.FENCE);
            require(due(target,target,phase,true)==Due.FENCE);
            require(observe(phase,true)==(phase==BOUND?Status.DURABLY_BOUND:Status.FENCED));
            require(observe(phase,false)!=Status.DURABLY_BOUND);
        }
        require(due(-1,target,READY,false)==Due.FENCE&&due(target,target,null,false)==Due.FENCE);
        // Real scratch worker/lock lifecycle. These are explicitly synthetic
        // queue inputs, never native entity visibility or admitted player.
        var root=Files.createTempDirectory("origins-pop-managed-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var key=new SignedPopulationJournal.Key(new UUID(2,1),new UUID(2,2),SignedPopulationSite.RUSHWATER_F059);
            var site=root.resolve("rushwater");
            SignedPopulationIdentityFence.provision(site,key,true);
            SignedPopulationJournal.provision(site,key,true);
            var q=SignedPopulationQueue.candidateOnly(true,site,key,true);
            await(q::available);
            var entity=new UUID(2,3);var mon=new UUID(2,4);
            var t=q.submit(target-8,target,entity,mon);require(t!=null);
            await(()->q.status(t)==READY);
            require(observe(q.status(t),q.workerStopped())==Status.WAITING);
            require(due(target,target,q.status(t),q.workerStopped())==Due.ATTEMPT);
            require(q.claim(t,target)&&q.commit(t,target,entity,mon));
            require(observe(q.status(t),q.workerStopped())==Status.DRAINING);
            q.requestClose();
            await(q::workerStopped);
            require(observe(q.status(t),q.workerStopped())==Status.DURABLY_BOUND);
            // Exclusive site and fleet locks must actually be released for the
            // later independent proof worker; verify exact durable pair.
            try(var j=SignedPopulationJournal.open(site,key,true);
                var f=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(site,key))){
                require(j.phase()==SignedPopulationJournal.Phase.BOUND&&j.original().entity().equals(entity));
                require(f.matches(key.site(),j.original()));
            }
            var skipped=root.resolve("separate");Files.createDirectory(skipped,
                PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
            var second=skipped.resolve("frostpine");
            var secondKey=new SignedPopulationJournal.Key(new UUID(3,1),new UUID(3,2),SignedPopulationSite.FROSTPINE_F028);
            SignedPopulationIdentityFence.provision(second,secondKey,true);
            SignedPopulationJournal.provision(second,secondKey,true);
            var missed=SignedPopulationQueue.candidateOnly(true,second,secondKey,true);
            await(missed::available);
            var m=missed.submit(target-8,target,new UUID(3,3),new UUID(3,4));require(m!=null);
            await(()->missed.status(m)==READY);
            require(due(target+1,target,missed.status(m),missed.workerStopped())==Due.FENCE);
            missed.fence(m);missed.requestClose();await(missed::workerStopped);
            require(observe(missed.status(m),true)==Status.FENCED);
            try(var j=SignedPopulationJournal.open(second,secondKey,true);
                var f=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(second,secondKey))){
                require(j.phase()==SignedPopulationJournal.Phase.PENDING&&j.original().equals(m.original));
                require(f.matches(secondKey.site(),j.original()));
            }
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" signed one-shot saved-clock pump, close/drain/lock release and native OFF assertions passed");
    }
}
