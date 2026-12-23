package origins.fishing;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
/** Detached actual native RegionFile entity NBT fixture, no game or Cobblemon entity construction. */
final class CorrectedFishingEntityReadbackTest{
 static void need(boolean ok){if(!ok)throw new AssertionError("exact Fishing saved entity native readback");}
 static byte[] region(Path dir,class_2487 root)throws Exception{
  Path file=dir.resolve("r.-3.-1.mca");Files.deleteIfExists(file);
  try(var region=new class_2861(new class_9240("origins-fishing-detached",class_1937.field_25179,"entities"),file,dir,false)){try(var out=region.method_21881(new class_1923(-81,-28))){class_2507.method_10628(root,out);}region.method_26981();}
  return Files.readAllBytes(file);
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var temp=Files.createTempDirectory("origins-fishing-native-entity-test-");
  UUID entity=new UUID(0,10),pokemon=new UUID(0,11);var p=new class_2487();p.method_25927("UUID",pokemon);p.method_10582("Species","cobblemon:psyduck");p.method_10569("Level",3);
  var e=new class_2487();e.method_10582("id","cobblemon:pokemon");e.method_25927("UUID",entity);e.method_10566("Pokemon",p);var root=new class_2487();root.method_10569("DataVersion",3955);root.method_10539("Position",new int[]{-81,-28});var list=new class_2499();list.add(e);root.method_10566("Entities",list);
  try{
   byte[] bytes=region(temp,root);need(e.equals(CorrectedFishingNativeProof.readImmutableEntity(bytes,Path.of("r.-3.-1.mca"),-81,-28,entity,p)));
   var wrong=p.method_10553();wrong.method_25927("UUID",new UUID(0,12));need(CorrectedFishingNativeProof.readImmutableEntity(bytes,Path.of("r.-3.-1.mca"),-81,-28,entity,wrong)==null);
   list.add(e.method_10553());bytes=region(temp,root);need(CorrectedFishingNativeProof.readImmutableEntity(bytes,Path.of("r.-3.-1.mca"),-81,-28,entity,p)==null);
   list.remove(1);root.method_10539("Position",new int[]{-80,-28});bytes=region(temp,root);need(CorrectedFishingNativeProof.readImmutableEntity(bytes,Path.of("r.-3.-1.mca"),-81,-28,entity,p)==null);
   // Do not load the typed Cobblemon spawner in this detached native reference; the released access widener is intentionally not applied here.
   System.out.println("PASS native RegionFile exact detached entity and Pokémon NBT, duplicate/foreign/position refusals; no actual native spawn or save.");
  }finally{Files.deleteIfExists(temp.resolve("r.-3.-1.mca"));Files.deleteIfExists(temp);}
 }
}
