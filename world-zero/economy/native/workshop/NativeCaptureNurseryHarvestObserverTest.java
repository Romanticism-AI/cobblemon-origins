package origins.workshop;
import com.google.gson.JsonParser;
import java.nio.file.*;
import java.util.*;
final class NativeCaptureNurseryHarvestObserverTest{
 static void need(boolean b){if(!b)throw new AssertionError("native nursery harvest marker fixture");}
 public static void main(String[] args)throws Exception{
  var raw=Files.readAllBytes(Path.of(args[0]));need(FinalPhysicalStageScope.digest(raw).equals(NativeCaptureNurseryPlacement.LAYOUT));
  var layout=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();int count=0;
  var owner=new UUID(0,1);var marker=new UUID(0,2);String geometry="a".repeat(64);
  for(var row:layout.getAsJsonArray("nodes")){
   var n=row.getAsJsonObject();String id=n.get("id").getAsString(),realm=n.get("realm").getAsString(),output=n.get("materialOutput").getAsString();var cells=new ArrayList<NativeCaptureNurserySite.Cell>();
   for(var entry:n.getAsJsonArray("states")){
    var c=entry.getAsJsonObject();var p=c.getAsJsonArray("at");var state=c.getAsJsonObject("state");var props=new HashMap<String,String>();
    if(state.has("Properties"))for(var e:state.getAsJsonObject("Properties").entrySet())props.put(e.getKey(),e.getValue().getAsString());
    cells.add(new NativeCaptureNurserySite.Cell(p.get(0).getAsInt(),p.get(1).getAsInt(),p.get(2).getAsInt(),new NativeCaptureNurseryPalette.State(state.get("Name").getAsString(),props)));
   }
   String soil=output.equals(NativeCaptureBallStock.RAW)?null:realm.equals("Zapdos")?"minecraft:dirt":"minecraft:podzol";
   var c=new NativeCaptureNurserySite.Candidate(id,geometry,NativeCaptureNurseryPlacement.LAYOUT,soil,cells);
   var m=NativeCaptureNurseryHarvestObserver.marker(c);need(m!=null&&m.width()==.42f);
   var stance=n.getAsJsonArray("stance");double dx=stance.get(0).getAsInt()+.5-m.x(),dz=stance.get(2).getAsInt()+.5-m.z();
   need(Math.hypot(dx,dz)<.7&&Math.hypot(dx,dz)>.4);
   long tick=1L<<40;var event=NativeCaptureNurseryHarvestObserver.event(geometry,owner,id,marker,tick);
   need(event.equals(NativeCaptureNurseryHarvestObserver.event(geometry,owner,id,marker,tick))&&!event.equals(NativeCaptureNurseryHarvestObserver.event(geometry,owner,id,marker,tick+1)));
   try{NativeCaptureNurseryHarvestObserver.event(FinalPhysicalStageScope.GEOMETRY,owner,id,marker,tick);throw new AssertionError("legacy hit event alias");}catch(IllegalArgumentException accepted){}
   count++;
  }
  need(count==15&&NativeCaptureNurseryHarvestObserver.explicitReview(false,null).observe(null,null,null)==null);
  try{NativeCaptureNurseryHarvestObserver.explicitReview(true,null);throw new AssertionError("unapproved observer");}catch(IllegalStateException expected){}
  System.out.println("PASS 15 strict candidate marker geometries, 64-bit saved world hit clock, old scope alias refused, no native registration");
 }
}
