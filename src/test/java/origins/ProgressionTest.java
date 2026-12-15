package origins;

import java.nio.file.*;
import java.util.*;
import static origins.BondModelTest.*;

public final class ProgressionTest {
    public static void main(String[] args) throws Exception {
        var model=BondModel.load(Path.of("content/families.tsv"));
        var game=new Adventure(model,EquipmentCatalog.load(model,Path.of("src/test/fixtures/legacy_equipment.tsv")));
        var roles=Files.readAllLines(Path.of("content/roles.tsv"));
        var profiles=Files.readAllLines(Path.of("content/species.tsv"));
        var variants=Files.readAllLines(Path.of("content/variants.tsv"));
        var talents=new Talents(model,profiles,roles,variants);
        rejects(()->new Talents(model,profiles,roles,variants.subList(0,variants.size()-1)));
        rejects(() -> new Talents(model,profiles.subList(0,profiles.size()-1),roles,variants));
        rejects(() -> new Talents(model,profiles,roles.subList(0,roles.size()-1),variants));
        for (var role:BondModel.CLASSES) {
            var h=game.rite(model.assign(UUID.randomUUID(),"articuno",role,new byte[32]));
            for(int i=0;i<=80;i++) {
                var current=h;
                for (int slot:List.of(1,2,3,4)) {
                    if (h.level()<Math.max(1,(slot-1)*3)) rejects(() -> talents.plan(current,slot));
                    else check(talents.skill(h,slot).role().equals(role),"Wrong class");
                }
                h=game.victory(h,null);
            }
        }
        Set<Integer> observed=new HashSet<>();
        int different=0;
        for(int i=0;i<100;i++) {
            var p=new BondModel.Profile(new UUID(53,i),"articuno","Hunter","Water","seel","Seel");
            observed.add(model.cap(p,"Pidgey"));
            if(model.cap(p,"Pidgey")!=model.cap(p,"Pidgeotto")) different++;
            check(model.cap(p,"SEEL")==100 && model.cap(p,"Pidgey")==model.cap(p,"pidgey"),"Stable cap");
        }
        check(different>0 && observed.equals(Set.of(62,94)),"Individual and species variation");
        int total=0;
        Set<Integer> generations=new HashSet<>();
        for (var f : model.families()) {
            if (!f.bindable()) { for (String s : f.stages()) rejects(() -> talents.tree(s)); continue; }
            for (int stage=0;stage<f.stages().size();stage++) {
                String name=f.stages().get(stage);
                var tree=talents.tree(name);
                generations.add(tree.generation());
                String realm=f.local("articuno")?"articuno":f.realms().getFirst();
                var p=new BondModel.Profile(new UUID(15,total),realm,f.role(),f.types().getFirst(),f.id(),name);
                var h=game.rite(p);
                var before=h;
                rejects(() -> talents.spend(before,"atributo","potencia"));
                for (int i=0;i<18;i++) h=game.harvest(h,1,0,0);
                var individual=new UUID(81,total);
                h=game.pact(h,individual,realm,f.stages().getFirst());
                for(int i=0;i<90;i++) h=game.victory(h,individual);
                h=game.learn(game.toggle(game.forge(h)));
                for(int i=0;i<stage;i++) h=game.evolve(game.forge(h));
                for(int i=0;i<3;i++) h=game.victory(h,individual);
                check(h.bond().species().equals(name) && h.bond().basisPoints()==10000,"Unreachable "+name);
                check(h.bond().individual().equals(individual),"Changed individual");
                check(game.gear().require(h.item().design()).species().equals(name),"Wrong equipment");
                for(String sibling : f.stages()) check(model.cap(p,sibling)==(name.equals(sibling)?100:94),"Sibling cap");
                var root=h;
                rejects(() -> talents.spend(root,"vinculo","dominio"));
                rejects(() -> talents.spend(root,"rol","missing"));
                for(String fork : List.of("alba","ocaso")) {
                    var first=talents.spend(root,"vinculo",fork);
                    rejects(() -> talents.spend(first,"vinculo",fork.equals("alba")?"ocaso":"alba"));
                    var built=talents.spend(first,"vinculo",fork);
                    for(String key: List.of("dominio","resonancia","plenitud")) built=talents.spend(built,"vinculo",key);
                    for(int slot=1;slot<=4;slot++) {
                        var cast=talents.plan(built,slot);
                        var expected=switch(slot) {
                            case 1 -> List.of(tree.action());
                            case 2 -> List.of(tree.fork(fork).getFirst());
                            case 3 -> List.of(tree.fork(fork).getLast());
                            default -> tree.fork(fork);
                        };
                        check(cast.effects().containsAll(expected) && cast.linked(),"Missing skill modifier");
                    }
                    for(String a:List.of("agilidad","temple","potencia"))
                        for(int i=0;i<3;i++) built=talents.spend(built,"atributo",a);
                    var complete=built;
                    check(complete.points()==0 && Talents.statsFree(complete)==0,"Incorrect budget");
                    rejects(() -> talents.spend(complete,"rol","retired"));
                    rejects(() -> talents.spend(complete,"atributo","espiritu"));
                    var plan=talents.plan(complete,4);
                    check(plan.linked() && plan.effects().containsAll(tree.fork(fork))
                            && plan.effects().size()==3,"Modifiers missing "+name);
                    check(!talents.plan(game.toggle(complete)).linked(),"Gear gate");
                    check(plan.strength()==7 && plan.cooldown()==talents.skill(complete,4).seconds()*20-65 && plan.radius()==7,"Attribute effect");
                    var focused=talents.spend(complete,"maestria","potencia");
                    check(talents.plan(focused).strength()==9 && talents.plan(focused).radius()==6,"Mastery tradeoff");
                    rejects(() -> talents.spend(focused,"maestria","temple"));
                    rejects(() -> talents.spend(complete,"maestria","espiritu"));
                    check(talents.reset(complete).points()==5,"Refund");
                    game.validate(complete);
                }
                var partial=root.linked(new BondModel.Bond(individual,f.id(),name,2499,List.of()));
                rejects(() -> talents.spend(partial,"vinculo","alba"));
                var limited=root.linked(new BondModel.Bond(individual,f.id(),name,9400,
                        List.of("alba","alba","dominio","resonancia")));
                rejects(() -> talents.spend(limited,"vinculo","plenitud"));
                total++;
            }
        }
        check(total==205 && generations.size()==9,"Coverage");
        System.out.println("PASS: "+checks+" progression checks; "+total+" reachable perfect species; both paths per species.");
    }
}
