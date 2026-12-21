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
import static origins.population.signed.SignedPopulationSite.ICEWASH_F008;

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
            if(args[0].equals("DEFEAT")){
                var same=new SignedPopulationBoundDefeat.Claim(DEPLOYMENT,WORLD,ENTITY,POKEMON,id(200),id(201),id(202),T+16);
                refusesDefeat(Path.of(args[1]),same,true,true);return;
            }
            if(args[0].equals("FLEET")){
                var q=SignedPopulationQueue.candidateOnly(true,Path.of(args[1]),scope,true);waitFor(q::available);
                var t=q.submit(T+30,T+36,id(16),id(15));need(t!=null);
                waitFor(()->q.status(t)==SignedPopulationQueue.Phase.FENCED);
                q.requestClose();waitFor(q::workerStopped);return;
            }
            try(var j=SignedPopulationJournal.open(Path.of(args[1]),scope,true)){
                need(j.phase().name().equals(args[0])&&j.original().entity().equals(ENTITY));
                need(!j.reserve(new SignedPopulationJournal.Original(T+8,ENTITY,POKEMON)));
            }
            return;
        }
        var temp=Files.createTempDirectory(Path.of("."),"signed-population-",
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
        try{
            var path=scopeFile(temp,"pending","pending");
            var bound=scopeFile(temp,"bound","bound");
            need(KEY.valid()&&RUSHWATER_F059.region.length()==64&&RUSHWATER_F059.bed.x()==933);
            need(SignedPopulationQueue.candidateOnly(false,null,null,false)==null);
            refuses(path,KEY);
            var q=SignedPopulationQueue.candidateOnly(true,path,KEY,true);
            need(q!=null);waitFor(q::workerStopped);need(!Files.exists(path));
            SignedPopulationIdentityFence.provision(path,KEY,true);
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
            SignedPopulationIdentityFence.provision(bound,KEY,true);
            SignedPopulationJournal.provision(bound,KEY,true);
            var b=SignedPopulationQueue.candidateOnly(true,bound,KEY,true);waitFor(b::available);
            var t=b.submit(T,T+10,ENTITY,POKEMON);need(t!=null);
            waitFor(()->b.status(t)==SignedPopulationQueue.Phase.READY);
            need(b.claim(t,T+10)&&!b.claim(t,T+10));
            need(!b.commit(t,T+11,ENTITY,POKEMON)&&!b.commit(t,T+10,id(9),POKEMON));
            need(b.commit(t,T+10,ENTITY,POKEMON));
            b.fence(t);b.requestClose();waitFor(b::workerStopped);
            need(b.status(t)==SignedPopulationQueue.Phase.BOUND&&restart(bound,"BOUND",KEY));
            for(var notBound:new Path[]{path,bound}){
                try(var rejected=RushwaterBoundOriginal.openPrivate(notBound,DEPLOYMENT,WORLD,true,notBound==path)){
                    throw new AssertionError("pending or unreviewed melee scope armed: "+rejected);
                }catch(IOException expected){need(true);}
            }
            var melee=RushwaterBoundOriginal.openPrivate(bound,DEPLOYMENT,WORLD,true,true);
            try(melee){
                need(melee.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+10,T+10));
                need(!melee.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+10,T+9));
                need(!melee.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+9,T+11));
                need(!melee.matches(DEPLOYMENT,id(9),ENTITY,POKEMON,T+10,T+11));
                need(!melee.matches(DEPLOYMENT,WORLD,POKEMON,ENTITY,T+10,T+11));
                refuses(bound,KEY);
            }
            need(!melee.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+10,T+11));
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
            frostpine(temp,path);ember(temp);icewash(temp);crossSite(temp);captureExclusion(temp);boundDefeat(temp);braceBinding(temp);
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
        System.out.println(n+" signed Rushwater, Frostpine, Ember and Icewash one-shot namespace, expiry, fsync and restart assertions passed");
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
        var pending=scopeFile(dir,"frostpine-pending","frostpine-pending");
        SignedPopulationIdentityFence.provision(pending,FROST,true);
        SignedPopulationJournal.provision(pending,FROST,true);
        var q=SignedPopulationQueue.candidateOnly(true,pending,FROST,true);waitFor(q::available);
        var t=q.submit(T,T+8,ENTITY,POKEMON);need(t!=null);
        waitFor(()->q.status(t)==SignedPopulationQueue.Phase.READY);
        need(!q.claim(t,T+9));q.requestClose();waitFor(q::workerStopped);
        need(restart(pending,"PENDING",FROST));
        refuses(pending,KEY);
        var bound=scopeFile(dir,"frostpine-bound","frostpine-bound");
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
        refuses(dir.resolve("frostpine-bound/frostpine-bound"),key);refuses(dir.resolve("pending/pending"),key);
        var bound=scopeFile(dir,"ember-bound","ember-bound");
        SignedPopulationIdentityFence.provision(bound,key,true);
        SignedPopulationJournal.provision(bound,key,true);
        refuses(bound,FROST);refuses(bound,KEY);
        var q=SignedPopulationQueue.candidateOnly(true,bound,key,true);waitFor(q::available);
        var t=q.submit(T,T+6,ENTITY,POKEMON);need(t!=null);waitFor(()->q.status(t)==SignedPopulationQueue.Phase.READY);
        need(q.claim(t,T+6)&&q.commit(t,T+6,ENTITY,POKEMON));q.requestClose();waitFor(q::workerStopped);
        need(restart(bound,"BOUND",key));
    }
    private static void icewash(Path dir)throws IOException,InterruptedException{
        var site=ICEWASH_F008;
        var key=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,site);
        need(key.valid()&&site.level==6&&site.realm==1&&site.species.equals("cobblemon:bergmite"));
        need(site.minParticipantLevel()==6&&FROSTPINE_F028.minParticipantLevel()==1);
        need(site.footing(site.stand).equals("minecraft:cobblestone")&&site.footing(site.bed).equals("minecraft:packed_ice"));
        need(site.retreat().size()==9&&site.ray().size()==8&&site.cover().material().equals("minecraft:cobblestone"));
        need(FROSTPINE_F028.retreat().isEmpty()&&EMBER_F078.ray().isEmpty()&&RUSHWATER_F059.cover()==null);
        for(var n:new String[]{"owcb_gate","owcb_spent","owcb_result","owcb_request"})
            need(site.legacyPresent(n::equals)&&!FROSTPINE_F028.legacyPresent(n::equals));
        need(!site.legacyPresent("owhe_gate"::equals)&&!site.legacyPresent("owhb_gate"::equals));
        refuses(dir.resolve("frostpine-bound/frostpine-bound"),key);refuses(dir.resolve("ember-bound/ember-bound"),key);
        var bound=scopeFile(dir,"icewash-bound","icewash-bound");
        SignedPopulationIdentityFence.provision(bound,key,true);
        SignedPopulationJournal.provision(bound,key,true);
        refuses(bound,FROST);refuses(bound,KEY);
        var q=SignedPopulationQueue.candidateOnly(true,bound,key,true);waitFor(q::available);
        var t=q.submit(T,T+7,ENTITY,POKEMON);need(t!=null);waitFor(()->q.status(t)==SignedPopulationQueue.Phase.READY);
        need(q.claim(t,T+7)&&q.commit(t,T+7,ENTITY,POKEMON));q.requestClose();waitFor(q::workerStopped);
        need(restart(bound,"BOUND",key));
    }
    private static Path scopeFile(Path dir,String folder,String name)throws IOException{
        return Files.createDirectory(dir.resolve(folder),
            PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))).resolve(name);
    }
    private static void crossSite(Path dir)throws IOException,InterruptedException{
        var rush=scopeFile(dir,"shared","rush");
        var frost=rush.resolveSibling("frost");
        var ember=rush.resolveSibling("ember");
        var ice=rush.resolveSibling("ice");
        var emberKey=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,EMBER_F078);
        var iceKey=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,ICEWASH_F008);
        SignedPopulationIdentityFence.provision(rush,KEY,true);
        try{SignedPopulationIdentityFence.provision(frost,FROST,true);throw new AssertionError("recreated a fleet");}
        catch(IOException expected){need(true);}
        for(var e:java.util.Map.of(rush,KEY,frost,FROST,ember,emberKey,ice,iceKey).entrySet())
            SignedPopulationJournal.provision(e.getKey(),e.getValue(),true);
        var q=SignedPopulationQueue.candidateOnly(true,rush,KEY,true);waitFor(q::available);
        var locked=SignedPopulationQueue.candidateOnly(true,frost,FROST,true);
        waitFor(locked::workerStopped);need(!locked.available());
        var t=q.submit(T,T+8,ENTITY,POKEMON);need(t!=null);waitFor(()->q.status(t)==SignedPopulationQueue.Phase.READY);
        need(!q.claim(t,T+9));q.requestClose();waitFor(q::workerStopped);
        need(restart(rush,"PENDING",KEY));
        // No native object is needed to uphold this fence: simulate controller loss/unload/reopen.
        for(var a:java.util.List.of(new UUID[]{ENTITY,id(10)},new UUID[]{id(11),POKEMON},new UUID[]{POKEMON,ENTITY})){
            var v=SignedPopulationQueue.candidateOnly(true,frost,FROST,true);waitFor(v::available);
            var duplicate=v.submit(T+10,T+18,a[0],a[1]);need(duplicate!=null);
            waitFor(()->v.status(duplicate)==SignedPopulationQueue.Phase.FENCED);
            v.requestClose();waitFor(v::workerStopped);
            try(var j=SignedPopulationJournal.open(frost,FROST,true)){need(j.phase()==SignedPopulationJournal.Phase.EMPTY);}
        }
        var scope=SignedPopulationIdentityFence.scope(ember,emberKey);
        // Crash between the durable identity burn and writing site P: scope is spent, P stays empty.
        try(var durable=SignedPopulationIdentityFence.open(scope)){
            need(durable.burn(EMBER_F078,new SignedPopulationJournal.Original(T+20,id(12),id(13))));
        }
        var burned=SignedPopulationQueue.candidateOnly(true,ember,emberKey,true);
        Thread.sleep(20);need(!burned.available());burned.requestClose();waitFor(burned::workerStopped);
        var fresh=SignedPopulationQueue.candidateOnly(true,ice,iceKey,true);waitFor(fresh::available);
        var correct=fresh.submit(T+20,T+28,id(14),id(15));need(correct!=null);
        waitFor(()->fresh.status(correct)==SignedPopulationQueue.Phase.READY);
        need(fresh.claim(correct,T+28)&&fresh.commit(correct,T+28,id(14),id(15)));
        fresh.requestClose();waitFor(fresh::workerStopped);need(fresh.status(correct)==SignedPopulationQueue.Phase.BOUND);
        var collision=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
            "-ea","-cp",System.getProperty("java.class.path"),SignedPopulationJournalTest.class.getName(),
            "FLEET",frost.toString(),"FROSTPINE_F028").inheritIO().start();
        if(!collision.waitFor(15,TimeUnit.SECONDS)){collision.destroyForcibly();throw new AssertionError("child stalled");}
        need(collision.exitValue()==0);
        try(var j=SignedPopulationJournal.open(frost,FROST,true)){need(j.phase()==SignedPopulationJournal.Phase.EMPTY);}
        Files.writeString(scope.canonicalFile(),"torn",java.nio.file.StandardOpenOption.APPEND);
        try(var torn=SignedPopulationIdentityFence.open(scope)){throw new AssertionError("accepted torn identity fence: "+torn);}
        catch(IOException expected){need(true);}
    }
    private static void captureExclusion(Path root)throws IOException,InterruptedException{
        var first=scopeFile(root,"capture-world","first");
        SignedPopulationIdentityFence.provision(first,KEY,true);
        var scope=SignedPopulationIdentityFence.scope(first,KEY);
        try(var f=SignedPopulationIdentityFence.open(scope)){
            for(var site:SignedPopulationSite.values()){
                need(f.burn(site,new SignedPopulationJournal.Original(T,id(100+2*site.ordinal()),id(101+2*site.ordinal()))));
            }
            try(var overlap=SignedPopulationCaptureExclusion.openPrivate(scope.canonicalFile(),DEPLOYMENT,WORLD,true)){
                throw new AssertionError("read lease overlapped writer: "+overlap);
            }catch(IOException expected){need(true);}
        }
        byte[] before=Files.readAllBytes(scope.canonicalFile());
        var capture=SignedPopulationCaptureExclusion.openPrivate(scope.canonicalFile(),DEPLOYMENT,WORLD,true);
        try(capture){
            for(var site:SignedPopulationSite.values()){
                need(!capture.omits(DEPLOYMENT,WORLD,scope.canonicalFile(),id(100+2*site.ordinal())));
                need(!capture.omits(DEPLOYMENT,WORLD,scope.canonicalFile(),id(101+2*site.ordinal())));
            }
            var defeat=new SignedPopulationDefeatEligibility.Scope(DEPLOYMENT,WORLD,scope.canonicalFile());
            for(var site:SignedPopulationSite.values()){
                var entity=id(100+2*site.ordinal());var mon=id(101+2*site.ordinal());
                need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,defeat,entity,id(198)));
                need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,defeat,id(198),mon));
                need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,defeat,mon,entity));
            }
            need(SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,defeat,id(198),id(199)));
            need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(null,defeat,id(198),id(199)));
            need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,null,id(198),id(199)));
            need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,defeat,null,id(199)));
            need(!SignedPopulationDefeatEligibility.bothNativeAliasesAbsent(capture,
                new SignedPopulationDefeatEligibility.Scope(DEPLOYMENT,id(90),scope.canonicalFile()),id(198),id(199)));
            need(capture.omits(DEPLOYMENT,WORLD,scope.canonicalFile(),id(198)));
            need(!capture.omits(DEPLOYMENT,id(90),scope.canonicalFile(),id(198)));
            need(!capture.omits(id(89),WORLD,scope.canonicalFile(),id(198)));
            need(!capture.omits(DEPLOYMENT,WORLD,first,id(198)));
            need(!capture.omits(DEPLOYMENT,WORLD,scope.canonicalFile(),null));
            try(var writer=SignedPopulationIdentityFence.open(scope)){throw new AssertionError("writer active: "+writer);}
            catch(IOException expected){need(true);}
        }
        need(!capture.omits(DEPLOYMENT,WORLD,scope.canonicalFile(),id(198)));
        need(Arrays.equals(before,Files.readAllBytes(scope.canonicalFile())));
        try(var wrong=SignedPopulationCaptureExclusion.openPrivate(scope.canonicalFile(),DEPLOYMENT,id(90),true)){
            throw new AssertionError("foreign fence opened: "+wrong);
        }catch(IOException expected){need(true);}
        try(var absent=SignedPopulationCaptureExclusion.openPrivate(scope.canonicalFile(),DEPLOYMENT,WORLD,false)){
            throw new AssertionError("unattested scope opened: "+absent);
        }catch(IOException expected){need(true);}
    }
    private static void boundDefeat(Path root)throws IOException,InterruptedException {
        var dir=scopeFile(root,"eventual-battle-proof","icewash");
        var k=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,ICEWASH_F008);
        var exact=new SignedPopulationBoundDefeat.Claim(DEPLOYMENT,WORLD,ENTITY,POKEMON,id(200),id(201),id(202),T+16);
        var wrongPokemon=new SignedPopulationBoundDefeat.Claim(DEPLOYMENT,WORLD,ENTITY,id(220),id(200),id(201),id(202),T+16);
        SignedPopulationIdentityFence.provision(dir,k,true);
        SignedPopulationJournal.provision(dir,k,true);
        var scope=SignedPopulationIdentityFence.scope(dir,k);
        var original=new SignedPopulationJournal.Original(T+16,ENTITY,POKEMON);
        refusesDefeat(dir,exact,false,true);
        refusesDefeat(dir,exact,true,false);
        refusesDefeat(dir,exact,true,true);
        var frost=dir.resolveSibling("frost");
        SignedPopulationJournal.provision(frost,FROST,true);
        try(var f=SignedPopulationJournal.open(frost,FROST,true)){need(f.reserve(original)&&f.bind(original));}
        refusesDefeat(frost,exact,true,true);
        try(var j=SignedPopulationJournal.open(dir,k,true)){need(j.reserve(original));}
        try(var durable=SignedPopulationIdentityFence.open(scope)){need(durable.burn(ICEWASH_F008,original));}
        refusesDefeat(dir,exact,true,true); // P plus fleet burn is not a positive native bind.
        try(var j=SignedPopulationJournal.open(dir,k,true)){need(j.bind(original));}
        refusesDefeat(dir,wrongPokemon,true,true);
        var wrongTick=new SignedPopulationBoundDefeat.Claim(DEPLOYMENT,WORLD,ENTITY,POKEMON,id(200),id(201),id(202),T+17);
        refusesDefeat(dir,wrongTick,true,true);
        // The actual Python entitlement sink refuses these six aliases. Rejection
        // must precede the one-shot on-disk marker, or a valid later victory is lost.
        UUID[] identities={POKEMON,id(200),id(201),id(202)};
        var spent=dir.resolveSibling("origins-split-ice-wash-f008-defeat-consumed.v1");
        for(int a=0;a<identities.length;a++)for(int b=a+1;b<identities.length;b++){
            UUID[] alias=identities.clone();alias[b]=alias[a];
            var invalid=new SignedPopulationBoundDefeat.Claim(DEPLOYMENT,WORLD,ENTITY,
                alias[0],alias[1],alias[2],alias[3],T+16);
            refusesDefeat(dir,invalid,true,true);
            need(!Files.exists(spent));
        }
        var privateProof=SignedPopulationBoundDefeat.consumePrivate(dir,exact,true,true);
        try(privateProof){
            need(!privateProof.scopeIs(DEPLOYMENT,id(300),scope.canonicalFile()));
            need(privateProof.scopeIs(DEPLOYMENT,WORLD,scope.canonicalFile()));
            need(!privateProof.matches(ENTITY,POKEMON,id(200),id(201),id(202),"cobblemon:bergmite"));
            need(privateProof.armOnce()&&!privateProof.armOnce());
            need(privateProof.matches(ENTITY,POKEMON,id(200),id(201),id(202),"cobblemon:bergmite"));
            need(!privateProof.matches(ENTITY,POKEMON,id(200),id(201),id(202),"cobblemon:swinub"));
            need(!privateProof.matches(ENTITY,POKEMON,id(300),id(201),id(202),"cobblemon:bergmite"));
            need(!privateProof.matches(ENTITY,POKEMON,id(200),id(300),id(202),"cobblemon:bergmite"));
            need(!privateProof.matches(ENTITY,POKEMON,id(200),id(201),id(300),"cobblemon:bergmite"));
            need(!privateProof.matches(POKEMON,ENTITY,id(200),id(201),id(202),"cobblemon:bergmite"));
            need(privateProof.issueOnce()&&!privateProof.issueOnce());
            need(!privateProof.matches(ENTITY,POKEMON,id(200),id(201),id(202),"cobblemon:bergmite"));
        }
        need(!privateProof.scopeIs(DEPLOYMENT,WORLD,scope.canonicalFile()));
        refusesDefeat(dir,exact,true,true);
        var replay=new SignedPopulationBoundDefeat.Claim(DEPLOYMENT,WORLD,ENTITY,POKEMON,id(204),id(205),id(206),T+16);
        refusesDefeat(dir,replay,true,true);
        need(restart(dir,"DEFEAT",k));
        try(var j=SignedPopulationJournal.open(dir,k,true)){need(j.phase()==SignedPopulationJournal.Phase.BOUND&&j.original().equals(original));}
    }
    private static void refusesDefeat(Path path,SignedPopulationBoundDefeat.Claim claim,boolean requested,boolean approved)throws IOException{
        try(var proof=SignedPopulationBoundDefeat.consumePrivate(path,claim,requested,approved)){
            throw new AssertionError("unexpected bound defeat ticket: "+proof);
        }catch(IOException denied){need(true);}
    }
    private static void braceBinding(Path root)throws IOException{
        var path=scopeFile(root,"icewash-brace","site");
        var key=new SignedPopulationJournal.Key(DEPLOYMENT,WORLD,ICEWASH_F008);
        var original=new SignedPopulationJournal.Original(T+10,ENTITY,POKEMON);
        SignedPopulationIdentityFence.provision(path,key,true);
        SignedPopulationJournal.provision(path,key,true);
        try(var j=SignedPopulationJournal.open(path,key,true);
            var f=SignedPopulationIdentityFence.open(SignedPopulationIdentityFence.scope(path,key))){
            need(f.burn(key.site(),original)&&j.reserve(original));
        }
        try(var pending=IcewashBoundSpecimen.openPrivate(path,DEPLOYMENT,WORLD,true,true)){
            throw new AssertionError("pending native specimen armed: "+pending);
        }catch(IOException expected){need(true);}
        try(var j=SignedPopulationJournal.open(path,key,true)){need(j.bind(original));}
        var owned=IcewashBoundSpecimen.openPrivate(path,DEPLOYMENT,WORLD,true,true);
        try(owned){
            need(owned.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+10));
            need(!owned.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+9));
            need(!owned.matches(DEPLOYMENT,id(999),ENTITY,POKEMON,T+10));
            need(!owned.matches(DEPLOYMENT,WORLD,POKEMON,ENTITY,T+10));
        }
        need(!owned.matches(DEPLOYMENT,WORLD,ENTITY,POKEMON,T+11));
    }
    private static boolean restart(Path path,String state,SignedPopulationJournal.Key scope)throws IOException,InterruptedException{
        var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
            "-ea","-cp",System.getProperty("java.class.path"),SignedPopulationJournalTest.class.getName(),
            state,path.toAbsolutePath().toString(),scope.site().name()).inheritIO().start();
        if(!child.waitFor(15,TimeUnit.SECONDS)){child.destroyForcibly();throw new AssertionError("child stalled");}
        return child.exitValue()==0;
    }
}
