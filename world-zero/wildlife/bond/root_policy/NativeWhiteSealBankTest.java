package origins.partybond.root;
import net.minecraft.*;
final class NativeWhiteSealBankTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] arg){
  class_155.method_36208();class_2966.method_12851();
  var off=new NativeWhiteSealBank(false,null,null,null);ok(!off.advance(1)&&!off.block(null,null,null,1)&&PrivateWhiteSealHook.arm(false,null,null,null)==null);
  var current=new class_1293(class_1294.field_5909,100,0);
  var longer=new class_1293(class_1294.field_5909,150,0);
  var shorter=new class_1293(class_1294.field_5909,50,0);
  var stronger=new class_1293(class_1294.field_5909,50,1);
  var hidden=new class_1293(class_1294.field_5909,50,1,false,true,true,current);
  var foreign=new class_1293(class_1294.field_5910,80,0);
  ok(NativeWhiteSealBank.possible(null,current)&&NativeWhiteSealBank.possible(current,longer)&&NativeWhiteSealBank.possible(current,stronger)&&!NativeWhiteSealBank.possible(current,shorter)&&!NativeWhiteSealBank.possible(current,current)&&!NativeWhiteSealBank.possible(hidden,longer)&&!NativeWhiteSealBank.possible(current,hidden)&&!NativeWhiteSealBank.possible(current,foreign)&&current.method_5584()==100&&current.method_5578()==0);
  ok(NativeSouthernHealing.Skill.WHITE.cast==11&&NativeSouthernHealing.Skill.WHITE.cd==400&&NativeSouthernHealing.Skill.WHITE.range==9&&NativeSouthernHealing.pct(NativeSouthernHealing.Skill.WHITE,false)==105);
  System.out.println("PASS White Seal OFF native actual detached Slowness upgrade/no-op/hidden/foreign and unchanged native source");
 }
}
