package origins.partybond.root;

import java.util.*;
import net.minecraft.*;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.PrivateNativeCombatInputGate.ClassSkill;

/** Exact current admitted roster readout; links are only convenience commands, never authority. */
final class CorrectedCombatMenu {
 record Item(String label,String action,Direction direction,int cost,boolean unlocked){
  String command(){return "/originscombat "+action+(direction==Direction.NONE?"":" "+direction.name().toLowerCase(Locale.ROOT));}
 }
 private static String words(String name){return Arrays.stream(name.replaceFirst("^(SOUTH_|CORRECTED_)","").split("_")).map(x->x.substring(0,1)+x.substring(1).toLowerCase(Locale.ROOT)).collect(java.util.stream.Collectors.joining(" "));}
 static List<Item> classes(int role,int level){if(level<1||level>10)return List.of();return CorrectedCombatRoster.classes(role).stream().map(k->new Item(words(k.name()),k.name().toLowerCase(Locale.ROOT),Direction.NONE,CorrectedCombatBondCompositionUnit.resourceClassCost(k),CorrectedCombatRoster.classLevel(k,level))).toList();}
 static List<Item> bonds(CorrectedCombatRoster roster,String family,Role role,int selectedRole){
  if(roster==null||family==null||role==null||role==Role.GUARDIAN_RESERVED||CorrectedRootBondEligibility.role(selectedRole)!=role)return List.of();
  var canonical=CorrectedCombatRoster.canonical(family);if(canonical==null)return List.of();
  var out=new ArrayList<Item>();
  for(var k:Skill.values())if(roster.supports(k)&&k.role==role&&canonical.equals(CorrectedCombatRoster.canonical(k.family))){
   List<Direction> dirs=k==Skill.TIDE_SLIDE?List.of(Direction.LEFT,Direction.RIGHT,Direction.BACK):k==Skill.SHADOW_OUT?List.of(Direction.LEFT,Direction.RIGHT):List.of(Direction.NONE);
   for(var d:dirs)out.add(new Item(words(k.name())+(d==Direction.NONE?"":" ("+words(d.name())+")"),k.name().toLowerCase(Locale.ROOT),d,CombatResourceModel.bondCost(selectedRole,k.windup),true));
  }return List.copyOf(out);
 }
 static class_2561 link(String label,String command){if(command==null||!command.matches("/originscombat [a-z_0-9]+(?: (?:left|right|back))?"))throw new IllegalArgumentException("exact combat menu command");return class_2561.method_43470(label).method_10862(class_2583.field_24360.method_36139(0x80df9b).method_10958(new class_2558(class_2558.class_2559.field_11750,command)));}
 static class_2561 entry(Item item,String pool){var title=class_2561.method_43470(item.label+" · "+item.cost+" "+pool);return item.unlocked?title.method_10852(link(" [Cast]",item.command())):title.method_10852(class_2561.method_43470(" [Level locked]"));}
 static boolean send(class_3222 p,int role,int level,CorrectedNativeBondSelection selection,CorrectedRootBondEligibility.Verified bond,CorrectedCombatRoster roster,int t){
  if(p==null||selection==null||roster==null||role<1||role>6||level<1||level>10)return false;String pool=CombatResourceModel.pool(role)==CombatResourceModel.Pool.MANA?"Mana":"Stamina";
  p.method_7353(class_2561.method_43470(words(CorrectedRootBondEligibility.role(role).name())+" · Level "+level+" · Combat"),false);
  var slots=selection.slots(t);if(slots==null)return false;
  for(var slot:slots){var label=class_2561.method_43470("Slot "+(slot.index()+1)+": "+slot.label());if(slot.eligible())label.method_10852(link(slot.active()?" [Selected]":" [Bond]","/originscombat bond_slot_"+(slot.index()+1)));p.method_7353(label,false);}
  if(bond!=null){p.method_7353(class_2561.method_43470(selection.label(t)).method_10852(link(" [Clear]","/originscombat bond_clear")),false);}
  else p.method_7353(class_2561.method_43470("Select a compatible root Pokémon to unlock its Bond commands."),false);
  p.method_7353(class_2561.method_43470("Class skills"),false);for(var item:classes(role,level))p.method_7353(entry(item,pool),false);
  if(bond!=null){p.method_7353(class_2561.method_43470("Bond skills"),false);var moves=bonds(roster,bond.family(),bond.role(),role);if(moves.isEmpty())p.method_7353(class_2561.method_43470("No verified callable moves for this family in the current build."),false);for(var item:moves)p.method_7353(entry(item,pool),false);}
  return true;
 }
}
