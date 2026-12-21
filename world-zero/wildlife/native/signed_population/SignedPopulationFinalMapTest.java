package origins.population.signed;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;

public final class SignedPopulationFinalMapTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier x)throws InterruptedException{
        long until=System.nanoTime()+5_000_000_000L;
        while(!x.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        need(x.getAsBoolean());
    }
    public static void main(String[] args)throws Exception{
        var root=Files.createTempDirectory("origins-final-map-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        var deploy=new UUID(1,1);var world=new UUID(1,2);
        try{
            for(var site:SignedPopulationSite.values()){
                var legacy=new SignedPopulationJournal.Key(deploy,world,site);
                var later=new SignedPopulationJournal.Key(deploy,world,site,true,false);
                var exact=new SignedPopulationJournal.Key(deploy,world,site,false,true);
                var p=root.resolve(site.name()+"-final");
                need(!new SignedPopulationJournal.Key(deploy,world,site,true,true).valid());
                need(SignedPopulationQueue.candidateOnly(true,p,exact,true)==null);
                need(SignedPopulationQueue.reviewedProposalOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedWeedleOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedCleffaOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedChinglingOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedHoothootOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedLaterMapOnly(true,p,exact,true,true)==null);
                need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,legacy,true,true,true)==null);
                need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,later,true,true,true)==null);
                need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,exact,true,false,true)==null);
                need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,exact,true,true,false)==null);
                if(site.hoverProposal()||site.newCommercialProposal()||site==SignedPopulationSite.MORAINE_STARLY_F027||site==SignedPopulationSite.HANGINGWATER_HOOTHOOT_F013||site.pidgeyProposal()||site.rattataProposal()){
                    need(!exact.valid()&&SignedPopulationFinalMap.localPin(site)==null);
                    need(SignedPopulationQueue.reviewedFinalMapOnly(true,p,exact,true,true,true)==null);
                    continue;
                }
                need(exact.valid()&&exact.header().contains("ORIGINS-SIGNED-POP-V3")&&!legacy.header().equals(exact.header()));
                if(later.valid())need(!later.header().equals(exact.header()));
                if(site==SignedPopulationSite.RUSHWATER_F059)SignedPopulationIdentityFence.provision(p,exact,true);
                SignedPopulationJournal.provision(p,exact,true);
                try(var wrong=SignedPopulationJournal.open(p,legacy,true)){throw new AssertionError("old journal "+wrong);}
                catch(IOException expected){n++;}
                if(later.valid()){
                    try(var wrong=SignedPopulationJournal.open(p,later,true)){throw new AssertionError("V2 journal "+wrong);}
                    catch(IOException expected){n++;}
                }
                var q=SignedPopulationQueue.reviewedFinalMapOnly(true,p,exact,true,true,true);
                await(q::available);
                var t=q.submit(108,116,new UUID(2,site.ordinal()+1),new UUID(3,site.ordinal()+1));
                need(t!=null);await(()->q.status(t)==SignedPopulationQueue.Phase.READY);
                need(q.claim(t,116)&&q.commit(t,116,t.original.entity(),t.original.pokemon()));
                q.requestClose();await(q::workerStopped);
                need(q.status(t)==SignedPopulationQueue.Phase.BOUND);
                try(var wrong=SignedPopulationRetainedOriginal.openReviewedFinalMap(p,deploy,world,site,true,true,false,true)){
                    throw new AssertionError("missing map review "+wrong);
                }catch(IOException expected){n++;}
                try(var wrong=SignedPopulationRetainedOriginal.openReviewedFinalMap(p,deploy,world,site,true,true,true,false)){
                    throw new AssertionError("missing site review "+wrong);
                }catch(IOException expected){n++;}
                try(var held=SignedPopulationRetainedOriginal.openReviewedFinalMap(p,deploy,world,site,true,true,true,true)){
                    need(held.finalMap()&&!held.laterMap()&&held.matchesOriginal(t.original.entity(),t.original.pokemon(),116));
                    need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,held,null)==SignedPopulationLiveInspection.State.REFUSED);
                }
                if(site.cleffaProposal()){
                    try(var b=CleffaBoundSpecimen.openReviewedFinal(p,deploy,world,true,true,true,true)){
                        need(b.finalMap()&&b.matches(deploy,world,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,site.region,116));
                        need(!b.matches(deploy,world,t.original.entity(),t.original.pokemon(),site.archive,site.region,116));
                    }
                }
                if(site.chinglingProposal()){
                    try(var b=ChinglingBoundSpecimen.openReviewedFinal(p,deploy,world,true,true,true,true)){
                        need(b.finalMap()&&b.matches(deploy,world,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,site.region,116));
                        need(!b.matches(deploy,world,t.original.entity(),t.original.pokemon(),site.archive,site.region,116));
                    }
                }
                if(site.weedleProposal()){
                    try(var b=WeedleFinalBoundSpecimen.openReviewedFinal(p,deploy,world,true,true,true,true)){
                        need(b.finalMap()&&b.matches(deploy,world,t.original.entity(),t.original.pokemon(),SignedPopulationFinalMap.ARCHIVE,site.region,116));
                        need(!b.matches(deploy,world,t.original.entity(),t.original.pokemon(),site.archive,site.region,116));
                    }
                }
                try(var f=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(p,legacy))){
                    need(f.denies(site));need(!f.burn(site,new SignedPopulationJournal.Original(120,new UUID(5,site.ordinal()+1),new UUID(6,site.ordinal()+1))));
                }
            }
        }finally{
            try(var files=Files.walk(root)){for(var p:files.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" exact final map V3, old-map rejection, separate review and shared fleet cases passed");
    }
}
