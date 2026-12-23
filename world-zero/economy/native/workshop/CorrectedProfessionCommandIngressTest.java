package origins.workshop;
import java.util.*;
final class CorrectedProfessionCommandIngressTest{
 static void need(boolean v){if(!v)throw new AssertionError("exact guarded native profession command roster");}
 public static void main(String[] a)throws Exception{
  for(String s:List.of("origins_profession","origins_profession help","origins_profession starter","origins_profession first_repair_kit","origins_profession craft stormfern_wrap 1","origins_profession craft cistern_fitting 3","origins_profession cook zapdos 2","origins_profession alchemy articuno 1","origins_profession alchemy moltres 2","origins_profession salve 2","origins_profession frostiron issue","origins_profession frostiron smelt 3","origins_profession brace 3","origins_profession repair 1"))need(CorrectedProfessionCommandIngress.match(s));
  for(String s:List.of("origins_profession  starter","execute as @a run origins_profession starter","minecraft:origins_profession starter","origins_profession starter @a","origins_profession alchemy zapdos 1","origins_profession salve 3","origins_profession craft reedlock_poultice 1","origins_profession frostiron smelt 4","origins_profession brace -1","origins_profession help\nstop"))need(!CorrectedProfessionCommandIngress.match(s));
  var d=new com.mojang.brigadier.CommandDispatcher<net.minecraft.class_2168>();var invoked=new ArrayList<String>();d.register(CorrectedProfessionCommandIngress.branch("origins_profession","origins_profession",(c,literal)->{need(c.getInput().equals(literal));invoked.add(literal);return 1;}));
  for(String s:List.of("origins_profession","origins_profession help","origins_profession starter","origins_profession craft stormfern_wrap 1","origins_profession cook zapdos 2","origins_profession alchemy articuno 1","origins_profession salve 2","origins_profession frostiron issue","origins_profession frostiron smelt 3","origins_profession brace 3","origins_profession repair 1"))need(d.execute(s,null)==1);
  need(invoked.size()==11);
  try{d.execute("origins_profession alchemy zapdos 1",null);throw new AssertionError();}catch(com.mojang.brigadier.exceptions.CommandSyntaxException denied){}
  need(CorrectedProfessionCommandIngress.arm(null,null,null,null)==null);System.out.println("PASS exact profession command literal roster, closed/foreign/console-alias syntax denied");
 }
}
