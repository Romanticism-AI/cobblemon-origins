package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
import com.google.gson.*;
/** Exact four root-specific original ground sites, no active host. */
public final class CorrectedSupportFieldCatalogTest{
 private static int checks;
 private static void ok(boolean b){if(!b)throw new AssertionError("support catalog "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  var original=CorrectedOrdinarySiteCatalog.verify(Files.readAllBytes(Path.of(args[0])),Files.readAllBytes(Path.of(args[1])));var dir=Path.of(args[2]);var idx=Files.readAllBytes(dir.resolve("index.json"));var review=new TreeMap<String,byte[]>();
  var doc=JsonParser.parseString(new String(idx,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("sites");
  for(var e:doc.entrySet())review.put(e.getKey(),Files.readAllBytes(dir.resolve(e.getValue().getAsJsonObject().get("code").getAsString()+".json")));
  var c=CorrectedSupportFieldCatalog.verify(idx,review,original);ok(c!=null&&c.slots().size()==4&&original.slots().size()==40);
  for(String slot:c.slots()){var r=c.site(slot);ok(r.exact(original));var a=r.root();ok(a==CorrectedSupportFieldCatalog.root(slot));
   ok(r.site().realm().equals("Zapdos")?a.family().equals("F061")&&a.role()==6&&a.percent()==88&&a.affinity().equals("grass")&&a.castTicks()==4&&a.cooldownTicks()==100:a.family().equals("F074")&&a.role()==5&&a.percent()==85&&a.affinity().equals("normal")&&a.castTicks()==4&&a.cooldownTicks()==80);
  }
  var first=review.firstKey();review.put(first,review.get(review.lastKey()));ok(CorrectedSupportFieldCatalog.verify(idx,review,original)==null);
  ok(CorrectedSupportFieldCatalog.root("frostpine-hollow/bed-01")==null);
  System.out.println("Corrected support field catalog checks="+checks+"; exact four original sites, no activation");
 }
}
