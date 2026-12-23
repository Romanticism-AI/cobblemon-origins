package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
/** Exact native-authored catalog and observer separation, no fake live actor. */
public final class CorrectedClassFieldV3CatalogTest{
 private static int checks;
 private static void ok(boolean b){if(!b)throw new AssertionError("V3 catalog "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  var policy=Files.readAllBytes(Path.of(args[0]));var body=Files.readAllBytes(Path.of(args[1]));var dir=Path.of(args[2]);var index=Files.readAllBytes(dir.resolve("index.json"));
  var doc=JsonParser.parseString(new String(index,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("sites");
  var reviews=new TreeMap<String,byte[]>();for(var row:doc.entrySet())reviews.put(row.getKey(),Files.readAllBytes(dir.resolve(row.getValue().getAsJsonObject().get("code").getAsString()+".json")));
  var original=CorrectedOrdinarySiteCatalog.verify(policy,body);var v=CorrectedClassFieldV3Catalog.verify(index,reviews,original);ok(v!=null&&v.slots().size()==6&&original.slots().size()==40);
  var pairs=new HashSet<String>();for(String slot:v.slots()){var s=v.site(slot).site();ok(v.site(slot).exact(original));ok(pairs.add(s.realm()+"/"+s.level()));ok(CorrectedFieldCombatHost.observerWithin(s,s.ox()+.5,s.oy(),s.oz()+.5));ok(!CorrectedFieldCombatHost.observerWithin(s,s.ox()+1.751,s.oy(),s.oz()+.5));ok(!CorrectedFieldCombatHost.observerWithin(s,s.ox()+.5,s.oy()+.501,s.oz()+.5));ok(!CorrectedFieldCombatHost.observerWithin(s,Double.NaN,s.oy(),s.oz()+.5));for(String other:v.slots())if(!slot.equals(other))ok(!CorrectedFieldCombatHost.observerWithin(v.site(other).site(),s.ox()+.5,s.oy(),s.oz()+.5));}
  ok(pairs.equals(Set.of("Articuno/1","Articuno/3","Zapdos/1","Zapdos/3","Moltres/1","Moltres/3")));
  var changed=index.clone();changed[0]^=1;ok(CorrectedClassFieldV3Catalog.verify(changed,reviews,original)==null);
  var miss=new TreeMap<>(reviews);miss.pollFirstEntry();ok(CorrectedClassFieldV3Catalog.verify(index,miss,original)==null);
  var swap=new TreeMap<>(reviews);var first=swap.firstKey();var last=swap.lastKey();swap.put(first,swap.get(last));ok(CorrectedClassFieldV3Catalog.verify(index,swap,original)==null);
  var configs=new TreeMap<String,CorrectedClassFieldV3Factory.SiteConfig>();var allKeys=new TreeMap<String,SecretKey>();int next=1;
  for(String slot:v.slots()){var keys=new TreeMap<String,SecretKey>();var pins=new TreeMap<String,String>();for(String key:List.of("prepared","bound","insert","ticket","hit","flush","status")){byte[] raw=new byte[32];Arrays.fill(raw,(byte)next++);var k=new SecretKeySpec(raw,"HmacSHA256");keys.put(key,k);pins.put(key,CorrectedOrdinarySiteCatalog.sha(raw));allKeys.put(slot+key,k);}configs.put(slot,new CorrectedClassFieldV3Factory.SiteConfig(Path.of("/tmp/"+v.site(slot).code()),keys,pins));}
  var c=new CorrectedClassFieldV3Factory.Config(index,reviews,policy,body,configs);ok(CorrectedClassFieldV3Factory.keyPins(c,Set.of()));
  var a=configs.firstKey();var f=configs.lastKey();var dup=new TreeMap<>(configs);dup.put(a,new CorrectedClassFieldV3Factory.SiteConfig(Path.of("/tmp/other"),configs.get(f).keys(),configs.get(f).pins()));ok(!CorrectedClassFieldV3Factory.keyPins(new CorrectedClassFieldV3Factory.Config(index,reviews,policy,body,dup),Set.of()));
  ok(!CorrectedClassFieldV3Factory.keyPins(c,Set.of(configs.get(a).pins().get("prepared"))));
  ok(CorrectedClassFieldV3Factory.prepareOffThread(false,null,null,null,null,null,Set.of(),Set.of(),c)==null);
  var boot=new UUID(0,42);var signed=new JsonObject();signed.addProperty("boot",FiftyRegionalAdmission.hex(boot));signed.addProperty("encounterBoot",FiftyRegionalAdmission.hex(boot));
  String status=CorrectedFieldCombatHost.domain(true,CorrectedFieldCombatMailbox.STATUS).replace("-V2","-V3");
  String ticket=CorrectedFieldCombatHost.domain(true,CorrectedFieldCombatHost.TICKET).replace("-V2","-V3");
  ok(CorrectedFieldCombatMailbox.exactBoot(true,boot,status,signed)&&CorrectedFieldCombatMailbox.exactBoot(true,boot,ticket,signed));
  ok(!CorrectedFieldCombatMailbox.exactBoot(true,new UUID(0,43),status,signed)&&!CorrectedFieldCombatMailbox.exactBoot(true,new UUID(0,43),ticket,signed));
  System.out.println("Corrected class field V3 catalog checks="+checks+"; 6 exact separated original observers, 42 independent keys; no native admission");
 }
}
