package origins.workshop;
import com.google.gson.JsonParser;
import java.nio.file.*;
import java.util.*;
import net.minecraft.class_2338;
final class NativeCaptureNurseryProtectionTest{
 static void need(boolean b){if(!b)throw new AssertionError("native nursery protection fixture");}
 public static void main(String[] args)throws Exception{
  if(args.length!=2)throw new IllegalArgumentException("groundworks and palette proof paths");
  var ground=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonObject();
  var layout=JsonParser.parseString(Files.readString(Path.of(args[1]))).getAsJsonObject();
  var expected=new HashSet<NativeCaptureNurseryProtection.Pos>();int ores=0,crop=0;
  for(var row:ground.getAsJsonArray("details"))for(var c:row.getAsJsonObject().getAsJsonArray("changes")){
   var obj=c.getAsJsonObject();var a=obj.getAsJsonArray("at");
   if(obj.get("kind").getAsString().equals("real_ore_node"))ores++;
   var p=new NativeCaptureNurseryProtection.Pos(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());need(expected.add(p));
  }
  for(var row:layout.getAsJsonArray("nodes")){
   var n=row.getAsJsonObject();if(!n.get("materialOutput").getAsString().equals(NativeCaptureBallStock.APR))continue;
   for(var c:n.getAsJsonArray("states")){
    var a=c.getAsJsonObject().getAsJsonArray("at");
    var p=new NativeCaptureNurseryProtection.Pos(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());need(expected.add(p));crop++;
   }
  }
  need(expected.equals(NativeCaptureNurseryProtection.RESERVED)&&expected.size()==122&&ores==3&&crop==61);
  for(var p:expected)need(NativeCaptureNurseryProtection.reserved(new class_2338(p.x(),p.y(),p.z())));
  need(!NativeCaptureNurseryProtection.reserved(new class_2338(0,0,0))&&!NativeCaptureNurseryProtection.denyOrdinary(null,null));
  try{NativeCaptureNurseryProtection.explicitReview(true,null,null,null,null);throw new AssertionError("unapproved protection mounted");}catch(IllegalStateException expectedError){}
  System.out.println("PASS 122 exact reserved physical/future crop cells, including all three real copper nodes; no active world or registration");
 }
}
