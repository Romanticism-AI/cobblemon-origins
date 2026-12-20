package origins.population.signed;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.Arrays;
import java.util.Comparator;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.function.BooleanSupplier;
import static origins.population.signed.SignedPopulationSite.RUSHWATER_F059;
import static origins.population.signed.SignedPopulationSite.FROSTPINE_F028;
import static origins.population.signed.SignedPopulationSite.EMBER_F078;

final class SignedPopulationJournalTest {
    private static int n;
    private static final UUID DEPLOYMENT=id(1),WORLD=id(2),ENTITY=id(3),POKEMON=id(4);
    private static final long T=1L<<34;
    private static final SignedPopulationJournal.Key KEY=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,RUSHWATER_F059);
    private static final SignedPopulationJournal.Key FROST=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,FROSTPINE_F028);
    private static UUID id(int n){return new UUID(9,n);}
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(n+1));n++;}
    private static void waitFor(BooleanSupplier b)throws InterruptedException{
        long end=System.nanoTime()+5_000_000_000L;
        while(!b.getAsBoolean()&&System.nanoTime()<end)Thread.sleep(3);
        need(b.getAsBoolean());
    }
    private static void refuses(Path path,SignedPopulationJournal.Key key)throws IOException {
        try(var r=SignedPopulationJournal.open(path,key,true)){throw new AssertionError("unexpected private journal "+r.available());}
        catch(IOException expected){need(true);}
    }
    public static void main(String[] args)throws IOException,InterruptedException{
        if(args.length==3){
            var scope=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,SignedPopulationSite.valueOf(args[2]));
            try(var j=SignedPopulationJournal.open(Path.of(args[1]),scope,true)){
                need(j.phase().name().equals(args[0])&&j.original().entity().equals(ENTITY));
                need(!j.reserve(new SignedPopulationJournal.Original(T+8,ENTITY,POKEMON)));
            }
            return;
        }
        var temp=Files.createTempDirectory(Path.of("."),"signed-population-",
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var path=temp.resolve("pending");
            var bound=temp.resolve("bound");
            need(KEY.valid()&&RUSHWATER_F059.region.length()==64&&RUSHWATER_F059.bed.x()==933);
            need(SignedPopulationQueue.candidateOnly(false,null,null,false)==null);
            refuses(path,KEY);
            var q=SignedPopulationQueue.candidateOnly(true,path,KEY,true);
            need(q!=null);waitFor(q::workerStopped);need(!Files.exists(path));
            SignedPopulationJournal.provision(path,KEY,true);
            refuses(path,new SignedPopulationJournal.Key(DEPLOYMENT,id(5),RUSHWATER_F059));
            try{SignedPopulationJournal.provision(path,KEY,true);throw new AssertionError("overwrote signed journal");}
            catch(IOException expected){need(true);}
            try(var j=SignedPopulationJournal.open(path,KEY,true)){refuses(path,KEY);need(j.phase()==SignedPopulationJournal.Phase.EMPTY);}
            var p=SignedPopulationQueue.candidateOnly(true,path,KEY,true);waitFor(p::available);
            need(p.attachOnce()&&!p.attachOnce()&&p.submit(T,T+5,ENTITY,POKEMON)==null&&p.submit(T,T+25,ENTITY,POKEMON)==null);
            var expired=p.submit(T,T+8,ENTITY,POKEMON);need(expired!=null);
            waitFor(()->p.status(expired)==SignedPopulationQueue.Phase.READY);
            need(!p.claim(expired,T+7));
            need(!p.claim(expired,T+9)&&p.status(expired)==SignedPopulationQueue.Phase.FENCED);
            need(!p.claim(expired,T+8)&&p.submit(T+9,T+18,id(8),id(9))==null);
            p.requestClose();waitFor(p::workerStopped);
            need(restart(path,"PENDING",KEY));
            var closed=SignedPopulationQueue.candidateOnly(true,path,KEY,true);
            Thread.sleep(20);need(!closed.available()&&closed.submit(T+9,T+18,ENTITY,POKEMON)==null);
            closed.requestClose();waitFor(closed::workerStopped);
            SignedPopulationJournal.provision(bound,KEY,true);
            var b=SignedPopulationQueue.candidateOnly(true,bound,KEY,true);waitFor(b::available);
            var t=b.submit(T,T+10,ENTITY,POKEMON);need(t!=null);
            waitFor(()->b.status(t)==SignedPopulationQueue.Phase.READY);
            need(b.claim(t,T+10)&&!b.claim(t,T+10));
            need(!b.commit(t,T+11,ENTITY,POKEMON)&&!b.commit(t,T+10,id(9),POKEMON));
            need(b.commit(t,T+10,ENTITY,POKEMON));
            b.fence(t);b.requestClose();waitFor(b::workerStopped);
            need(b.status(t)==SignedPopulationQueue.Phase.BOUND&&restart(bound,"BOUND",KEY));
            byte[] clean=Files.readAllBytes(bound);
            try(var j=SignedPopulationJournal.open(bound,KEY,true)){
                need(j.original().pokemon().equals(POKEMON)&&j.original().savedTick()==T+10
                    &&j.phase()==SignedPopulationJournal.Phase.BOUND);
                need(!j.bind(j.original())&&!j.reserve(j.original()));
            }
            need(Arrays.equals(clean,Files.readAllBytes(bound)));
            Files.writeString(bound,"P torn",java.nio.file.StandardOpenOption.APPEND);
            refuses(bound,KEY);
            var legacy=temp.resolve("gustbreak-pop-v1");
            String header="GUSTPOP1 "+WORLD+" 7b8c0e5a19a17929f087ffee0e38fb4bf10ac44a06a2ddd0fcb4367d0b3963f9";
            var crc=new java.util.zip.CRC32C();
            crc.update(header.getBytes(java.nio.charset.StandardCharsets.US_ASCII));
            Files.writeString(legacy,header+" "+Long.toHexString(crc.getValue())+"\n");
            Files.setPosixFilePermissions(legacy,PosixFilePermissions.fromString("rw-------"));
            byte[] old=Files.readAllBytes(legacy);
            refuses(legacy,KEY);
            need(Arrays.equals(old,Files.readAllBytes(legacy)));
            frostpine(temp,path);ember(temp);
            var swapped=temp.resolve("swap");
            SignedPopulationJournal.provision(swapped,KEY,true);
            try(var open=SignedPopulationJournal.open(swapped,KEY,true)){
                var oldPath=temp.resolve("replaced");
                Files.move(swapped,oldPath);
                SignedPopulationJournal.provision(swapped,KEY,true);
                need(!open.reserve(new SignedPopulationJournal.Original(T,ENTITY,POKEMON))&&!open.available());
            }
        }finally{
            try(var walk=Files.walk(temp)){for(var f:walk.sorted(Comparator.reverseOrder()).toList())Files.deleteIfExists(f);}
        }
        System.out.println(n+" signed Rushwater, Frostpine and Ember one-shot namespace, expiry, fsync and restart assertions passed");
    }
    private static void frostpine(Path dir,Path rushPending)throws IOException,InterruptedException{
        need(FROST.valid()&&FROSTPINE_F028.level==3&&FROSTPINE_F028.realm==1);
        need(FROSTPINE_F028.species.equals("cobblemon:swinub")&&!FROSTPINE_F028.region.equals(RUSHWATER_F059.region));
        need(!FROSTPINE_F028.legacyPresent(name->false));
        for(var n:new String[]{"owhe_gate","owhe_spent","owhe_result","owhe_request","owzw_on","owzw_spawn","owzw_epoch"}){
            need(FROSTPINE_F028.legacyPresent(n::equals));
            need(!RUSHWATER_F059.legacyPresent(n::equals));
        }
        need(RUSHWATER_F059.legacyPresent("owhr_gate"::equals)&&!FROSTPINE_F028.legacyPresent("owhr_gate"::equals));
        byte[] old=Files.readAllBytes(rushPending);
        refuses(rushPending,FROST);
        need(Arrays.equals(old,Files.readAllBytes(rushPending)));
        var pending=dir.resolve("frostpine-pending");
        SignedPopulationJournal.provision(pending,FROST,true);
        var q=SignedPopulationQueue.candidateOnly(true,pending,FROST,true);waitFor(q::available);
        var t=q.submit(T,T+8,ENTITY,POKEMON);need(t!=null);
        waitFor(()->q.status(t)==SignedPopulationQueue.Phase.READY);
        need(!q.claim(t,T+9));q.requestClose();waitFor(q::workerStopped);
        need(restart(pending,"PENDING",FROST));
        refuses(pending,KEY);
        var bound=dir.resolve("frostpine-bound");
        SignedPopulationJournal.provision(bound,FROST,true);
        try(var j=SignedPopulationJournal.open(bound,FROST,true)){
            var o=new SignedPopulationJournal.Original(T+10,ENTITY,POKEMON);
            need(j.reserve(o)&&!j.bind(new SignedPopulationJournal.Original(T+10,POKEMON,ENTITY))&&j.bind(o));
        }
        need(restart(bound,"BOUND",FROST));
        refuses(bound,KEY);
    }
    private static void ember(Path dir)throws IOException,InterruptedException{
        var site=EMBER_F078;
        var key=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,site);
        need(key.valid()&&site.level==2&&site.realm==3&&site.species.equals("cobblemon:numel"));
        need(site.footing(site.stand).equals("minecraft:tuff")&&site.footing(site.bed).equals("minecraft:blackstone"));
        for(int x=-1010;x<=-1008;x++)for(int z=629;z<=631;z++)
            need(site.footing(new SignedPopulationSite.Feet(x,87,z)).equals(x==-1010?"minecraft:basalt":"minecraft:blackstone"));
        need(site.footing(new SignedPopulationSite.Feet(-1011,87,630))==null);
        need(site.footing(new SignedPopulationSite.Feet(-1010,86,630))==null);
        for(var n:new String[]{"owhb_gate","owhb_spent","owhb_result","owhb_request"}){
            need(site.legacyPresent(n::equals)&&!FROSTPINE_F028.legacyPresent(n::equals)&&!RUSHWATER_F059.legacyPresent(n::equals));
        }
        need(!site.legacyPresent("owhe_gate"::equals)&&!site.legacyPresent("owhr_gate"::equals));
        refuses(dir.resolve("frostpine-bound"),key);refuses(dir.resolve("pending"),key);
        var bound=dir.resolve("ember-bound");
        SignedPopulationJournal.provision(bound,key,true);
        refuses(bound,FROST);refuses(bound,KEY);
        var q=SignedPopulationQueue.candidateOnly(true,bound,key,true);waitFor(q::available);
        var t=q.submit(T,T+6,ENTITY,POKEMON);need(t!=null);waitFor(()->q.status(t)==SignedPopulationQueue.Phase.READY);
        need(q.claim(t,T+6)&&q.commit(t,T+6,ENTITY,POKEMON));q.requestClose();waitFor(q::workerStopped);
        need(restart(bound,"BOUND",key));
    }
    private static boolean restart(Path path,String state,SignedPopulationJournal.Key scope)throws IOException,InterruptedException{
        var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
            "-ea","-cp",System.getProperty("java.class.path"),SignedPopulationJournalTest.class.getName(),
            state,path.toAbsolutePath().toString(),scope.site().name()).inheritIO().start();
        if(!child.waitFor(15,TimeUnit.SECONDS)){child.destroyForcibly();throw new AssertionError("child stalled");}
        return child.exitValue()==0;
    }
}
