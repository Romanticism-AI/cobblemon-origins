package origins.gustbreak;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Arrays;
import java.util.UUID;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import static origins.gustbreak.GustbreakPopulation.Habitat.*;
import static origins.gustbreak.GustbreakManagedJoin.NativeFrame;
import static origins.gustbreak.GustbreakPendingJoin.Witness;

final class GustbreakPendingJoinTest {
    private static int n;
    private static final UUID SAVE=new UUID(1,1),OTHER=new UUID(1,2),ENTITY=new UUID(2,1),MON=new UUID(3,1);
    private static final long T=(1L<<34)+314;
    private static final Object SERVER=new Object(),WORLD=new Object(),E=new Object(),P=new Object(),SWAP=new Object();
    private static void check(boolean ok){if(!ok)throw new AssertionError("case "+(n+1));n++;}
    private static NativeFrame good(long tick){
        return new NativeFrame(SAVE,MOSS_LEE,tick,ENTITY,MON,"cobblemon:rattata",7,true,true,true,true,true,true,true);
    }
    public static void main(String[] args)throws IOException,InterruptedException {
        if(args.length==1){
            try(var j=GustbreakPopulationJournal.open(Path.of(args[0]),SAVE,false)){
                var pending=j.pendingIdentity(MOSS_LEE);
                check(pending!=null&&pending.savedTick()==T&&j.boundIdentity(MOSS_LEE)==null);
                // New JVM, retained native witness gone; exact-looking loaded metadata alone cannot reconcile.
                check(!GustbreakPendingJoin.matches(pending,null,SERVER,WORLD,E,P,good(T+1)));
            }
            return;
        }
        if(args.length!=0)throw new IllegalArgumentException("test or fresh-jvm fixture");
        var dir=Files.createTempDirectory(Path.of("."),"gustbreak-pending-link-");
        var file=dir.resolve("population.log");
        var witness=new Witness(SAVE,MOSS_LEE,T,SERVER,WORLD,E,P,ENTITY,MON);
        try{
            try(var created=GustbreakPopulationJournal.open(file,SAVE,true)){
                check(created.pendingIdentity(MOSS_LEE)==null);
                check(created.pending(MOSS_LEE,T));
                check(created.pendingIdentity(null)==null&&created.pendingIdentity(BASALT_SHOULDER)==null);
            }
            byte[] pristine=Files.readAllBytes(file);
            var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),"-ea",
                "-cp",System.getProperty("java.class.path"),GustbreakPendingJoinTest.class.getName(),
                file.toAbsolutePath().toString()).inheritIO().start();
            if(!child.waitFor(15,TimeUnit.SECONDS)){child.destroyForcibly();throw new AssertionError("fresh-jvm fixture stalled");}
            check(child.exitValue()==0&&Arrays.equals(pristine,Files.readAllBytes(file)));
            try(var store=GustbreakPopulationJournal.open(file,SAVE,false)){
                var pending=store.pendingIdentity(MOSS_LEE);
                check(pending!=null&&pending.savedTick()==T&&pending.world().equals(SAVE));
                check(!GustbreakPendingJoin.matches(null,witness,SERVER,WORLD,E,P,good(T)));
                check(!GustbreakPendingJoin.matches(pending,null,SERVER,WORLD,E,P,good(T)));
                check(GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,E,P,good(T)));
                check(GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,E,P,good(T+123)));
                check(!GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,E,P,good(T-1)));
                check(!GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,E,P,null)); // unloaded native lookup
                check(!GustbreakPendingJoin.matches(pending,witness,SWAP,WORLD,E,P,good(T+1)));
                check(!GustbreakPendingJoin.matches(pending,witness,SERVER,SWAP,E,P,good(T+1)));
                check(!GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,SWAP,P,good(T+1)));
                check(!GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,E,SWAP,good(T+1)));
                check(!GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,null,P,good(T+1)));
                for(var wrong:new Witness[]{
                    new Witness(OTHER,MOSS_LEE,T,SERVER,WORLD,E,P,ENTITY,MON),
                    new Witness(SAVE,BASALT_SHOULDER,T,SERVER,WORLD,E,P,ENTITY,MON),
                    new Witness(SAVE,MOSS_LEE,T-1,SERVER,WORLD,E,P,ENTITY,MON),
                    new Witness(SAVE,MOSS_LEE,T+1,SERVER,WORLD,E,P,ENTITY,MON),
                    new Witness(SAVE,MOSS_LEE,T,SERVER,WORLD,E,P,OTHER,MON),
                    new Witness(SAVE,MOSS_LEE,T,SERVER,WORLD,E,P,ENTITY,OTHER)})
                    check(!GustbreakPendingJoin.matches(pending,wrong,SERVER,WORLD,E,P,good(T+2)));
                for(int i=0;i<7;i++){
                    var replaced=new NativeFrame(SAVE,MOSS_LEE,T+1,ENTITY,MON,"cobblemon:rattata",7,
                        i!=0,i!=1,i!=2,i!=3,i!=4,i!=5,i!=6);
                    check(!GustbreakPendingJoin.matches(pending,witness,SERVER,WORLD,E,P,replaced));
                }
                var offThread=new AtomicReference<>(pending);
                var net=new Thread(()->offThread.set(store.pendingIdentity(MOSS_LEE)));
                net.start();net.join();check(offThread.get()==null);
                check(store.pendingIdentity(MOSS_LEE).equals(pending)&&store.boundIdentity(MOSS_LEE)==null);
                check(Arrays.equals(pristine,Files.readAllBytes(file))); // diagnosis did not repair or append
                check(store.bound(MOSS_LEE,T,ENTITY,MON)); // distinct existing writer test, NOT reconciliation
                check(store.pendingIdentity(MOSS_LEE)==null&&store.boundIdentity(MOSS_LEE)!=null);
            }
        }finally{Files.deleteIfExists(file);Files.deleteIfExists(dir);}
        System.out.println(n+" Gustbreak pending read-only same-JVM/original evidence and fresh-JVM quarantine assertions passed");
    }
}
