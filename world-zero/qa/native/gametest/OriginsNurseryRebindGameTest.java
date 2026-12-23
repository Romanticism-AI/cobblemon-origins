package origins.workshop;
import java.util.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Stock actual InteractionEntity save fixture, not an ORIGINS installation
 * authority, authenticated player, reward, or production runtime mount. */
public final class OriginsNurseryRebindGameTest implements FabricGameTest {
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=400)
 public void actualSavedNurseryMarkerRoster(class_4516 c){
  var w=c.method_35943();var sites=CorrectedCaptureNurseryPlacement.SITES.stream().sorted(Comparator.comparing(NativeCaptureNurserySite.Candidate::id)).toList();
  // Entity storage requires actual FULL entity-ticking chunks, not a
  // synchronous block chunk lookup at a distant authored location.
  for(var site:sites){var g=CorrectedCaptureNurseryHarvestObserver.marker(site);c.method_46226(g!=null,"Exact authored marker location missing");w.method_17988((int)Math.floor(g.x())>>4,(int)Math.floor(g.z())>>4,true);}
  c.method_35951(40,()->{
   try{
    var width=class_8150.class.getDeclaredMethod("method_49109",float.class);var height=class_8150.class.getDeclaredMethod("method_49113",float.class);var response=class_8150.class.getDeclaredMethod("method_49112",boolean.class);c.method_46226(width.trySetAccessible()&&height.trySetAccessible()&&response.trySetAccessible(),"Actual stock InteractionEntity marker setters inaccessible");
    int i=0;var markers=new ArrayList<class_8150>();
    for(var site:sites){
     var g=CorrectedCaptureNurseryHarvestObserver.marker(site);var id=new UUID(0,300+i++);c.method_46226(w.method_14190(id)==null,"Native fixture marker UUID collision "+site.id());
     var m=class_1299.field_42623.method_5883(w);c.method_46226(m!=null,"Actual stock InteractionEntity creation failed "+site.id());m.method_5826(id);m.method_5814(g.x(),g.y(),g.z());width.invoke(m,g.width());height.invoke(m,g.height());response.invoke(m,true);
     c.method_46226(m.method_5780("owcapture."+site.id()),"Actual native tag add "+site.id());
     c.method_46226(w.method_8649(m),"Actual native marker spawn rejected "+site.id());markers.add(m);
    }
    c.method_35951(20,()->{for(var m:markers)c.method_46226(w.method_14190(m.method_5667())==m,"Actual saved marker loaded identity "+m.method_5667());c.method_46226(markers.size()==15,"Exact fifteen stock saved marker fixture census");w.method_14176(null,true,false);System.out.println("ORIGINS_NURSERY_SAVED_MARKERS PASS 15 actualStockInteraction=true noOwner=true noRuntime=true");c.method_36036();});
   }catch(Exception|LinkageError denied){throw new IllegalStateException("actual stock saved marker fixture failed",denied);}
  });
 }
}
