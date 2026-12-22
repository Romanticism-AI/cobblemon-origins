package origins.workshop;
import java.util.*;
import net.minecraft.*;
/** Detached canonical starter issuer tool identity, no actual issuance. */
final class Stage33GatherToolIdentityFixture{
 static final Map<String,String> TOOLS=Stage33GatherContinuityReceipt.TOOL_TEXT;
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var r=class_7887.method_46817();
  for(var k:new TreeSet<>(TOOLS.keySet())){
   var item=WorkshopNativeProjectionTest.stack(TOOLS.get(k),r);var c=WorkshopNativeProjection.cell(item,r);
   if(!c.digest().equals(WorkshopNativeProjection.digest(TOOLS.get(k))))throw new AssertionError("noncanonical actual tool identity "+k+" "+c.digest()+" "+WorkshopNativeProjection.digest(TOOLS.get(k)));
   System.out.println("stage33_tool,"+k+","+c.digest());
  }
 }
}
