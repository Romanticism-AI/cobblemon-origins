package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;

public final class SignedPopulationRattataProposalTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier x)throws InterruptedException{
        long until=System.nanoTime()+5_000_000_000L;
        while(!x.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        need(x.getAsBoolean());
    }
    public static void main(String[] args)throws Exception{
        var site=SignedPopulationSite.SPLITWEIR_RATTATA_F006;
        need(site.rattataProposal()&&site.proposalOnly()&&site.level==1&&site.minParticipantLevel()==1&&site.realm==3);
        need(site.footing(site.stand).equals("minecraft:terracotta"));
        need(site.footing(site.bed).equals("minecraft:clay"));
        need(!site.ray().isEmpty()&&site.retreat().size()==12&&site.bedRadius()==1);
        need(site.footing(new SignedPopulationSite.Feet(-838,91,686)).equals("minecraft:clay"));
        need(site.bodyContained(-836.8,91,687.2,-836.2,91.5,687.8));
        need(!site.bodyContained(-836.9,91,687.2,-836.1,91.5,687.8));
        need(!site.bodyContained(-836.8,91,687.2,-836.2,91.7,687.8));
        need(!site.bodyContained(-835.8,91,687.2,-835.2,91.5,687.8));
        need(!site.bodyContained(Double.NaN,91,687.2,-836.2,91.5,687.8));
        need(site.cover()==null&&site.secondaryCover()==null&&site.tertiaryCover()==null);
        need(site.legacyPresent(k->k.equals("owos_gate"))&&site.legacyPresent(k->k.equals("owos_request"))&&!site.legacyPresent(k->false));
        need(SignedPopulationLateMap.localPin(site)==null&&SignedPopulationFinalMap.localPin(site)==null);
        var root=Files.createTempDirectory("origins-rattata-proposal-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var p=root.resolve("rattata");
            var key=new SignedPopulationJournal.Key(new UUID(1,1),new UUID(1,2),site);
            // Explicit closed guards occur before any file or worker is opened.
            need(SignedPopulationQueue.candidateOnly(true,p,key,true)==null);
            need(SignedPopulationQueue.reviewedRattataOnly(true,p,key,true,false)==null);
            need(SignedPopulationQueue.reviewedProposalOnly(true,p,key,true,true)==null);
            need(SignedPopulationQueue.reviewedWeedleOnly(true,p,key,true,true)==null);
            need(SignedPopulationQueue.reviewedCleffaOnly(true,p,key,true,true)==null);
            need(SignedPopulationQueue.reviewedChinglingOnly(true,p,key,true,true)==null);
            need(SignedPopulationQueue.reviewedLaterMapOnly(true,p,key,true,true)==null);
            need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,key,true,true,true)==null);
            need(SignedPopulationQueue.reviewedHoothootOnly(true,p,key,true,true)==null);
            need(SignedPopulationQueue.reviewedPidgeyOnly(true,p,key,true,true)==null);
            var ordinary=new SignedPopulationJournal.Key(key.deployment(),key.retainedWorld(),SignedPopulationSite.MORAINE_STARLY_F027);
            need(SignedPopulationQueue.reviewedRattataOnly(true,p,ordinary,true,true)==null);
            need(!Files.exists(p));
            SignedPopulationIdentityFence.provision(p,key,true);SignedPopulationJournal.provision(p,key,true);
            var q=SignedPopulationQueue.reviewedRattataOnly(true,p,key,true,true);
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
            try(var wrong=SignedPopulationRetainedOriginal.openReviewedRattata(p,key.deployment(),key.retainedWorld(),site,true,true,false)){
                throw new AssertionError("unapproved retained review "+wrong);
            }catch(IOException expected){n++;}
            try(var wrong=SignedPopulationRetainedOriginal.openReviewedProposal(p,key.deployment(),key.retainedWorld(),site,true,true,true)){
                throw new AssertionError("Starly review promoted Rattata "+wrong);
            }catch(IOException expected){n++;}
            try(var held=SignedPopulationRetainedOriginal.openReviewedRattata(p,key.deployment(),key.retainedWorld(),site,true,true,true)){
                need(held.matchesOriginal(t.original.entity(),t.original.pokemon(),108));
                need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,held,null)==SignedPopulationLiveInspection.State.REFUSED);
            }
            var retained=RattataBoundSpecimen.openReviewed(p,key.deployment(),key.retainedWorld(),true,true,true);
            try(var bound=retained){
                need(bound.matches(key.deployment(),key.retainedWorld(),t.original.entity(),t.original.pokemon(),site.archive,site.region,108));
                need(!bound.matches(key.deployment(),key.retainedWorld(),t.original.entity(),t.original.pokemon(),site.archive,site.region,107));
                need(!bound.matches(key.deployment(),key.retainedWorld(),t.original.entity(),t.original.pokemon(),"7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95",site.region,108));
                need(!bound.matches(key.deployment(),key.retainedWorld(),t.original.pokemon(),t.original.entity(),site.archive,site.region,108));
                need(!bound.matches(key.deployment(),key.retainedWorld(),t.original.entity(),t.original.pokemon(),"eacc6d94645c2933a56fef3f3b5e7d17bf8eb099a72238f7676aeb9a8084ff2c",site.region,108));
                need(!bound.matches(key.deployment(),key.retainedWorld(),t.original.entity(),t.original.pokemon(),"b6cf3a43cfde35c5cdc5aa5519b376979ecd1a847ee4c3f74fba346649b3c8c2",site.region,108));
                need(!bound.matches(new UUID(3,1),key.retainedWorld(),t.original.entity(),t.original.pokemon(),site.archive,site.region,108));
                need(!bound.matches(key.deployment(),new UUID(3,2),t.original.entity(),t.original.pokemon(),site.archive,site.region,108));
            }
            need(!retained.matches(key.deployment(),key.retainedWorld(),t.original.entity(),t.original.pokemon(),site.archive,site.region,108));
            try(var excluded=SignedPopulationCaptureExclusion.openPrivate(SignedPopulationIdentityFence.scope(p,key).canonicalFile(),key.deployment(),key.retainedWorld(),true)){
                var fence=SignedPopulationIdentityFence.scope(p,key).canonicalFile();
                need(!excluded.omits(key.deployment(),key.retainedWorld(),fence,t.original.entity()));
                need(!excluded.omits(key.deployment(),key.retainedWorld(),fence,t.original.pokemon()));
            }
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" explicit eleventh-site proposal gate, scratch durable binding and closed read assertions passed");
    }
}
