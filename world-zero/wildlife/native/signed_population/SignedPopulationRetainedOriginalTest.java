package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Comparator;
import java.util.UUID;

/** Real scratch B/fleet locks and cross-site refusal; never a native actor or event. */
public final class SignedPopulationRetainedOriginalTest {
    static int n;
    static UUID id(int x){return new UUID(8,x);}
    static void need(boolean value){n++;if(!value)throw new AssertionError("case "+n);}
    static void refuse(Path p,UUID deployment,UUID world,SignedPopulationSite site,boolean requested,boolean reviewed)throws IOException{
        try(var x=SignedPopulationRetainedOriginal.openPrivate(p,deployment,world,site,requested,reviewed)){
            throw new AssertionError("unreviewed retained proof "+x);}
        catch(IOException expected){n++;}
    }
    public static void main(String[] args)throws Exception{
        need(SignedPopulationLiveInspection.inspectPrivate(false,null,null,null,null,null)==SignedPopulationLiveInspection.State.REFUSED);
        need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,null,null)==SignedPopulationLiveInspection.State.REFUSED);
        var root=Files.createTempDirectory("origins-retained-live-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            int count=0;
            for(var site:SignedPopulationSite.values()){
                if(site.proposalOnly())continue; // proposal gate has its own separate fixture
                count++;
                Path p=root.resolve(site.id); // all sites share one retained-world fleet
                var key=new SignedPopulationJournal.Key(id(1),id(2),site);
                var original=new SignedPopulationJournal.Original((1L<<34)+count,id(10+count),id(20+count));
                if(count==1)SignedPopulationIdentityFence.provision(p,key,true);
                SignedPopulationJournal.provision(p,key,true);
                var scope=SignedPopulationIdentityFence.scope(p,key);
                refuse(p,id(1),id(2),site,true,true);
                try(var j=SignedPopulationJournal.open(p,key,true)){need(j.reserve(original));}
                try(var f=SignedPopulationIdentityFence.open(scope)){need(f.burn(site,original));}
                refuse(p,id(1),id(2),site,true,true);
                try(var j=SignedPopulationJournal.open(p,key,true)){need(j.bind(original));}
                refuse(p,id(1),id(2),site,false,true);refuse(p,id(1),id(2),site,true,false);
                refuse(p,id(1),id(3),site,true,true);
                for(var wrong:SignedPopulationSite.values())if(wrong!=site)refuse(p,id(1),id(2),wrong,true,true);
                var held=SignedPopulationRetainedOriginal.openPrivate(p,id(1),id(2),site,true,true);
                try(held){
                    long t=original.savedTick();
                    need(held.matchesScope(id(1),id(2),site,scope.canonicalFile(),t));
                    need(!held.matchesScope(id(1),id(2),site,scope.canonicalFile(),t-1));
                    need(!held.matchesScope(id(1),id(2),site,p,t));
                    need(!held.matchesScope(id(3),id(2),site,scope.canonicalFile(),t));
                    need(!held.matchesScope(id(1),id(3),site,scope.canonicalFile(),t));
                    need(held.matchesOriginal(original.entity(),original.pokemon(),t));
                    need(!held.matchesOriginal(original.pokemon(),original.entity(),t));
                    need(!held.matchesOriginal(original.entity(),id(99),t));
                    need(!held.matchesOriginal(original.entity(),original.pokemon(),t-1));
                    need(held.boundSavedTick()==t&&held.entityLookup().equals(original.entity())&&held.site()==site);
                    refuse(p,id(1),id(2),site,true,true); // locked until this worker closes
                    need(SignedPopulationLiveInspection.inspectPrivate(true,null,null,null,held,null)==SignedPopulationLiveInspection.State.REFUSED);
                }
                need(!held.matchesOriginal(original.entity(),original.pokemon(),original.savedTick()));
                try(var reopened=SignedPopulationRetainedOriginal.openPrivate(p,id(1),id(2),site,true,true)){
                    need(reopened.matchesOriginal(original.entity(),original.pokemon(),original.savedTick()));
                }
            }
        }finally{
            try(var paths=Files.walk(root)){for(var p:paths.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}
        }
        System.out.println(n+" four-site retained B/fleet lock, scope, resume and closed native inspection assertions passed");
    }
}
