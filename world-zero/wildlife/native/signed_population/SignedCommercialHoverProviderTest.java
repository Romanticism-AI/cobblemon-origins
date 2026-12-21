package origins.population.signed;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;
public final class SignedCommercialHoverProviderTest {
    private static int n;
    private static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
    public static void main(String[] args)throws Exception{
        var s=SignedPopulationSite.WHITEOUT_VANILLITE_F030;
        var d=new UUID(1,1);var w=new UUID(1,2);
        var root=Files.createTempDirectory("origins-stock-hover-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var p=root.resolve("vanillite");
            var k=new SignedPopulationJournal.Key(d,w,s,false,false,false,true);
            need(s.hoverProposal()&&!s.newCommercialProposal()&&s.proposalOnly()&&k.valid());
            need(!new SignedPopulationJournal.Key(d,w,s).valid());
            need(SignedPopulationQueue.reviewedCommercialMapOnly(true,p,k,true,true,true)==null);
            need(SignedPopulationQueue.reviewedNewCommercialProposalOnly(true,p,k,true,true,true,true)==null);
            need(SignedPopulationQueue.reviewedCommercialHoverOnly(true,p,k,true,true,true,true,false)==null);
            need(SignedPopulationQueue.reviewedCommercialHoverOnly(true,p,k,true,true,false,true,true)==null);
            need(SignedPopulationQueue.reviewedCommercialHoverOnly(true,p,k,true,true,true,false,true)==null);
            need(SignedPopulationQueue.reviewedCommercialHoverOnly(true,p,k,true,false,true,true,true)==null);
            need(SignedPopulationQueue.reviewedCommercialHoverOnly(true,p,k,false,true,true,true,true)==null);
            var b=s.bed;
            need(s.positionedHoverBox(b.x()+.2,b.y(),b.z()+.2,b.x()+.8,b.y()+.9,b.z()+.8,false));
            need(!s.positionedHoverBox(b.x()+.2,b.y(),b.z()+.2,b.x()+.8,b.y()+.9,b.z()+.8,true));
            need(s.positionedHoverBox(b.x()+.2,b.y()+.5,b.z()+.2,b.x()+.8,b.y()+1.4,b.z()+.8,true));
            need(!s.positionedHoverBox(b.x()+.2,b.y()+.5,b.z()+.2,b.x()+.8,b.y()+1.4,b.z()+.8,false));
            need(!s.positionedHoverBox(b.x()+.2,b.y()+1.2,b.z()+.2,b.x()+.8,b.y()+2.1,b.z()+.8,true));
            need(SignedPopulationManagedRun.startHover(true,null,null,null,6)==null);
            SignedPopulationIdentityFence.provision(p,k,true);SignedPopulationJournal.provision(p,k,true);
            var q=SignedPopulationQueue.reviewedCommercialHoverOnly(true,p,k,true,true,true,true,true);
            long end=System.nanoTime()+5_000_000_000L;
            while(!q.available()&&System.nanoTime()<end)Thread.sleep(3);need(q.available());
            var t=q.submit(100,110,new UUID(2,1),new UUID(3,1));need(t!=null);
            end=System.nanoTime()+5_000_000_000L;while(q.status(t)!=SignedPopulationQueue.Phase.READY&&System.nanoTime()<end)Thread.sleep(3);
            need(q.claim(t,110)&&q.commit(t,110,t.original.entity(),t.original.pokemon()));q.requestClose();
            end=System.nanoTime()+5_000_000_000L;while(!q.workerStopped()&&System.nanoTime()<end)Thread.sleep(3);need(q.status(t)==SignedPopulationQueue.Phase.BOUND);
            try(var denied=NewCommercialBoundSpecimen.openReviewed(p,d,w,"F030",true,true,true,true,true)){
                throw new AssertionError("ground provider read hover site "+denied);
            }catch(IOException expected){n++;}
            try(var denied=HoverCommercialBoundSpecimen.openReviewed(p,d,w,"F030",true,true,true,true,true,false)){
                throw new AssertionError("missing stock hover review "+denied);
            }catch(IOException expected){n++;}
            try(var exact=HoverCommercialBoundSpecimen.openReviewed(p,d,w,"F030",true,true,true,true,true,true)){
                need(exact.matches(d,w,"F030",t.original.entity(),t.original.pokemon(),SignedPopulationCommercialMap.ARCHIVE,s.region,110));
                need(!exact.matches(d,w,"F064",t.original.entity(),t.original.pokemon(),SignedPopulationCommercialMap.ARCHIVE,s.region,110));
                need(!exact.matches(d,w,"F030",t.original.entity(),t.original.pokemon(),SignedPopulationCurrentMap.ARCHIVE,s.region,110));
            }
            var h=(SignedPopulationLiveInspection.PrivateHost)(a,c,e,f,g)->null;
            need(!h.approvedCommercialHoverSpecies(null,null,null,null,0));
            need(SignedPopulationLiveInspection.State.ORIGINAL_HOVER_PENDING!=SignedPopulationLiveInspection.State.ORIGINAL_HOVER_VISIBLE);
        }finally{try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
        System.out.println(n+" stock-grounded Vanillite initial identity, exact separate hover scope, distinct natural readback and refusal assertions passed");
    }
}
