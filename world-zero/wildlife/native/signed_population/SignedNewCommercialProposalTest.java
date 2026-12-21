package origins.population.signed;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
import java.util.function.BooleanSupplier;
public final class SignedNewCommercialProposalTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static void await(BooleanSupplier x)throws InterruptedException{
        long end=System.nanoTime()+5_000_000_000L;
        while(!x.getAsBoolean()&&System.nanoTime()<end)Thread.sleep(3);
        need(x.getAsBoolean());
    }
    public static void main(String[]args)throws Exception{
        var root=Files.createTempDirectory("origins-new-commercial-proposals-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        var d=new UUID(1,1);var w=new UUID(1,2);int count=0;
        try{
            for(var s:SignedPopulationSite.values()){
                var p=root.resolve(s.name());var key=new SignedPopulationJournal.Key(d,w,s,false,false,false,true);
                if(!s.newCommercialProposal()){
                    need(SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,key,true,true,true,true)==null);continue;
                }
                count++;need(s.proposalOnly()&&key.valid());need(!new SignedPopulationJournal.Key(d,w,s).valid());
                need(!new SignedPopulationJournal.Key(d,w,s,true,false,false,false).valid());
                need(!new SignedPopulationJournal.Key(d,w,s,false,true,false,false).valid());
                need(!new SignedPopulationJournal.Key(d,w,s,false,false,true,false).valid());
                need(SignedPopulationQueue.reviewedCommercialMapOnly(true,p,key,true,true,true)==null);
                need(SignedPopulationQueue.candidateOnly(true,p,key,true)==null);
                need(SignedPopulationQueue.reviewedProposalOnly(true,p,key,true,true)==null);
                need(SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,key,false,true,true,true)==null);
                need(SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,key,true,false,true,true)==null);
                need(SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,key,true,true,false,true)==null);
                need(SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,key,true,true,true,false)==null);
                need(s.minParticipantLevel()==s.level&&s.retreat().size()>=16&&s.ray().size()>=14);
                var bed=s.bed;
                need(s.bodyContained(bed.x()+.25,bed.y(),bed.z()+.25,bed.x()+.75,bed.y()+.5,bed.z()+.75));
                need(!s.bodyContained(bed.x(),bed.y(),bed.z(),bed.x()+1,bed.y()+1,bed.z()+1));
                if(count==1)SignedPopulationIdentityFence.provision(p,key,true);
                SignedPopulationJournal.provision(p,key,true);
                var q=SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,key,true,true,true,true);
                await(q::available);
                var t=q.submit(100,110,new UUID(2,count),new UUID(3,count));need(t!=null);
                await(()->q.status(t)==SignedPopulationQueue.Phase.READY);
                need(q.claim(t,110)&&q.commit(t,110,t.original.entity(),t.original.pokemon()));
                q.requestClose();await(q::workerStopped);
                need(q.status(t)==SignedPopulationQueue.Phase.BOUND);
                try(var denied=CommercialBoundSpecimen.openReviewed(p,d,w,s.family,true,true,true,true)){
                    throw new AssertionError("old V5 roster holder admitted new proposal "+denied);
                }catch(IOException expected){n++;}
                try(var denied=NewCommercialBoundSpecimen.openReviewed(p,d,w,s.family,true,true,true,false,true)){
                    throw new AssertionError("missing grounded species review "+denied);
                }catch(IOException expected){n++;}
                try(var exact=NewCommercialBoundSpecimen.openReviewed(p,d,w,s.family,true,true,true,true,true)){
                    need(exact.matches(d,w,s.family,t.original.entity(),t.original.pokemon(),SignedPopulationCommercialMap.ARCHIVE,s.region,110));
                    need(!exact.matches(d,w,"F030",t.original.entity(),t.original.pokemon(),SignedPopulationCommercialMap.ARCHIVE,s.region,110));
                    need(!exact.matches(d,w,s.family,t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,s.region,110));
                }
            }
            need(count==3);
            // No ground-provider workaround or unreviewed hover insertion.
            try(var denied=NewCommercialBoundSpecimen.openReviewed(root.resolve("vanillite"),d,w,"F030",true,true,true,true,true)){
                throw new AssertionError("floating-only species admitted ground provider "+denied);
            }catch(IOException expected){n++;}
        }finally{try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
        System.out.println(n+" separate three grounded commercial proposal, no hover workaround, durable identity and historical rejection assertions passed");
    }
}
