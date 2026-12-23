package origins.nativeproof;
import java.nio.file.Path;
import java.util.*;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
/** Native typed key/explicit-boundary tests only; no fake authenticated actor. */
public final class CorrectedClassFieldFactoryTest{
 private static int checks;
 private static void ok(boolean b){if(!b)throw new AssertionError("class field factory "+checks);checks++;}
 public static void main(String[] ignored)throws Exception{
  var keys=new TreeMap<String,SecretKey>();var pins=new TreeMap<String,String>();int n=1;
  for(String name:List.of("prepared","bound","insert","ticket","hit","flush","status")){
   byte[] raw=new byte[32];Arrays.fill(raw,(byte)n++);keys.put(name,new SecretKeySpec(raw,"HmacSHA256"));pins.put(name,CorrectedOrdinarySiteCatalog.sha(raw));
  }
  var cfg=new CorrectedClassFieldFactory.Config(Path.of("/tmp"),new byte[0],new byte[0],new byte[0],keys,pins);
  ok(CorrectedClassFieldFactory.keyPins(cfg,Set.of()));
  ok(!CorrectedClassFieldFactory.keyPins(cfg,Set.of(pins.get("prepared"))));
  var copy=new TreeMap<>(keys);copy.put("prepared",keys.get("bound"));ok(!CorrectedClassFieldFactory.keyPins(new CorrectedClassFieldFactory.Config(Path.of("/tmp"),new byte[0],new byte[0],new byte[0],copy,pins),Set.of()));
  var badPins=new TreeMap<>(pins);badPins.remove("status");ok(!CorrectedClassFieldFactory.keyPins(new CorrectedClassFieldFactory.Config(Path.of("/tmp"),new byte[0],new byte[0],new byte[0],keys,badPins),Set.of()));
  ok(CorrectedClassFieldFactory.prepareOffThread(false,null,null,null,null,null,Set.of(),Set.of(),cfg)==null);
  ok(CorrectedClassFieldFactory.prepareOffThread(true,Thread.currentThread(),null,null,null,null,Set.of(),Set.of(),cfg)==null);
  ok(CorrectedClassFieldFactory.prepareOffThread(true,new Thread(),null,null,null,null,Set.of(),Set.of(),cfg)==null);
  System.out.println("Corrected class field factory checks="+checks+"; independent keys, no fake active actor");
 }
}
