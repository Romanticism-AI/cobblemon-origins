package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;

public final class SignedPopulationLateMapTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier x)throws InterruptedException{
        long until=System.nanoTime()+5_000_000_000L;
        while(!x.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        need(x.getAsBoolean());
    }
    public static void main(String[] args)throws Exception{
        var root=Files.createTempDirectory("origins-late-map-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            for(var site:SignedPopulationSite.values()){
                var legacy=new SignedPopulationJournal.Key(new UUID(1,1),new UUID(1,2),site);
                var later=new SignedPopulationJournal.Key(legacy.deployment(),legacy.retainedWorld(),site,true);
                var p=root.resolve(site.name()+"-late");
                need(legacy.valid()!= (site.newCommercialProposal()||site.hoverProposal()));
                need(SignedPopulationQueue.candidateOnly(true,p,later,true)==null);
                need(SignedPopulationQueue.reviewedLaterMapOnly(true,p,later,true,false)==null);
                need(SignedPopulationQueue.reviewedLaterMapOnly(true,p,legacy,true,true)==null);
                if(site.proposalOnly()){
                    need(!later.valid()&&SignedPopulationLateMap.localPin(site)==null);
                    need(SignedPopulationQueue.reviewedLaterMapOnly(true,p,later,true,true)==null);
                    continue;
                }
                need(later.valid()&&!legacy.header().equals(later.header()));
                need(later.header().contains(SignedPopulationLateMap.ARCHIVE));
                if(site==SignedPopulationSite.RUSHWATER_F059)SignedPopulationIdentityFence.provision(p,later,true);
                SignedPopulationJournal.provision(p,later,true);
                try(var wrong=SignedPopulationJournal.open(p,legacy,true)){
                    throw new AssertionError("cross-map journal reused "+wrong);
                }catch(IOException expected){n++;}
                var q=SignedPopulationQueue.reviewedLaterMapOnly(true,p,later,true,true);
                await(q::available);
                var t=q.submit(100,108,new UUID(2,site.ordinal()+1),new UUID(3,site.ordinal()+1));
                need(t!=null);await(()->q.status(t)==SignedPopulationQueue.Phase.READY);
                need(q.claim(t,108)&&q.commit(t,108,t.original.entity(),t.original.pokemon()));
                q.requestClose();await(q::workerStopped);
                need(q.status(t)==SignedPopulationQueue.Phase.BOUND);
                try(var wrong=SignedPopulationRetainedOriginal.openPrivate(p,later.deployment(),later.retainedWorld(),site,true,true)){
                    throw new AssertionError("legacy reader admitted later map "+wrong);
                }catch(IOException expected){n++;}
                try(var wrong=SignedPopulationRetainedOriginal.openReviewedLaterMap(p,later.deployment(),later.retainedWorld(),site,true,true,false)){
                    throw new AssertionError("unreviewed map admitted "+wrong);
                }catch(IOException expected){n++;}
                try(var held=SignedPopulationRetainedOriginal.openReviewedLaterMap(p,later.deployment(),later.retainedWorld(),site,true,true,true)){
                    need(held.laterMap()&&held.matchesOriginal(t.original.entity(),t.original.pokemon(),108));
                    need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,held,null)==SignedPopulationLiveInspection.State.REFUSED);
                }
                // A differently pinned V1 site cannot burn the shared site budget again.
                var alternate=root.resolve(site.name()+"-original");
                SignedPopulationJournal.provision(alternate,legacy,true);
                need(SignedPopulationIdentityFence.scope(alternate,legacy).equals(SignedPopulationIdentityFence.scope(p,later)));
                try(var fleet=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(alternate,legacy))){
                    need(fleet.denies(site));
                    need(!fleet.burn(site,new SignedPopulationJournal.Original(109,new UUID(4,site.ordinal()+1),new UUID(5,site.ordinal()+1))));
                }
                var old=SignedPopulationQueue.candidateOnly(true,alternate,legacy,true);
                old.requestClose();await(old::workerStopped);
                need(!old.available());
            }
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" exact later-map compatibility, closed admission, cross-map journal and retained fleet cases passed");
    }
}
