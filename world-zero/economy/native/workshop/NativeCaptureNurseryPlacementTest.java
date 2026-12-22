package origins.workshop;
import com.google.gson.JsonParser;
import java.nio.file.*;
import java.util.*;
final class NativeCaptureNurseryPlacementTest{
 static void need(boolean b){if(!b)throw new AssertionError("native nursery prepared placement order");}
 public static void main(String[] args)throws Exception{
  if(args.length!=1)throw new IllegalArgumentException("exact palette plan evidence path");
  var raw=Files.readAllBytes(Path.of(args[0]));
  need(FinalPhysicalStageScope.digest(raw).equals(NativeCaptureNurseryPlacement.LAYOUT));
  var layout=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.UTF_8)).getAsJsonObject();int future=0,ore=0,ordered=0;
  for(var row:layout.getAsJsonArray("nodes")){
   var n=row.getAsJsonObject();String id=n.get("id").getAsString(),realm=n.get("realm").getAsString(),output=n.get("materialOutput").getAsString();
   var cells=new ArrayList<NativeCaptureNurserySite.Cell>();
   for(var entry:n.getAsJsonArray("states")){
    var c=entry.getAsJsonObject();var p=c.getAsJsonArray("at");var state=c.getAsJsonObject("state");var props=new HashMap<String,String>();
    if(state.has("Properties"))for(var e:state.getAsJsonObject("Properties").entrySet())props.put(e.getKey(),e.getValue().getAsString());
    cells.add(new NativeCaptureNurserySite.Cell(p.get(0).getAsInt(),p.get(1).getAsInt(),p.get(2).getAsInt(),new NativeCaptureNurseryPalette.State(state.get("Name").getAsString(),props)));
   }
   String soil=output.equals(NativeCaptureBallStock.RAW)?null:realm.equals("Zapdos")?"minecraft:dirt":"minecraft:podzol";
   var c=new NativeCaptureNurserySite.Candidate(id,NativeCaptureNurseryPlacement.GROUNDWORKS,NativeCaptureNurseryPlacement.LAYOUT,soil,cells);
   var order=NativeCaptureNurseryPlacement.placementOrder(c);need(order!=null&&NativeCaptureNurseryPlacement.review(null,c)==null);
   if(output.equals(NativeCaptureBallStock.RAW)){need(order.isEmpty());ore++;}
   else{need(order.getFirst().state().name().equals(NativeCaptureNurseryPalette.LOG)&&order.getLast().state().name().equals(NativeCaptureNurseryPalette.APR));future++;ordered+=order.size();}
   need(NativeCaptureNurseryPlacement.placementOrder(new NativeCaptureNurserySite.Candidate(id,FinalPhysicalStageScope.GEOMETRY,c.layoutProof(),soil,cells))==null);
  }
  need(ore==3&&future==12&&ordered==61);
  System.out.println("PASS exact groundworks-linked 15 native preflight plans, ordered 61 future genuine crop states, three existing real ores; no world or mutation");
 }
}
