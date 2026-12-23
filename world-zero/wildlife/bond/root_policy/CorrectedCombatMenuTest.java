package origins.partybond.root;
import java.nio.file.Path;
import java.util.*;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
public final class CorrectedCombatMenuTest{
 private static int checks;private static void ok(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 public static void main(String[] args)throws Exception{
  var registry=RootBondPolicy.readExact(Path.of(args[0]));var routes=EnumSet.allOf(Skill.class);routes.removeIf(x->x.role==Role.GUARDIAN_RESERVED);
  var ports=new CorrectedNativeBondFactories.Ports(){public <T>T get(Class<T> type,Skill k,MinecraftServer s,class_3218 w,class_3222 p,PrivateNativeCombatInputGate gate,CorrectedCombatBondCompositionUnit.NativeCommand original,int tick){throw new AssertionError("menu must not open native controllers");}};
  var roster=CorrectedCombatRoster.exact(registry,CorrectedNativeBondFactories.explicit(ports,routes),routes);
  int commands=0;
  for(var row:roster.rows()){
   int role=switch(row.role()){case WARRIOR->1;case ROGUE->2;case HUNTER->3;case MAGE->4;case PRIEST->5;case GUARDIAN->6;default->throw new AssertionError();};
   var menu=CorrectedCombatMenu.bonds(roster,row.family(),row.role(),role);var unique=new HashSet<String>();
   for(var item:menu){commands++;ok(item.unlocked()&&unique.add(item.command())&&item.cost()>0&&item.cost()<=100);var key=Skill.valueOf(item.action().toUpperCase(Locale.ROOT));ok(roster.supports(key)&&key.role==row.role()&&CorrectedCombatRoster.canonical(key.family).equals(row.family()));ok(item.command().matches("/originscombat [a-z_0-9]+(?: (?:left|right|back))?"));ok(item.cost()==CombatResourceModel.bondCost(role,key.windup));}
   if(row.wired().isEmpty())ok(menu.isEmpty());
  }
  ok(commands==routes.size()+3); // two extra Tide Slide directions, one extra Shadow Out direction
  var abra=CorrectedCombatMenu.bonds(roster,"F007",Role.MAGE,4);ok(abra.size()==1&&abra.getFirst().action().equals("corrected_abra_teleport")&&abra.getFirst().direction()==Direction.NONE);
  var piplup=CorrectedCombatMenu.bonds(roster,"F017",Role.HUNTER,3);
  ok(piplup.stream().filter(i->i.action().equals("tide_slide")).map(CorrectedCombatMenu.Item::direction).collect(java.util.stream.Collectors.toSet()).equals(EnumSet.of(Direction.LEFT,Direction.RIGHT,Direction.BACK)));
  var sneasel=CorrectedCombatMenu.bonds(roster,"F022",Role.ROGUE,2);
  ok(sneasel.stream().filter(i->i.action().equals("shadow_out")).map(CorrectedCombatMenu.Item::direction).collect(java.util.stream.Collectors.toSet()).equals(EnumSet.of(Direction.LEFT,Direction.RIGHT)));
  ok(CorrectedCombatMenu.bonds(roster,"F061",Role.GUARDIAN_RESERVED,6).isEmpty());
  ok(CorrectedCombatMenu.bonds(roster,"F061",Role.GUARDIAN,2).isEmpty());
  var guardian1=CorrectedCombatMenu.classes(6,1);ok(guardian1.size()==5&&guardian1.stream().filter(CorrectedCombatMenu.Item::unlocked).count()==1);
  ok(CorrectedCombatMenu.classes(6,10).stream().allMatch(CorrectedCombatMenu.Item::unlocked));ok(CorrectedCombatMenu.classes(6,11).isEmpty());
  System.out.println("PASS actual signed combat menu command projection="+commands+" selectable Bond links and class gates; checks="+checks+"; detached, no client UI");
 }
}
