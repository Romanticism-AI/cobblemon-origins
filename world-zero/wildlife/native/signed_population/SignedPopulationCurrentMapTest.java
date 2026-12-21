package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;

public final class SignedPopulationCurrentMapTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier x)throws InterruptedException{
        long until=System.nanoTime()+5_000_000_000L;
        while(!x.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        need(x.getAsBoolean());
    }
    public static void main(String[]args)throws Exception{
        var root=Files.createTempDirectory("origins-current-map-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        var deployment=new UUID(1,1);var world=new UUID(1,2);
        boolean provisioned=false;int compatible=0;
        try{
            for(var site:SignedPopulationSite.values()){
                var p=root.resolve(site.name()+"-current");
                var old=new SignedPopulationJournal.Key(deployment,world,site);
                var exact=new SignedPopulationJournal.Key(deployment,world,site,false,false,true);
                need(!new SignedPopulationJournal.Key(deployment,world,site,true,false,true).valid());
                need(!new SignedPopulationJournal.Key(deployment,world,site,false,true,true).valid());
                need(SignedPopulationQueue.candidateOnly(true,p,exact,true)==null);
                need(SignedPopulationQueue.reviewedProposalOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedWeedleOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedCleffaOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedChinglingOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedHoothootOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedPidgeyOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedRattataOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedLaterMapOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,exact,true,true,true)==null);
                need(SignedPopulationQueue.reviewedCurrentMapOnly(true,p,old,true,true,true)==null);
                need(SignedPopulationQueue.reviewedCurrentMapOnly(true,p,exact,true,false,true)==null);
                need(SignedPopulationQueue.reviewedCurrentMapOnly(true,p,exact,true,true,false)==null);
                if(site.hoverProposal()||site.newCommercialProposal()||site.pidgeyProposal()||site.rattataProposal()||site==SignedPopulationSite.MORAINE_STARLY_F027){
                    need(!exact.valid()&&SignedPopulationCurrentMap.localPin(site)==null);
                    need(SignedPopulationQueue.reviewedCurrentMapOnly(true,p,exact,true,true,true)==null);
                    continue;
                }
                compatible++;need(exact.valid()&&exact.header().startsWith("ORIGINS-SIGNED-POP-V4 ")&&!exact.header().equals(old.header()));
                if(!provisioned){SignedPopulationIdentityFence.provision(p,exact,true);provisioned=true;}
                SignedPopulationJournal.provision(p,exact,true);
                try(var denied=SignedPopulationJournal.open(p,old,true)){throw new AssertionError("cross-map old journal "+denied);}
                catch(IOException expected){n++;}
                for(var prior:new SignedPopulationJournal.Key[]{new SignedPopulationJournal.Key(deployment,world,site,true,false),new SignedPopulationJournal.Key(deployment,world,site,false,true)})
                    if(prior.valid())try(var denied=SignedPopulationJournal.open(p,prior,true)){throw new AssertionError("cross-map prior "+denied);}
                    catch(IOException expected){n++;}
                var q=SignedPopulationQueue.reviewedCurrentMapOnly(true,p,exact,true,true,true);
                await(q::available);
                var t=q.submit(100,108,new UUID(2,site.ordinal()+1),new UUID(3,site.ordinal()+1));need(t!=null);
                await(()->q.status(t)==SignedPopulationQueue.Phase.READY);
                need(q.claim(t,108)&&q.commit(t,108,t.original.entity(),t.original.pokemon()));q.requestClose();await(q::workerStopped);
                need(q.status(t)==SignedPopulationQueue.Phase.BOUND);
                try(var denied=SignedPopulationRetainedOriginal.openReviewedCurrentMap(p,deployment,world,site,true,true,false,true)){
                    throw new AssertionError("missing current map approval "+denied);
                }catch(IOException expected){n++;}
                try(var denied=SignedPopulationRetainedOriginal.openReviewedCurrentMap(p,deployment,world,site,true,true,true,false)){
                    throw new AssertionError("missing site approval "+denied);
                }catch(IOException expected){n++;}
                try(var held=SignedPopulationRetainedOriginal.openReviewedCurrentMap(p,deployment,world,site,true,true,true,true)){
                    need(held.currentMap()&&!held.laterMap()&&!held.finalMap()&&held.matchesOriginal(t.original.entity(),t.original.pokemon(),108));
                    need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,held,null)==SignedPopulationLiveInspection.State.REFUSED);
                }
                String region=SignedPopulationCurrentMap.localPin(site).split(" ",-1)[0];
                var bound=CurrentBoundSpecimen.openReviewed(p,deployment,world,site.family,true,true,true,true);
                try(bound){
                    need(bound.matches(deployment,world,site.family,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!bound.matches(deployment,world,site.family,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,region,108));
                    need(!bound.matches(deployment,world,site.family,t.original.pokemon(),t.original.entity(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!bound.matches(deployment,world,"F000",t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!bound.matches(deployment,world,site.family,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,107));
                }
                need(!bound.matches(deployment,world,site.family,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                if(site==SignedPopulationSite.RUSHWATER_F059)try(var h=RushwaterBoundOriginal.openReviewedCurrentMap(p,deployment,world,true,true,true,true)){
                    need(h.currentMap()&&h.matchesCurrent(deployment,world,t.original.entity(),t.original.pokemon(),108,108,SignedPopulationCurrentMap.ARCHIVE,region));
                    need(!h.matches(deployment,world,t.original.entity(),t.original.pokemon(),108,108));
                    need(!h.matchesCurrent(deployment,world,t.original.entity(),t.original.pokemon(),108,107,SignedPopulationCurrentMap.ARCHIVE,region));
                    need(!h.matchesCurrent(deployment,world,t.original.entity(),t.original.pokemon(),108,108,SignedPopulationFinalMap.ARCHIVE,region));
                }
                if(site.weedleProposal())try(var h=WeedleFinalBoundSpecimen.openReviewedCurrent(p,deployment,world,true,true,true,true)){
                    need(h.currentMap()&&!h.finalMap()&&h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,region,108));
                }
                if(site.chinglingProposal())try(var h=ChinglingBoundSpecimen.openReviewedCurrent(p,deployment,world,true,true,true,true)){
                    need(h.currentMap()&&!h.finalMap()&&h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,region,108));
                }
                if(site.cleffaProposal())try(var h=CleffaBoundSpecimen.openReviewedCurrent(p,deployment,world,true,true,true,true)){
                    need(h.currentMap()&&!h.finalMap()&&h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,region,108));
                }
                if(site.hoothootProposal())try(var h=HoothootBoundSpecimen.openReviewedCurrent(p,deployment,world,true,true,true,true)){
                    need(h.currentMap()&&h.matches(deployment,world,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,region,108));
                    need(!h.matches(deployment,world,t.original.entity(),t.original.pokemon(),site.archive,region,108));
                }
                try(var fleet=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(p,old))){
                    need(fleet.denies(site)&&!fleet.burn(site,new SignedPopulationJournal.Original(116,new UUID(4,site.ordinal()+1),new UUID(5,site.ordinal()+1))));
                }
                // Current map holder cannot be mistaken for a V1/V2/V3 retained original.
                try(var wrong=SignedPopulationRetainedOriginal.openPrivate(p,deployment,world,site,true,true)){
                    throw new AssertionError("old retained namespace "+wrong);
                }catch(IOException expected){n++;}
            }
            need(compatible==8);
        }finally{try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
        System.out.println(n+" exact current V4 map and site approval, durable proof, old map refusal and shared fleet assertions passed");
    }
}
