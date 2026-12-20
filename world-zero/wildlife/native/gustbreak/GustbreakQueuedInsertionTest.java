package origins.gustbreak;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import static origins.gustbreak.GustbreakPopulation.Habitat.*;
import static origins.gustbreak.GustbreakQueuedBinding.Phase;

final class GustbreakQueuedInsertionTest {
    private static int checks;
    private static final UUID WORLD=id(1),ENTITY=id(2),MON=id(3),OTHER=id(4);
    private static UUID id(int i){return new UUID(100,i);}
    private static final long T=(1L<<34)+100;
    private static void need(boolean x){if(!x)throw new AssertionError("case "+(checks+1));checks++;}
    private static void waitFor(BooleanSupplier p)throws InterruptedException {
        long until=System.nanoTime()+5_000_000_000L;
        while(!p.getAsBoolean()&&System.nanoTime()<until)Thread.sleep(3);
        need(p.getAsBoolean());
    }
    public static void main(String[] args)throws IOException,InterruptedException {
        correlate();
        var tmp=Files.createTempDirectory(Path.of("."),"gustbreak-exact-queue-");
        var f=tmp.resolve("population.log");
        try{
            need(GustbreakQueuedBinding.candidateOnly(false,null,null,false)==null);
            need(GustbreakQueuedBinding.candidateOnly(true,f,WORLD,false)==null);
            try(var j=GustbreakPopulationJournal.open(f,WORLD,true)){need(j.available());}
            var s=GustbreakQueuedBinding.candidateOnly(true,f,WORLD,true);
            need(s!=null);waitFor(s::available);
            need(s.attachOnce()&&!s.attachOnce());
            need(s.submit(MOSS_LEE,T,T+5,ENTITY,MON)==null);
            need(s.submit(MOSS_LEE,T,T+25,ENTITY,MON)==null);
            var chosen=s.submit(MOSS_LEE,T,T+8,ENTITY,MON);
            need(chosen!=null);
            waitFor(()->s.status(chosen)==Phase.READY);
            need(!s.claim(chosen,T+7));
            need(s.submit(BASALT_SHOULDER,T,T+8,OTHER,id(5))==null);
            need(s.claim(chosen,T+8)&&!s.claim(chosen,T+8));
            need(!s.queueBound(chosen,T+9,ENTITY,MON)&&!s.queueBound(chosen,T+8,OTHER,MON)
                &&!s.queueBound(chosen,T+8,ENTITY,OTHER));
            need(s.queueBound(chosen,T+8,ENTITY,MON));
            s.abandon(chosen);s.requestClose();
            waitFor(s::workerStopped);
            need(s.status(chosen)==Phase.DURABLE_B);
            try(var j=GustbreakPopulationJournal.open(f,WORLD,false)){
                var b=j.boundIdentity(MOSS_LEE);
                need(b!=null&&b.boundTick()==T+8&&b.entity().equals(ENTITY)&&b.pokemon().equals(MON));
                need(j.boundIdentity(BASALT_SHOULDER)==null);
            }
            var resumed=GustbreakQueuedBinding.candidateOnly(true,f,WORLD,true);
            waitFor(resumed::available);
            var replay=resumed.submit(MOSS_LEE,T+10,T+20,OTHER,id(5));
            need(replay!=null);
            waitFor(()->resumed.status(replay)==Phase.FENCED);
            var expired=resumed.submit(BASALT_SHOULDER,T+10,T+20,OTHER,id(5));
            need(expired!=null);waitFor(()->resumed.status(expired)==Phase.READY);
            need(!resumed.claim(expired,T+21)&&resumed.status(expired)==Phase.FENCED);
            need(!resumed.claim(expired,T+20)&&!resumed.queueBound(expired,T+20,OTHER,id(5)));
            resumed.requestClose();waitFor(resumed::workerStopped);
            try(var j=GustbreakPopulationJournal.open(f,WORLD,false)){
                need(j.rows[BASALT_SHOULDER.ordinal()].phase=='P'&&j.boundIdentity(BASALT_SHOULDER)==null);
                need(j.boundIdentity(MOSS_LEE).entity().equals(ENTITY));
            }
            var again=GustbreakQueuedBinding.candidateOnly(true,f,WORLD,true);
            waitFor(again::available);
            var denied=again.submit(BASALT_SHOULDER,T+40,T+55,id(6),id(7));
            need(denied!=null);waitFor(()->again.status(denied)==Phase.FENCED);
            again.requestClose();waitFor(again::workerStopped);
        }finally{Files.deleteIfExists(f);Files.deleteIfExists(tmp);}
        System.out.println(checks+" Gustbreak exact add correlation, queue tick, P quarantine and B persistence assertions passed");
    }
    private static void correlate()throws InterruptedException{
        var broker=new GustbreakInsertionCorrelation();
        var w=new Object();var e=new Object();var p=new Object();var wrong=new Object();
        var x=new GustbreakInsertionCorrelation.Expected(w,e,p,ENTITY,MON,T);
        broker.loaded(w,e,p,ENTITY,MON,T);
        need(!broker.finish(x,true,true));
        need(broker.begin(x)&&!broker.begin(x));
        broker.loaded(w,wrong,wrong,OTHER,OTHER,T); // truly unrelated load is not an alias
        broker.loaded(w,e,p,ENTITY,MON,T);
        need(broker.finish(x,true,true)&&!broker.finish(x,true,true));
        for(int i=0;i<9;i++){
            need(broker.begin(x));
            switch(i){
                case 0->broker.loaded(wrong,e,p,ENTITY,MON,T);
                case 1->broker.loaded(w,e,wrong,ENTITY,MON,T);
                case 2->broker.loaded(w,wrong,p,ENTITY,MON,T);
                case 3->broker.loaded(w,e,p,OTHER,MON,T);
                case 4->broker.loaded(w,e,p,ENTITY,OTHER,T);
                case 5->broker.loaded(w,e,p,ENTITY,MON,T+1);
                case 6->{broker.loaded(w,e,p,ENTITY,MON,T);broker.loaded(w,e,p,ENTITY,MON,T);}
                case 7->{broker.loaded(w,e,p,ENTITY,MON,T);broker.unloaded(w,e);}
                case 8->{var event=new Thread(()->broker.loaded(w,e,p,ENTITY,MON,T));event.start();event.join();}
                default->throw new IllegalStateException();
            }
            need(!broker.finish(x,true,true));
        }
        need(broker.begin(x));broker.loaded(w,e,p,ENTITY,MON,T);
        need(!broker.finish(x,false,true));
        need(broker.begin(x));broker.loaded(w,e,p,ENTITY,MON,T);
        need(!broker.finish(x,true,false));
        need(broker.begin(x));broker.loaded(w,e,p,ENTITY,MON,T);
        need(!broker.finish(new GustbreakInsertionCorrelation.Expected(w,e,p,ENTITY,MON,T),true,true));
    }
}
