package origins.equipment;
import java.util.*;
/** No native claim. All guide lines are static and filtered by mounted names. */
public final class CorrectedPlayerGuideTest{
 private static int count;private static void need(boolean v){if(!v)throw new AssertionError("player guide");count++;}
 public static void main(String[] ignored){
  var roots=new ArrayList<>(CorrectedPlayerGuide.roots());
  for(int mask=0;mask<(1<<roots.size());mask++){
   var mounted=new HashSet<String>();for(int i=0;i<roots.size();i++)if((mask&(1<<i))!=0)mounted.add(roots.get(i));
   for(String realm:List.of("Articuno","Zapdos","Moltres","Unknown")){
    var lines=CorrectedPlayerGuide.lines(mounted,realm);String text=String.join("\n",lines);
    need(lines.getFirst().equals("ORIGINS | Field Guide")&&lines.getLast().contains("not proof"));
    for(String root:roots)need(text.contains("/"+root)==mounted.contains(root));
    need(text.contains("Stillwing Sanctuary")==realm.equals("Articuno"));
    need(text.contains("Stormlee Sanctuary")==realm.equals("Zapdos"));
    need(text.contains("Emberwell Sanctuary")==realm.equals("Moltres"));
    need(text.contains("Choose your realm")==realm.equals("Unknown"));
   }
  }
  var clicks=new HashSet<String>();
  for(String line:CorrectedPlayerGuide.lines(CorrectedPlayerGuide.roots(),"Articuno")){
   var text=CorrectedPlayerGuide.nativeLine(line);need(text.getString().startsWith(line));
   for(var child:text.method_10855()){var click=child.method_10866().method_10970();need(click!=null);clicks.add(click.method_10844());}
  }
  need(clicks.equals(Set.of("/originscombat skills","/originstalents show","/originsgear show","/origins_profession help")));
  need(CorrectedPlayerGuide.nativeLine("/originscombat bond_slot_1").method_10855().isEmpty());
  System.out.println("PASS "+count+" read-only field guide assertions, exact native read-only click targets, no native mutation");
 }
}
