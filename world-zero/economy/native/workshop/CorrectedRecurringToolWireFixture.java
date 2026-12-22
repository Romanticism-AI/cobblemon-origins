package origins.workshop;
import com.google.gson.*;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
/** Actual detached native item-stack projections of three realm repair paths. */
final class CorrectedRecurringToolWireFixture{
 static void need(boolean b){if(!b)throw new AssertionError("routine tool exact fixture");}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var rows=JsonParser.parseString(Files.readString(Path.of(args[0]))).getAsJsonArray();
  for(var x:rows){var e=x.getAsJsonObject();var m=e.getAsJsonObject("fields");
   var mark=new CorrectedRecurringToolReceipt.Mark(new String(FinalGatherXpWire.canonical(m),java.nio.charset.StandardCharsets.US_ASCII));
   need(CorrectedRecurringToolReceipt.valid(mark));var orig=new class_1799[41];Arrays.fill(orig,class_1799.field_8037);
   int realm=CorrectedRecurringToolReceipt.n(m,"realm"),grade=CorrectedRecurringToolReceipt.n(m,"grade");var p=m.getAsJsonObject("plan");
   var b=e.getAsJsonArray("before");for(int j=0;j<41;j++){if(b.get(j).isJsonNull())continue;var c=b.get(j).getAsJsonObject();String item=j==0?CorrectedStarterToolReceipt.tool(realm,CorrectedRecurringToolReceipt.s(p,"owner"),CorrectedRecurringToolReceipt.s(m,"serial")):j==40?CorrectedRecurringToolReceipt.part(realm,grade):CorrectedStarterHarvestReceipt.output(realm,c.get("grade").getAsInt());orig[j]=Stage33CookPaidReceipt.item(item,reg);orig[j].method_7939(c.get("count").getAsInt());}
   var before=CorrectedStarterHarvestContinuationWireFixture.cells(b);if(!before.equals(WorkshopNativeProjection.read(orig,reg))){System.out.println(m.get("realm")+" "+m.get("kind")+" expected "+before+" actual "+WorkshopNativeProjection.read(orig,reg));}need(before.equals(WorkshopNativeProjection.read(orig,reg)));var next=CorrectedRecurringToolReceipt.prepare(mark,before,orig,reg);
   need(next!=null&&CorrectedStarterHarvestContinuationWireFixture.cells(e.getAsJsonArray("after")).equals(WorkshopNativeProjection.read(next,reg))&&before.equals(WorkshopNativeProjection.read(orig,reg)));
  }
  System.out.println("PASS four actual detached official native routine item-stack projections");
 }
}
