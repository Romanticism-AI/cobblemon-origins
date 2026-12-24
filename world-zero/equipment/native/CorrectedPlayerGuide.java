package origins.equipment;

import java.util.*;
import net.minecraft.class_2561;
import net.minecraft.class_2558;
import net.minecraft.class_2583;

/** Read-only, vanilla-compatible player guidance. The guide only advertises
 * command families actually registered in the same runtime. No click executes
 * a mutation, no player status is inferred from a candidate source, and no
 * missing gameplay system is presented as available. */
public final class CorrectedPlayerGuide {
 private CorrectedPlayerGuide(){}
 public static final String NAME="originshelp";
 private record Entry(String root,String line){}
 private static final List<Entry> SECTIONS=List.of(
  new Entry("originscombat","Skills & Bond | /originscombat skills — inspect your currently available class and Bond skills."),
  new Entry("originscombat","Bond | /originscombat bond_slot_1 through bond_slot_6 — choose an eligible living standard root in your party. /originscombat bond_clear clears selection."),
  new Entry("originstalents","Skill Tree | /originstalents show — inspect unlocked choices and their requirements."),
  new Entry("originsgear","Equipment | /originsgear show — inspect your ten equipment slots. Follow the in-game equipment commands to equip or unequip."),
  new Entry("origins_profession","Professions | /origins_profession help — inspect station-specific recipes, tools and repairs."),
  new Entry("origins_capture","Capture | /origins_capture — request an encounter from an eligible observation point with a plain Poké Ball selected."),
  new Entry("origins_faction","Faction | /origins_faction status — inspect your current membership; /origins_faction list displays available factions.")
 );
 static List<String> lines(Set<String> mounted,String realm){
  Objects.requireNonNull(mounted);
  var lines=new ArrayList<String>();lines.add("ORIGINS | Field Guide");
  if("Articuno".equals(realm))lines.add("Articuno • Stillwing Sanctuary — follow the trail into Shelterwood Basin.");
  else if("Zapdos".equals(realm))lines.add("Zapdos • Stormlee Sanctuary — follow the protected route into Reedlock Fen.");
  else if("Moltres".equals(realm))lines.add("Moltres • Emberwell Sanctuary — follow the route into Ashford Descent.");
  else lines.add("Sanctuary • Choose your realm and follow its sanctuary's posted introductory trail.");
  for(var e:SECTIONS)if(mounted.contains(e.root()))lines.add(e.line());
  lines.add("Explore marked paths and level-appropriate hunts; use the next sanctuary or station when instructed. An available command is not proof that your current site or Bond is eligible.");
  return List.copyOf(lines);
 }
 /** Only four explicitly read-only queries gain click targets; even the
  * command for capture and all Bond selection actions remain plain text. */
 static class_2561 nativeLine(String line){
  var label=class_2561.method_43470(line);
  String command=null;
  if(line.equals(SECTIONS.get(0).line()))command="/originscombat skills";
  else if(line.equals(SECTIONS.get(2).line()))command="/originstalents show";
  else if(line.equals(SECTIONS.get(3).line()))command="/originsgear show";
  else if(line.equals(SECTIONS.get(4).line()))command="/origins_profession help";
  if(command==null)return label;
  return label.method_10852(class_2561.method_43470(" [Open]").method_10862(class_2583.field_24360.method_36139(0x8bd6ea).method_10958(new class_2558(class_2558.class_2559.field_11750,command))));
 }
 static Set<String> roots(){var s=new TreeSet<String>();for(var e:SECTIONS)s.add(e.root());return Set.copyOf(s);}
}
