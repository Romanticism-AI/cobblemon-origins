package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
final class NativeLitwickFieldTest{
 static void ok(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args)throws Exception{
  var ember=NativeLitwickField.Skill.EMBER;var wisp=NativeLitwickField.Skill.WISP;var hex=NativeLitwickField.Skill.HEX;var snuff=NativeLitwickField.Skill.SNUFF;
  ok(ember.cast==5&&ember.range==14&&ember.pct==95&&wisp.cast==0&&wisp.pct==65&&hex.cast==7&&snuff.cast==9);
  ok(NativeLitwickField.percent(hex,false,false)==135&&NativeLitwickField.percent(hex,true,true)==165&&NativeLitwickField.percent(snuff,true,false)==150&&NativeLitwickField.percent(snuff,false,true)==105);
  ok(NativeLitwickField.directFlash(ember,true,true)==10&&NativeLitwickField.directFlash(ember,false,true)==5&&NativeLitwickField.directFlash(hex,false,true)==5&&NativeLitwickField.directFlash(hex,true,true)==0&&NativeLitwickField.directFlash(snuff,false,true)==0&&NativeLitwickFlashDebit.reduce(100)==80);
  var n=NativeLitwickField.Kind.NORMAL;var e=NativeLitwickField.Kind.ELITE;var b=NativeLitwickField.Kind.BOSS;
  ok(NativeLitwickField.slow(n)==20&&NativeLitwickField.duration(n)==40&&NativeLitwickField.slow(e)==10&&NativeLitwickField.duration(e)==20&&NativeLitwickField.slow(b)==0);
  ok(NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F014_WILL_O_WISP,20,40)&&NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F014_WILL_O_WISP,10,20)&&!NativeF023SlowLeaseBank.reviewed(NativeF023SlowLeaseBank.Source.F014_WILL_O_WISP,20,20));
  var dir=Files.createTempDirectory("origins-f014-");var p=dir.resolve("cooldown");var world=UUID.randomUUID();var owner=UUID.randomUUID();var root=UUID.randomUUID();long t=(1L<<33)+14;
  try{var l=LitwickSpellCooldownLedger.open(p,world,true);var r=l.reserve(owner,root,LitwickSpellCooldownLedger.Lane.EMBER,t);ok(r!=null&&l.retains(r,t));var restored=LitwickSpellCooldownLedger.open(p,world,false);ok(!restored.ready(owner,LitwickSpellCooldownLedger.Lane.EMBER,t+79)&&restored.ready(owner,LitwickSpellCooldownLedger.Lane.EMBER,t+80)&&restored.recognizes(r,t+80)&&!restored.retains(r,t+80));var next=restored.reserve(owner,root,LitwickSpellCooldownLedger.Lane.EMBER,t+80);ok(next!=null&&!restored.recognizes(r,t+80)&&restored.recognizes(next,t+80));var flash=restored.reserve(owner,root,LitwickSpellCooldownLedger.Lane.FLASH_FIRE,t+80);ok(flash!=null&&!restored.ready(owner,LitwickSpellCooldownLedger.Lane.FLASH_FIRE,t+359)&&restored.ready(owner,LitwickSpellCooldownLedger.Lane.FLASH_FIRE,t+360));}
  finally{Files.deleteIfExists(p);Files.deleteIfExists(dir.resolve("cooldown.lock"));Files.deleteIfExists(dir);}
  System.out.println("PASS F014 four coefficients, exact instant Wisp slow, and final-pulse/replaced saved cooldown custody; no activation");
 }
}
