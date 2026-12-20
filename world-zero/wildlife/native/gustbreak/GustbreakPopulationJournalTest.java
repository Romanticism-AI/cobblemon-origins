package origins.gustbreak;

import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import static java.nio.file.StandardOpenOption.APPEND;
import static origins.gustbreak.GustbreakPopulation.Habitat.*;

final class GustbreakPopulationJournalTest {
    static final long T=1L<<34;
    static final UUID SAVE=new UUID(1,1), PERSON=new UUID(2,2);
    static final UUID E1=new UUID(3,1), E2=new UUID(3,2), E3=new UUID(3,3);
    static final UUID P1=new UUID(4,1), P2=new UUID(4,2), P3=new UUID(4,3);
    static final Object WORLD=new Object();
    static final class Host implements GustbreakPopulation.Host {
        long tick=T;
        boolean binding=true;
        UUID pokemon=P1,terminalE,terminalP;
        int terminalReads;
        @Override public boolean authorizedServerThread(Object w,String region){
            return w==WORLD&&GustbreakPopulation.REGION.equals(region);
        }
        @Override public boolean exactDurableWorldIdentity(Object w,UUID id){return binding&&w==WORLD&&SAVE.equals(id);}
        @Override public GustbreakPopulation.Bed inspect(Object w,GustbreakPopulation.Habitat h){
            return new GustbreakPopulation.Bed(tick,true,true,true,true,
                new GustbreakPopulation.Demand(PERSON,this,2,7,true,true,false,6));
        }
        @Override public GustbreakPopulation.Original verifyInsertion(Object w,GustbreakPopulation.Habitat h,
                GustbreakPopulation.Ticket t,UUID e){
            return new GustbreakPopulation.Original(e,pokemon,h.species,h.level,true,true,true,true,true,true);
        }
        @Override public GustbreakPopulation.Terminal verifyTerminal(Object w,GustbreakPopulation.Habitat h,
                UUID e,UUID p){
            terminalReads++;
            return e.equals(terminalE)&&p.equals(terminalP)?GustbreakPopulation.Terminal.REMOVED_OR_DEAD:null;
        }
    }
    private static void check(boolean state,String context){if(!state)throw new AssertionError(context);}
    private static void refuses(Path file,UUID save,boolean initialize,String context) throws IOException {
        try(var opened=GustbreakPopulationJournal.open(file,save,initialize)){
            throw new AssertionError(context+" incorrectly opened: "+opened.available());
        } catch(IOException expected){/* closed */}
    }
    public static void main(String[] args) throws IOException, InterruptedException {
        if(args.length==1){
            var child=GustbreakPopulationJournal.open(Path.of(args[0]),SAVE,false);
            var f=new Host();f.tick=T+5000;
            var p=GustbreakPopulation.durable(true,WORLD,f,child);
            check(p.seek(BASALT_SHOULDER)!=null,"forced pending written before crash");
            Runtime.getRuntime().halt(77); // no close(), shutdown hooks, or in-process state reuse
        }
        Path folder=Files.createTempDirectory("gustbreak-population-journal-");
        Path file=folder.resolve("population.log"),missing=folder.resolve("missing.log");
        var f=new Host();
        try {
            refuses(missing,SAVE,false,"missing-retained journal");
            try(var initial=GustbreakPopulationJournal.open(file,SAVE,true)){
                refuses(file,SAVE,false,"exclusive lock");
                refuses(file,SAVE,true,"no overwrite");
                var p=GustbreakPopulation.durable(true,WORLD,f,initial);
                try{
                    GustbreakPopulation.durable(true,WORLD,f,initial);
                    throw new AssertionError("A second policy attached to one journal");
                } catch(IllegalArgumentException expected){/* closed */}
                f.binding=false;
                check(p.seek(MOSS_LEE)==null,"exact durable world association required");
                f.binding=true;
                var a=p.seek(MOSS_LEE);
                check(a!=null&&p.bind(a,E1),"forced native binding");
            }
            var child=new ProcessBuilder(Path.of(System.getProperty("java.home"),"bin","java").toString(),
                    "-cp",System.getProperty("java.class.path"),GustbreakPopulationJournalTest.class.getName(),
                    file.toString()).inheritIO().start();
            check(child.waitFor()==77,"abrupt child termination after durable intent");
            refuses(file,P1,false,"wrong world");
            try(var restarted=GustbreakPopulationJournal.open(file,SAVE,false)){
                var p=GustbreakPopulation.durable(true,WORLD,f,restarted);
                f.tick=T+5;
                check(!p.retire(MOSS_LEE)&&p.seek(MOSS_LEE)==null&&f.terminalReads==1,
                        "retained original requires exact terminal evidence");
                f.terminalE=E1;f.terminalP=P2;
                check(!p.retire(MOSS_LEE),"wrong native Pokémon evidence cannot close");
                f.terminalP=P1;
                check(p.retire(MOSS_LEE),"retirement of recovered live entity");
                check(p.seek(BASALT_SHOULDER)==null&&!p.retire(BASALT_SHOULDER),"ambiguous pending retained");
            }
            try(var restarted=GustbreakPopulationJournal.open(file,SAVE,false)){
                var p=GustbreakPopulation.durable(true,WORLD,f,restarted);
                f.tick=0;
                check(p.seek(MOSS_LEE)==null,"do not use process-local restarted tick");
                f.tick=T+604;
                check(p.seek(MOSS_LEE)==null,"restored cooldown remains closed");
                f.tick++;
                var a=p.seek(MOSS_LEE);
                check(a!=null&&!p.bind(a,E1),"retired pair may not rebind");
                f.pokemon=P2;
                check(!p.bind(a,E1),"retired entity may not rebind with new Pokémon");
                f.pokemon=P1;
                check(!p.bind(a,E2),"retired Pokémon may not rebind with new entity");
                f.pokemon=P2;
                check(p.bind(a,E2),"distinct next original after exact cooldown");
                f.terminalE=E2;f.terminalP=P2;
                check(p.retire(MOSS_LEE),"second retirement");
            }
            GustbreakPopulation surviving;
            try(var restarted=GustbreakPopulationJournal.open(file,SAVE,false)){
                f.tick+=600;
                var p=GustbreakPopulation.durable(true,WORLD,f,restarted);
                var a=p.seek(MOSS_LEE);
                check(a!=null,"third cycle after restart");
                f.pokemon=P1;
                check(!p.bind(a,E3),"retains earlier-than-last UUID");
                f.pokemon=P3;
                check(p.bind(a,E3),"third distinct original authorized by synthetic host");
                check(p.seek(BASALT_SHOULDER)==null,"ambiguous insertion not automatically retried even weeks later");
                surviving=p;
            }
            check(surviving.seek(BASALT_SHOULDER)==null&&!surviving.retire(MOSS_LEE),"closed journal fences policy");
            byte[] original=Files.readAllBytes(file);
            Files.writeString(file,"P MOSS_LEE ",APPEND);
            byte[] torn=Files.readAllBytes(file);
            refuses(file,SAVE,false,"torn final row");
            check(java.util.Arrays.equals(torn,Files.readAllBytes(file)),"no recovery truncation");
            original[original.length-2]^=1;
            Files.write(file,original);
            refuses(file,SAVE,false,"full-length invalid CRC");
        } finally {
            Files.deleteIfExists(file);
            Files.deleteIfExists(folder);
        }
        System.out.println("Gustbreak population journal: 3 retained cycles, pending crash quarantine, CRC and lock passed");
    }
}
