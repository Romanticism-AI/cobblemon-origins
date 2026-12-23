package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
/** Actual Java21 detached per-root durable cooldown boundary, no live actor. */
public final class CorrectedSupportFieldCooldownLedgerTest{
 private static int checks;
 private static void ok(boolean b){if(!b)throw new AssertionError("support cooldown "+checks);checks++;}
 public static void main(String[] ignored)throws Exception{
  var dir=Files.createTempDirectory("support-cooldowns-");var game=new Thread("not-current-game");var w=new UUID(0,1);var d=new UUID(0,2);var owner=new UUID(0,3);var specimen=new UUID(0,4);byte[] raw=new byte[32];Arrays.fill(raw,(byte)17);var key=new SecretKeySpec(raw,"HmacSHA256");long t=1L<<34;
  try{
   int aId=20;for(var a:NativeSupportFieldActionWitness.Ability.values()){
    Path f=dir.resolve(a.family);UUID id=new UUID(0,aId++);long ready=t+a.cast+a.cd;
    var l=CorrectedSupportFieldCooldownLedger.open(f,w,d,key,game,a,true);var g=l.reserve(id,owner,specimen,t,t);ok(g!=null&&g.due()==t+4);ok(l.reserve(new UUID(0,90),owner,specimen,t,t)==null);ok(l.finish(g,true,t+4,t+4));l.close();
    l=CorrectedSupportFieldCooldownLedger.open(f,w,d,key,game,a,false);ok(l.reserve(new UUID(0,91),owner,specimen,ready-1,ready-1)==null);
    var g2=l.reserve(new UUID(0,92),owner,specimen,ready,ready);ok(g2!=null);ok(l.finish(g2,false,ready+1,ready+1));l.close();
    var other=a==NativeSupportFieldActionWitness.Ability.RAZOR?NativeSupportFieldActionWitness.Ability.PEBBLE:NativeSupportFieldActionWitness.Ability.RAZOR;
    try{CorrectedSupportFieldCooldownLedger.open(f,w,d,key,game,other,false);throw new AssertionError("cross-root alias");}catch(java.io.IOException denied){checks++;}
   }
   ok(NativeSupportFieldActionWitness.Ability.RAZOR.nominal(1000)==880&&NativeSupportFieldActionWitness.Ability.RAZOR.nominal(1250)==1100&&NativeSupportFieldActionWitness.Ability.RAZOR.nominal(2125)==1870);
   ok(NativeSupportFieldActionWitness.Ability.PEBBLE.nominal(1000)==850&&NativeSupportFieldActionWitness.Ability.PEBBLE.nominal(1250)==1062&&NativeSupportFieldActionWitness.Ability.PEBBLE.nominal(2125)==1806);
   ok(NativeSupportFieldActionWitness.Ability.RAZOR.nominal(2126)==0&&NativeSupportFieldActionWitness.Ability.PEBBLE.nominal(0)==0);
  }finally{try(var walk=Files.walk(dir)){for(var p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("Corrected support root cooldown checks="+checks+"; exact canonical F061/F074 and independent floors, no native actor");
 }
}
