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

final class GustbreakManagedJoinTest {
    private static int n;
    private static final long T=(1L<<34)+120;
    private static final UUID WORLD=new UUID(1,1),ENTITY=new UUID(2,1),POKEMON=new UUID(3,1),
        WRONG=new UUID(4,1),SECOND=new UUID(5,1);
    private static void need(boolean yes){if(!yes)throw new AssertionError("case "+(n+1));n++;}
    private static NativeFrame good(long tick){
        return new NativeFrame(WORLD,MOSS_LEE,tick,ENTITY,POKEMON,"cobblemon:rattata",7,true,true,true,true,true,true,true);
    }
    private static NativeFrame bad(int field){
        return new NativeFrame(field==0?WRONG:WORLD,field==1?BASALT_SHOULDER:MOSS_LEE,field==2?T-1:T+3,
            field==3?WRONG:ENTITY,field==4?WRONG:POKEMON,field==5?"cobblemon:geodude":"cobblemon:rattata",
            field==6?8:7,field!=7,field!=8,field!=9,field!=10,field!=11,field!=12,field!=13);
    }
    public static void main(String[] args)throws IOException,InterruptedException{
        if(args.length==2){
            try(var store=GustbreakPopulationJournal.open(Path.of(args[1]),WORLD,false)){
                var row=store.boundIdentity(MOSS_LEE);
                if(args[0].equals("bound"))
                    need(row!=null&&row.boundTick()==T&&GustbreakManagedJoin.matches(row,good(T+8)));
                else need(row==null);
                need(store.boundIdentity(BASALT_SHOULDER)==null);
            }
            return;
        }
        if(args.length!=0)throw new IllegalArgumentException("test or restart fixture mode");
        var dir=Files.createTempDirectory(Path.of("."),"gustbreak-join-");
        var data=dir.resolve("population.log");
        try{
            try(var row=GustbreakPopulationJournal.open(data,WORLD,true)){
                need(row.boundIdentity(MOSS_LEE)==null&&row.boundIdentity(null)==null);
                need(row.pending(MOSS_LEE,T)&&row.boundIdentity(MOSS_LEE)==null);
                need(row.bound(MOSS_LEE,T,ENTITY,POKEMON));
                var bound=row.boundIdentity(MOSS_LEE);
                need(bound!=null&&bound.boundTick()==T&&bound.world().equals(WORLD)
                    &&bound.entity().equals(ENTITY)&&bound.pokemon().equals(POKEMON));
                byte[] exact=Files.readAllBytes(data);
                need(!GustbreakManagedJoin.matches(null,good(T))&&!GustbreakManagedJoin.matches(bound,null));
                need(GustbreakManagedJoin.matches(bound,good(T)));
                need(GustbreakManagedJoin.matches(bound,good(T+1234))); // unchanged durable occupant, not a timeout
                for(int i=0;i<14;i++)need(!GustbreakManagedJoin.matches(bound,bad(i)));
                need(row.boundIdentity(BASALT_SHOULDER)==null&&row.boundIdentity(MOSS_LEE).equals(bound));
                var workerResult=new AtomicReference<GustbreakPopulationJournal.BoundIdentity>(bound);
                var worker=new Thread(()->workerResult.set(row.boundIdentity(MOSS_LEE)));
                worker.start();worker.join();
                need(workerResult.get()==null);
                need(Arrays.equals(exact,Files.readAllBytes(data)));
                need(row.pending(BASALT_SHOULDER,T+5)&&row.boundIdentity(BASALT_SHOULDER)==null);
            }
            byte[] retained=Files.readAllBytes(data);
            need(restart(data,"bound")&&Arrays.equals(retained,Files.readAllBytes(data)));
            try(var loaded=GustbreakPopulationJournal.open(data,WORLD,false)){
                var old=loaded.boundIdentity(MOSS_LEE);
                need(loaded.ended(MOSS_LEE,T+31,ENTITY,POKEMON)&&loaded.boundIdentity(MOSS_LEE)==null);
                need(old!=null&&!old.equals(loaded.boundIdentity(MOSS_LEE)));
                need(!GustbreakManagedJoin.matches(loaded.boundIdentity(MOSS_LEE),good(T+32)));
            }
            byte[] ended=Files.readAllBytes(data);
            need(restart(data,"ended")&&Arrays.equals(ended,Files.readAllBytes(data)));
            try(var loaded=GustbreakPopulationJournal.open(data,WORLD,false)){
                long available=T+31+MOSS_LEE.cooldown;
                need(loaded.pending(MOSS_LEE,available)&&loaded.bound(MOSS_LEE,available,SECOND,WRONG));
                need(!GustbreakManagedJoin.matches(loaded.boundIdentity(MOSS_LEE),good(available+1)));
            }
            try(var ignored=GustbreakPopulationJournal.open(data,WRONG,false)){
                throw new AssertionError("foreign world accepted: "+ignored.available());
            }catch(IOException expected){need(true);}
        }finally{Files.deleteIfExists(data);Files.deleteIfExists(dir);}
        System.out.println(n+" Gustbreak durable managed identity joins/refusals across fresh JVMs; no record mutation by lookup");
    }
    private static boolean restart(Path path,String mode)throws IOException,InterruptedException{
        var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
            "-ea","-cp",System.getProperty("java.class.path"),GustbreakManagedJoinTest.class.getName(),mode,
            path.toAbsolutePath().toString()).inheritIO().start();
        if(!child.waitFor(15,TimeUnit.SECONDS)){child.destroyForcibly();throw new IllegalStateException("child stalled");}
        return child.exitValue()==0;
    }
}
