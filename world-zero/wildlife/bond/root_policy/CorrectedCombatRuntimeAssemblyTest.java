package origins.partybond.root;
import java.nio.file.*;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import origins.nativeproof.CorrectedOrdinarySiteCatalog;
/** Actual native classpath offline preparation and scope refusal. No simulated
 * authenticated actor/profile, no gear or room authority fabricated. */
public final class CorrectedCombatRuntimeAssemblyTest{
 private static int checks;private static void ok(boolean b){if(!b)throw new AssertionError("assembly "+checks);checks++;}
 public static void main(String[] args)throws Exception{
  Path roots=Path.of(args[0]),curve=Path.of(args[1]),classTree=Path.of(args[2]),guardianTree=Path.of(args[3]);
  var world=new UUID(0,1);var deployment=new UUID(0,2);var game=new Thread("not-current-native");byte[] a=new byte[32],b=new byte[32];for(int i=0;i<32;i++){a[i]=(byte)i;b[i]=(byte)(i+33);}
  var cap=new SecretKeySpec(a,"HmacSHA256");var resource=new SecretKeySpec(b,"HmacSHA256");String cp=CorrectedOrdinarySiteCatalog.sha(a),rp=CorrectedOrdinarySiteCatalog.sha(b);Path temp=Files.createTempDirectory("origins-class-assembly-");
  try{
   Path cd=temp.resolve("cooldown"),res=temp.resolve("resources");
   var p=CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,world,deployment,roots,curve,classTree,guardianTree,cd,res,cap,cp,60,resource,rp,true,null,null);
   ok(p!=null&&Files.isRegularFile(cd)&&Files.isRegularFile(res));
   var reopened=CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,world,deployment,roots,curve,classTree,guardianTree,cd,res,cap,cp,60,resource,rp,false,null,null);ok(reopened!=null);
   try{CorrectedCombatRuntimeAssembly.prepareOffThread(true,Thread.currentThread(),world,deployment,roots,curve,classTree,guardianTree,cd,res,cap,cp,60,resource,rp,false,null,null);throw new AssertionError("native thread I/O");}catch(java.io.IOException denied){checks++;}
   try{CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,world,deployment,roots,curve,classTree,classTree,cd,res,cap,cp,60,resource,rp,false,null,null);throw new AssertionError("wrong Guardian tree");}catch(java.io.IOException denied){checks++;}
   try{CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,world,deployment,roots,curve,guardianTree,guardianTree,cd,res,cap,cp,60,resource,rp,false,null,null);throw new AssertionError("wrong historical class tree");}catch(IllegalArgumentException denied){checks++;}
   try{CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,world,deployment,roots,curve,classTree,guardianTree,cd,res,cap,cp,60,cap,cp,false,null,null);throw new AssertionError("affinity/resource key alias");}catch(java.io.IOException denied){checks++;}
   try{CorrectedCombatRuntimeAssembly.prepareOffThread(true,game,world,new UUID(0,3),roots,curve,classTree,guardianTree,cd,res,cap,cp,60,resource,rp,false,null,null);throw new AssertionError("foreign deployment");}catch(java.io.IOException denied){checks++;}
   ok(CorrectedCombatRuntimeAssembly.candidate(false,null,null,null,null,null,null,null,null,null,null,null,null,null,p)==null);
   ok(CorrectedCombatRuntimeAssembly.candidate(true,null,null,null,null,null,null,null,null,null,null,null,null,null,p)==null);
   ok(new CorrectedCombatRuntimeAssembly.RoomGeometry(new Object(),new Object(),0,0,0,1,2,3).valid());
   ok(!new CorrectedCombatRuntimeAssembly.RoomGeometry(new Object(),new Object(),0,0,0,0,2,3).valid());
   ok(!new CorrectedCombatRuntimeAssembly.RoomGeometry(null,new Object(),0,0,0,1,2,3).valid());
   Object worldIdentity=new Object(),roomIdentity=new Object();
   var exactRoom=new CorrectedCombatRuntimeAssembly.RoomGeometry(roomIdentity,new Object(),0,0,0,1,2,3);
   ok(CorrectedCombatRuntimeAssembly.profileRoomCompatible(worldIdentity,worldIdentity,null));
   ok(!CorrectedCombatRuntimeAssembly.profileRoomCompatible(worldIdentity,roomIdentity,null));
   ok(!CorrectedCombatRuntimeAssembly.profileRoomCompatible(worldIdentity,worldIdentity,exactRoom));
   ok(CorrectedCombatRuntimeAssembly.profileRoomCompatible(worldIdentity,roomIdentity,exactRoom));
   ok(!CorrectedCombatRuntimeAssembly.profileRoomCompatible(worldIdentity,new Object(),exactRoom));
   var blankUnit=new CorrectedCombatBondCompositionUnit(null,null,null,null,null,null,null);
   ok(blankUnit.currentSignatureAffinity(null,null,0,null)==null);
   ok(CorrectedSignatureAffinityWitness.observe(null,null,null,0)==null);
   ok(blankUnit.reserveSignatureAffinity(null,null,0,null,null,null)==null);
   ok(blankUnit.retainedSignatureAffinity(null,null,0,null,null,null,null)==null);
   ok(CorrectedSignatureAffinityWitness.reserve(blankUnit,null,null)==null);
  }finally{try(var walk=Files.walk(temp)){for(Path p:walk.sorted(Comparator.reverseOrder()).toList())Files.delete(p);}}
  System.out.println("Corrected combat runtime assembly checks="+checks+"; exact dual trees/keys/durable preparation and no fake native actor");
 }
}
