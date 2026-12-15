package origins;

import java.nio.file.*;
import java.util.*;
import static origins.BondModelTest.*;

public final class AdventureTest {
    public static void main(String[] args) throws Exception {
        var data = Path.of("content/families.tsv");
        var model = BondModel.load(data);
        var gear = EquipmentCatalog.load(model,Path.of("src/test/fixtures/legacy_equipment.tsv"));
        var game = new Adventure(model,gear);
        var lines = Files.readAllLines(data);
        for (String bad : List.of("geodude\tWizard\tRock\tall","geodude\tWarrior\tRock,\tall","geodude\tWarrior\tRock\tmars")) {
            var copy = new ArrayList<>(lines);
            copy.set(1,bad+"\t"+lines.get(1).substring(lines.get(1).indexOf("Geodude")));
            rejects(() -> BondModel.parse(copy));
        }
        rejects(() -> model.encounter("articuno","Pidgeot"));
        rejects(() -> model.encounter("zapdos","Squirtle"));
        rejects(() -> model.encounter("other","Pidgey"));
        var id = new UUID(0,1);
        var other = new UUID(0,2);
        var base = game.rite(model.assign(id,"articuno","Hunter",new byte[32]));
        var node = new Vein(1,0);
        var claim = node.hit(id,0,base.miner());
        rejects(() -> claim.hit(id,7,base.miner()));
        rejects(() -> claim.hit(other,59,base.miner()));
        check(claim.hit(other,60,base.miner()).owner().equals(other),"reservation expires");
        check(claim.release(id).equals(node) && claim.release(other).equals(claim),"owner only release");
        var depleted = claim.hit(id,8,base.miner()).hit(id,16,base.miner());
        rejects(() -> depleted.hit(other,615,base.miner()));
        check(depleted.hit(other,616,base.miner()).hits()==1,"exact regeneration");
        rejects(() -> game.harvest(base,2,0,0));
        rejects(() -> game.pick(base,true));
        rejects(() -> game.forge(base));
        rejects(() -> game.pact(base,other,"articuno","Pidgey"));
        var advanced = game.harvest(base,1,99,99);
        rejects(() -> game.pact(advanced,other,"articuno","Magikarp"));
        var bound = game.pact(advanced,other,"articuno","Pidgey");
        rejects(() -> game.learn(bound));
        rejects(() -> game.forge(bound));
        rejects(() -> game.pact(bound,id,"articuno","Pidgey"));
        var full = base.withMiner(new Adventure.Miner(0,1,30,new Adventure.Stock(9999,0,0)));
        rejects(() -> game.harvest(full,1,99,99));
        check(full.miner().durability()==30,"rejected reward has no wear");
        var stranded = base.withMiner(new Adventure.Miner(0,1,0,new Adventure.Stock(0,0,0)));
        check(game.pick(stranded,false).miner().durability()==1,"recovery without materials");
        Set<String> families = new HashSet<>();
        for (String realm : BondModel.REALMS) for (String role : BondModel.CLASSES) {
            for (var f : model.candidates(realm,role)) {
                families.add(f.id());
                var h = game.rite(model.assign(id,realm,role,new byte[32]));
                h = game.harvest(h,1,0,0);
                h = game.pact(h,other,realm,f.wild().getFirst());
                for (int i=0;i<15;i++) h = game.harvest(h,1,0,0);
                h = game.learn(game.forge(h));
                var learned = h;
                rejects(() -> game.learn(learned));
                rejects(() -> game.cast(learned,0));
                h = game.toggle(h);
                var itemId = h.item().id();
                for (int i=1;i<f.stages().size();i++) {
                    h = game.forge(h);
                    check(h.item().id().equals(itemId),"identity across evolution");
                }
                game.validate(h);
                var first = game.cast(h,0);
                rejects(() -> game.cast(first,399));
                h = first;
                for (int i=1;i<20;i++) h = game.cast(h,i*400L);
                var broken = h;
                rejects(() -> game.cast(broken,8000));
                check(!h.item().usable() && h.learned(),"breakage retains skill");
                h = game.cast(game.repair(h),8000);
                check(h.item().condition()==45 && h.item().id().equals(itemId),"repair and reuse");
            }
        }
        check(families.size()==80,"every playable family");
        var random = new Random(77);
        var h = bound;
        for (int i=0;i<1500;i++) {
            if (h.miner().durability()==0) h = game.pick(h,false);
            if (h.miner().pick()<3 && h.miner().level()>=2*h.miner().pick()+1
                    && h.miner().stock().total()>=10) h = game.pick(h,true);
            h = game.harvest(h,h.miner().pick(),random.nextInt(100),random.nextInt(100));
            game.validate(h);
            check(h.level()<=10 && h.miner().level()<=10 && h.miner().stock().total()<=9999,"long progression");
        }
        check(h.level()==10 && h.miner().pick()==3 && h.bond().basisPoints()==model.cap(h.profile(),"pidgey")*100,"end caps");
        System.out.println("PASS: "+checks+" adventure assertions; 80 families; 1500 harvests.");
    }
}
