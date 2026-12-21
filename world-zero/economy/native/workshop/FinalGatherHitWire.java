package origins.workshop;
import com.google.gson.JsonObject;
import java.util.UUID;
/** Typed observer success to canonical final-stage wire, no receiver/authentication transport. */
final class FinalGatherHitWire{
 static byte[] encode(NativeFinalGatherObserver.Hit h){if(h==null)return null;return encode(h.event(),h.owner(),h.world(),h.session(),h.stage(),h.alias(),h.pool(),h.marker(),h.serial(),h.tick(),h.source(),h.origin(),h.leaveCount(),NativeFinalGatherObserver.PROVIDER);}
 static byte[] encode(NativeStormfernObserver.Hit h){if(h==null)return null;return encode(h.event(),h.owner(),h.world(),h.session(),h.stage(),h.alias(),h.site(),h.marker(),h.serial(),h.tick(),h.sourceSha(),h.origin(),h.leaveCount(),NativeStormfernObserver.PROVIDER);}
 private static byte[] encode(UUID event,UUID owner,UUID world,UUID session,String stage,String alias,String pool,UUID marker,UUID serial,long tick,String source,int origin,int leaves,String provider){
  if(!FinalPhysicalStageScope.GEOMETRY.equals(stage)||!WorkshopNativeProjection.uuid(event)||!WorkshopNativeProjection.uuid(owner)||!WorkshopNativeProjection.uuid(world)||!WorkshopNativeProjection.uuid(session)||!WorkshopNativeProjection.uuid(marker)||!WorkshopNativeProjection.uuid(serial)||!WorkshopNativeProjection.hash(source)||!WorkshopNativeProjection.hash(provider)||tick<0||tick>Long.MAX_VALUE-701||origin<1||origin>2||leaves<0||origin==1&&leaves!=0)return null;
  var o=new JsonObject();var h=new JsonObject();h.addProperty("event",event.toString());h.addProperty("owner",owner.toString());h.addProperty("world",world.toString());h.addProperty("session",session.toString());h.addProperty("stage",stage);h.addProperty("alias",alias);h.addProperty("pool",pool);h.addProperty("marker",marker.toString());h.addProperty("serial",serial.toString());h.addProperty("tick",tick);h.addProperty("source",source);h.addProperty("origin",origin);h.addProperty("leave_count",leaves);h.addProperty("direct",true);h.addProperty("authenticated",true);h.addProperty("loaded",true);h.addProperty("grounded",true);o.addProperty("schema","origins/final-native-gather-hit/1");o.addProperty("provider",provider);o.add("hit",h);return FinalGatherXpWire.canonical(o);
 }
}
