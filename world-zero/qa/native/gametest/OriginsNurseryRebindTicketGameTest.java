package origins.workshop;
import java.util.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Real stock ticket add/remove/TTL, isolated already-loaded test chunk.
 * No marker, runtime, player or production saved ring approval minted. */
public final class OriginsNurseryRebindTicketGameTest implements FabricGameTest{
 private static long count(class_3215 manager,class_1923 p){
  try{
   var m=class_3215.class.getDeclaredField("field_17252");var f=class_3204.class.getDeclaredField("field_13895");if(!m.trySetAccessible()||!f.trySetAccessible())throw new IllegalStateException("actual native ticket census");
   var rows=((Map<?,?>)f.get(m.get(manager))).get(p.method_8324());if(rows==null)return 0;long n=0;
   for(var t:(Iterable<?>)rows)if(t instanceof class_3228<?> q&&q.method_14281().toString().equals("origins_nursery_rebind"))n++;
   return n;
  }catch(Exception e){throw new IllegalStateException("actual native ticket census",e);}
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=200)
 public void nativeTemporaryTicketLifecycle(class_4516 c){
  var w=c.method_35943();var p=new class_1923(c.method_36052(new class_2338(1,2,1)));var manager=w.method_14178();var id=new UUID(0,4000);
  var tickets=new CorrectedCaptureNurseryRebindTickets(w);int radius=CorrectedCaptureNurseryRebindTickets.requiredRadius();boolean forced=w.method_17984().contains(p.method_8324());c.method_46226(radius>0&&count(manager,p)==0,"Actual native full dependency radius/ticket baseline");
  c.method_46226(!tickets.start(id,p.field_9181,p.field_9180,radius-1,w.method_8510())&&!tickets.any()&&count(manager,p)==0,"Insufficient saved dependency radius refused");
  c.method_46226(tickets.start(id,p.field_9181,p.field_9180,radius,w.method_8510())&&tickets.active(id)&&count(manager,p)==1,"Actual exact stock temporary ticket");
  c.method_46226(!tickets.start(new UUID(0,4001),p.field_9181,p.field_9180,radius,w.method_8510())&&count(manager,p)==1,"Bounded one live ticket");
  tickets.finish(id);c.method_46226(!tickets.any()&&count(manager,p)==0,"Exact native finish removes ticket");
  c.method_46226(tickets.start(id,p.field_9181,p.field_9180,radius,w.method_8510()),"Actual second temporary ticket in isolated test");
  tickets.close();c.method_46226(!tickets.any()&&count(manager,p)==0,"Native unmount clears ticket");
  c.method_46226(tickets.start(id,p.field_9181,p.field_9180,radius,w.method_8510())&&count(manager,p)==1,"Actual TTL native ticket");
  c.method_35951(90,()->{c.method_46226(count(manager,p)==0,"Native TTL failed to release actual ticket");tickets.timeout(w.method_8510());c.method_46226(!tickets.any()&&w.method_17984().contains(p.method_8324())==forced,"No persistent forced chunk mutation");System.out.println("ORIGINS_NURSERY_TEMP_TICKET PASS actualRadius="+radius+" noForcedChunk=true noOwner=true");c.method_36036();});
 }
}
