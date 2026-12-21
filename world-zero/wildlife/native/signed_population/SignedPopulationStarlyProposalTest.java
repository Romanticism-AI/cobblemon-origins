package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;

public final class SignedPopulationStarlyProposalTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier x)throws InterruptedException{
        long until=System.nanoTime()+5_000_000_000L;
        while(!x.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        need(x.getAsBoolean());
    }
    public static void main(String[] args)throws Exception{
        var site=SignedPopulationSite.MORAINE_STARLY_F027;
        need(site.proposalOnly()&&site.level==3&&site.minParticipantLevel()==3&&site.realm==1);
        need(site.footing(site.stand).equals("minecraft:polished_andesite"));
        need(site.footing(site.bed).equals("minecraft:andesite"));
        need(site.ray().size()==12&&site.retreat().size()>100);
        var root=Files.createTempDirectory("origins-starly-proposal-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var p=root.resolve("starly");
            var key=new SignedPopulationJournal.Key(new UUID(1,1),new UUID(1,2),site);
            // Explicit closed guards occur before any file or worker is opened.
            need(SignedPopulationQueue.candidateOnly(true,p,key,true)==null);
            need(SignedPopulationQueue.reviewedProposalOnly(true,p,key,true,false)==null);
            need(!Files.exists(p));
            SignedPopulationIdentityFence.provision(p,key,true);SignedPopulationJournal.provision(p,key,true);
            var q=SignedPopulationQueue.reviewedProposalOnly(true,p,key,true,true);
            await(q::available);
            var t=q.submit(100,108,new UUID(1,3),new UUID(1,4));
            need(t!=null);await(()->q.status(t)==SignedPopulationQueue.Phase.READY);
            // Scratch synthetic binding only; no native add or actor.
            need(q.claim(t,108)&&q.commit(t,108,t.original.entity(),t.original.pokemon()));
            q.requestClose();await(q::workerStopped);
            need(q.status(t)==SignedPopulationQueue.Phase.BOUND);
            try(var wrong=SignedPopulationRetainedOriginal.openPrivate(p,key.deployment(),key.retainedWorld(),site,true,true)){
                throw new AssertionError("ordinary retained review admitted proposal "+wrong);
            }catch(IOException expected){n++;}
            try(var wrong=SignedPopulationRetainedOriginal.openReviewedProposal(p,key.deployment(),key.retainedWorld(),site,true,true,false)){
                throw new AssertionError("unapproved retained review "+wrong);
            }catch(IOException expected){n++;}
            try(var held=SignedPopulationRetainedOriginal.openReviewedProposal(p,key.deployment(),key.retainedWorld(),site,true,true,true)){
                need(held.matchesOriginal(t.original.entity(),t.original.pokemon(),108));
                need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,held,null)==SignedPopulationLiveInspection.State.REFUSED);
            }
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" explicit fifth-site proposal gate, scratch durable binding and closed read assertions passed");
    }
}
