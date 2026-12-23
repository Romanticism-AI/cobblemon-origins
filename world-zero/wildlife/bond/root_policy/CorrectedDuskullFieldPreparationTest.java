package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import java.io.IOException;
/** Native-classpath input preparation and thread refusals, no authenticated actor. */
public final class CorrectedDuskullFieldPreparationTest{
 private static int checks;private static void check(boolean b){if(!b)throw new AssertionError("Duskull prepared "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  Path roots=Path.of(args[0]),catalog=Path.of(args[1]);var r=RootBondPolicy.readExact(roots);
  var world=new UUID(0,7);var game=new Thread("not-current-native-thread");Path dir=Files.createTempDirectory("origins-duskull-prepared-");
  try{
   var ledger=CorrectedDuskullCooldownLedger.open(dir.resolve("cooldowns"),world,true);
   var p=CorrectedDuskullFieldSource.prepare(true,game,world,roots,catalog,ledger);
   check(p!=null&&p.world().equals(world)&&p.sameRoots(r)&&!p.currentThread()&&p.ledger()==ledger);
   try{CorrectedDuskullFieldSource.prepare(true,Thread.currentThread(),world,roots,catalog,ledger);throw new AssertionError("native-thread filesystem read");}catch(IOException denied){checks++;}
   try{CorrectedDuskullFieldSource.prepare(false,game,world,roots,catalog,ledger);throw new AssertionError("implicit prepare");}catch(IOException denied){checks++;}
   try{CorrectedDuskullFieldSource.prepare(true,game,new UUID(0,8),roots,catalog,ledger);throw new AssertionError("foreign world preparation");}catch(IOException denied){checks++;}
   Path altered=dir.resolve("alter");Files.writeString(altered,"unreviewed");
   try{CorrectedDuskullFieldSource.prepare(true,game,world,roots,altered,ledger);throw new AssertionError("foreign review");}catch(IOException denied){checks++;}
   try{CorrectedDuskullFieldSource.prepare(true,game,world,altered,catalog,ledger);throw new AssertionError("foreign root");}catch(IOException denied){checks++;}
   check(CorrectedDuskullFieldSource.candidatePrepared(null,null,null,null,p,0)==null);
   check(NativeCorrectedDuskullGaze.fromFieldPrepared(null,null,null,null,null,p)==null);
  }finally{try(var walk=Files.walk(dir)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("Corrected Duskull field preparation checks="+checks+"; OFF exact input/thread refusals, no native actor");
 }
}
