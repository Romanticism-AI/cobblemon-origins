package origins;
import java.nio.file.*;
import java.util.*;
/** Synchronized rotation: every three seconds all pairs move to the next node. */
public final class MiningLoadTest {
    public static void main(String[] args)throws Exception{
        var m=BondModel.load(Path.of("content/families.tsv"));
        var g=new Adventure(m,EquipmentCatalog.load(m,Path.of("src/test/fixtures/legacy_equipment.tsv")));
        var rng=new Random(195);
        var heroes=new Adventure.Hero[64];
        var ids=new UUID[64];
        var nodes=new HashMap<Integer,Vein>();
        var targets=new MiningTargets<>(nodes);
        var last=new long[32];
        Arrays.fill(last,-600L);
        for(int j=0;j<32;j++) nodes.put(j,new Vein(1,0));
        for(int i=0;i<64;i++){
            ids[i]=new UUID(0,i+1);
            var h=g.rite(m.assign(ids[i],"articuno","Hunter",new byte[32]));
            heroes[i]=g.pact(g.harvest(h,1,99,99),new UUID(100,i),"articuno","Pidgey");
        }
        int denied=0,paid=0,reserved=0;
        for(int tick=0;tick<200000;tick+=10){
            for(int i=0;i<64;i++){
                int j=(i/2+tick/60)%32;
                targets.aim(ids[i],j);
                var h=heroes[i];
                if(h.miner().durability()==0)h=heroes[i]=g.pick(h,false);
                var node=nodes.get(j);
                Vein next;
                try {next=node.hit(ids[i],tick,h.miner());}
                catch(IllegalStateException ex){
                    if(tick>=node.readyAt() && (node.owner()==null || node.owner().equals(ids[i]))) throw ex;
                    denied++;
                    continue;
                }
                nodes.put(j,next);
                if(next.owner()!=null){reserved++;continue;}
                if(tick-last[j]<600 || !ids[i].equals(node.owner()) || node.hits()!=2)throw new AssertionError("double award");
                last[j]=tick;paid++;
                heroes[i]=g.harvest(h,1,rng.nextInt(100),rng.nextInt(100));g.validate(heroes[i]);
            }
        }
        System.out.printf("Simulation: 64 players 32 nodes 1,280,000 attempts %d denied %d partial %d paid%n",denied,reserved,paid);
        if(paid<9500||paid>32*334||paid+reserved+denied!=1280000)throw new AssertionError();
    }
}
