package origins.fishing;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
/** Real native RegionFile/NBT absent, retained entity/Pokemon, malformed chunk.
 * Detached files only; never mint actual TerminalProof Receipt.
 */
final class CorrectedFishingTerminalReadbackTest{
 static void need(boolean b){if(!b)throw new AssertionError("exact corrected Fishing terminal readback");}
 static byte[] region(Path dir,class_2487 root)throws Exception{
  Path file=dir.resolve("r.-3.-1.mca");Files.deleteIfExists(file);
  try(var region=new class_2861(new class_9240("origins-fishing-terminal-detached",class_1937.field_25179,"entities"),file,dir,false)){try(var out=region.method_21881(new class_1923(-81,-28))){class_2507.method_10628(root,out);}region.method_26981();}
  return Files.readAllBytes(file);
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var dir=Files.createTempDirectory("origins-fishing-terminal-test-");var name=Path.of("r.-3.-1.mca");
  var entity=new UUID(0,80);var pokemon=new UUID(0,81);var root=new class_2487();root.method_10569("DataVersion",3955);root.method_10539("Position",new int[]{-81,-28});var list=new class_2499();root.method_10566("Entities",list);
  try{
   need(CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   var e=new class_2487();e.method_10582("id","cobblemon:pokemon");e.method_25927("UUID",new UUID(0,82));var p=new class_2487();p.method_25927("UUID",new UUID(0,83));e.method_10566("Pokemon",p);list.add(e);
   need(CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   e.method_25927("UUID",entity);need(!CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   e.method_25927("UUID",new UUID(0,82));p.method_25927("UUID",pokemon);need(!CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   p.method_25927("UUID",new UUID(0,83));list.add(e.method_10553());need(!CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   list.remove(1);root.method_10539("Position",new int[]{-80,-28});need(!CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   root.method_10539("Position",new int[]{-81,-28});e.method_10551("Pokemon");need(!CorrectedFishingTerminalProof.readImmutableAbsent(region(dir,root),name,entity,pokemon));
   need(CorrectedFishingTerminalProof.readImmutableAbsent(new byte[8192],name,entity,pokemon));need(!CorrectedFishingTerminalProof.readImmutableAbsent(new byte[8191],name,entity,pokemon));need(!CorrectedFishingTerminalProof.readImmutableAbsent(new byte[8192],Path.of("r.-2.-1.mca"),entity,pokemon));
   System.out.println("PASS exact native 1.21.1 Fishing entity absence RegionFile test (10 checks; positive absence, foreign and retained aliases refused); no live terminal token.");
  }finally{Files.deleteIfExists(dir.resolve("r.-3.-1.mca"));Files.deleteIfExists(dir);}
 }
}
