package origins.nativeproof;
import java.nio.file.*;
import java.util.*;
/** Detached exact source input refusal, no player/world/authenticated admission. */
public final class CorrectedPartyDungeonFactoryTest{
 private static void need(boolean v){if(!v)throw new AssertionError("exact factory input");}
 public static void main(String[] a)throws Exception{
  byte[] roots=Files.readAllBytes(Path.of(a[0]));need(CorrectedPartyDungeonFactory.exactLinkedRoots(roots));byte[] changed=roots.clone();changed[changed.length-2]^=1;need(!CorrectedPartyDungeonFactory.exactLinkedRoots(changed));
  var values=new HashMap<String,byte[]>();var pins=new HashMap<String,String>();int i=0;for(String n:List.of("permit","terminal","completion","survey","spawn","due")){byte[] k=new byte[32];Arrays.fill(k,(byte)++i);values.put(n,k);pins.put(n,Stage33SoloGuardianEventExporter.sha(k));}
  var exact=new CorrectedPartyDungeonFactory.Keys(values,pins);need(exact.exact());values.get("permit")[0]^=1;need(exact.exact());exact.values().get("permit")[0]^=1;need(exact.exact());need(!new CorrectedPartyDungeonFactory.Keys(values,pins).exact());
  Path providers=Path.of(a[1]).toRealPath();need(Stage33SurveyProgressWitness.reviewPhysicalPackset(providers).isPresent());
  var tmp=Files.createTempDirectory("origins-provider-only-");try{try(var paths=Files.list(providers)){for(var p:paths.toList())if(!p.getFileName().toString().equals(Full43NativeRoster.CORE_NAME))Files.copy(p,tmp.resolve(p.getFileName()));}need(Stage33SurveyProgressWitness.reviewPhysicalPackset(tmp).isEmpty());}finally{try(var p=Files.list(tmp)){for(var f:p.toList())Files.delete(f);}Files.delete(tmp);}
  System.out.println("PASS exact 90 linked roots, six independent key pins and defensive copy, actual 44-file Woodland core+providers accepted; isolated provider-only set refused. Detached inputs only.");
 }
}
