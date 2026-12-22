package origins.workshop;
import com.google.gson.JsonParser;
import java.nio.file.*;
import java.util.*;
import net.minecraft.class_2338;
final class NativeCaptureNurseryTerrainGuardTest{
 static void need(boolean b){if(!b)throw new AssertionError("native nursery terrain guard");}
 public static void main(String[] args)throws Exception{
  if(args.length!=1)throw new IllegalArgumentException("exact survey path");
  var raw=Files.readAllBytes(Path.of(args[0]));need(FinalPhysicalStageScope.digest(raw).equals(NativeCaptureStockReceipt.SURVEY));
  var realms=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonObject("realms");
  var expected=new HashSet<NativeCaptureNurseryProtection.Pos>();
  for(var realm:realms.entrySet())for(var row:realm.getValue().getAsJsonObject().getAsJsonArray("nodes")){
   var h=row.getAsJsonObject().getAsJsonArray("host");var s=row.getAsJsonObject().getAsJsonArray("stance");
   for(var p:List.of(h,s))for(int dy=-1;dy<=1;dy++)expected.add(new NativeCaptureNurseryProtection.Pos(p.get(0).getAsInt(),p.get(1).getAsInt()+dy,p.get(2).getAsInt()));
  }
  need(expected.equals(NativeCaptureNurseryProtection.SOURCE_GUARDS)&&expected.size()==90);
  for(var p:expected){
   var b=new class_2338(p.x(),p.y(),p.z());
   need(NativeCaptureNurseryProtection.localProtected(b)&&NativeCaptureNurseryTerrainGuard.pistonNear(b)&&NativeCaptureNurseryTerrainGuard.pistonNear(new class_2338(p.x()+14,p.y(),p.z())));
  }
  need(!NativeCaptureNurseryTerrainGuard.pistonNear(new class_2338(0,64,0)));
  var old=new ArrayList<>(List.of(new class_2338(0,64,0)));NativeCaptureNurseryTerrainGuard.restrictExplosion(null,old);need(old.size()==1);
  need(!NativeCaptureNurseryTerrainGuard.denyStateWrite(null,new class_2338(0,64,0),null));
  System.out.println("PASS 90 exact survey guard positions, conservative near-piston envelope, unbound terrain remains unchanged; no active world");
 }
}
