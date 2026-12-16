package origins;
import java.nio.file.Path;
import java.util.*;
public class BondModelTest {
    static int checks;
    static void check(boolean b,String msg){checks++; if(!b) throw new AssertionError(msg);}
    static void rejects(Runnable r){checks++;try{r.run();throw new AssertionError("expected rejection");}catch(IllegalStateException|IllegalArgumentException ok){}}
    public static void main(String[] args)throws Exception{
        var m=BondModel.load(Path.of("content/families.tsv"));
        var gear=EquipmentCatalog.load(m,Path.of("src/test/fixtures/legacy_equipment.tsv"));
        byte[] secret=new byte[32]; Arrays.fill(secret,(byte)42);
        check(m.families().size()==90,"90 families");
        check(m.families().stream().filter(BondModel.Family::bindable).count()==80,"80 playable families");
        int count=m.families().stream().mapToInt(f->f.stages().size()).sum();
        check(gear.pieces().size()==count,"one item per species in baseline");
        for(var p:gear.pieces()){
            var item=new EquipmentCatalog.Item(UUID.randomUUID(),p.id(),100);
            var broken=gear.wear(item,100);
            check(!broken.usable()&&broken.id().equals(item.id()),"non destructive wear");
            check(gear.repair(broken,100).equals(item),"repair preserves identity");
            if(p.stage()>1){
                var previous=new EquipmentCatalog.Item(item.id(),p.previous(),75);
                var next=gear.evolve(previous,p.id());
                check(next.id().equals(previous.id())&&next.condition()==75,"evolution preserves identity");
                rejects(()->gear.evolve(item,p.previous()));
            }
        }
        var removed=new ArrayList<>(gear.pieces()); removed.removeFirst();
        rejects(()->new EquipmentCatalog(m,removed));
        for(var realm:BondModel.REALMS)for(var role:BondModel.CLASSES){
            // Stage I moved three families to permanent wetlands in Zapdos.
            var moved=Map.of("Warrior","turtwig","Rogue","dreepy","Priest","lotad");
            int delta=moved.containsKey(role)?switch(realm){
                case "zapdos" -> 1;
                case "moltres" -> -1;
                default -> 0;
            }:0;
            var options=m.candidates(realm,role);
            check(options.size()==6+delta,"Stage I local selection for "+realm+" "+role);
            if(moved.containsKey(role)){
                boolean present=options.stream().anyMatch(f->f.id().equals(moved.get(role)));
                check(present==realm.equals("zapdos"),"wetland family in its assigned realm");
            }
            Set<String> seen=new HashSet<>();
            for(int i=0;i<100;i++){
                UUID id=UUID.nameUUIDFromBytes((realm+role+i).getBytes(java.nio.charset.StandardCharsets.UTF_8));
                var p=m.assign(id,realm,role,secret); seen.add(p.perfectFamily());
                check(p.equals(m.assign(id,realm,role,secret)),"stable assignment");
                check(options.stream().anyMatch(f->f.id().equals(p.perfectFamily())&&f.types().contains(p.affinity())),"local and affinity coherent");
                check(m.families().stream().flatMap(f->f.stages().stream()).filter(s->m.cap(p,s)==100).count()==1,"single perfect");
                for(var f:m.families())check(Set.of(0,62,94,100).contains(m.cap(p,f.id())),"valid cap");
                var b=m.start(p,UUID.randomUUID(),p.perfectSpecies(),2,true,null);
                check(m.advance(p,b,10000).basisPoints()==10000,"perfect reach");
                rejects(()->m.start(p,UUID.randomUUID(),p.perfectSpecies(),2,true,b));
                rejects(()->m.start(p,UUID.randomUUID(),p.perfectSpecies(),1,true,null));
                rejects(()->m.start(p,UUID.randomUUID(),p.perfectSpecies(),2,false,null));
                rejects(()->m.start(p,UUID.randomUUID(),"magikarp",2,true,null));
                for(var f:m.families())if(m.cap(p,f.id())>0){var other=m.start(p,UUID.randomUUID(),f.id(),2,true,null);check(m.advance(p,other,10000).basisPoints()==m.cap(p,f.id())*100,"clamp");}
                var advanced=m.advance(p,b,6000);var skill=new BondModel.Skill(b.family(),4500,2,true,false);
                check(m.canLearn(p,advanced,skill,3,0),"learn");
                check(!m.canLearn(p,advanced,skill,2,0),"points limit");
                check(!m.canLearn(p,b,skill,3,0),"bond threshold");
                check(m.canUse(advanced,skill,new BondModel.Gear(b.family(),true,false),true),"gear skill");
                check(!m.canUse(advanced,skill,new BondModel.Gear(b.family(),false,true),true),"requires weapon");
                check(!m.canUse(advanced,skill,new BondModel.Gear("other",true,true),true),"wrong family");
                check(!m.canUse(advanced,skill,new BondModel.Gear(b.family(),true,true),false),"not learned");
            }
            check(seen.equals(new HashSet<>(options.stream().map(BondModel.Family::id).toList())),"all local candidates drawn");
        }
        System.out.println("PASS: "+checks+" assertions; 1500 profiles; "+count+" historical species profiles (test fixture).");
    }
}
