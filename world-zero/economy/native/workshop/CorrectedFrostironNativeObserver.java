package origins.workshop;
import java.lang.reflect.*;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.*;
import com.google.gson.*;
import origins.iceglass.CorrectedCommercialProjection;
import net.minecraft.*;
/** Actual corrected native direct attacks and independently admitted bench input.
 * No sample item payout, old marker gate, callback registration or native activation.
 */
final class CorrectedFrostironNativeObserver{
 static final String SAMPLE="origins/corrected-frostiron-qualification/1/hit",COMMERCIAL="origins/corrected-frostiron-paid/1/observation";
 record Face(String key,double x,double y,double z,double sx,double sy,double sz,double range){}
 static final Map<String,Face> FACES=Map.of("west",new Face("west",-1680.84,117,-1655.5,-1680.5,117,-1655.5,.78),"lee",new Face("lee",-1677.84,117,-1656.5,-1677.5,117,-1656.5,.78),"upper",new Face("upper",-1670.5,118,-1653.16,-1670.5,118,-1653.5,.78),"commercial",new Face("commercial",-1692.81,85.18,-1966.5,-1692.5,84,-1966.5,.72));
 record Common(UUID owner,UUID world,UUID deployment,UUID session,UUID marker,int selected,int leave,int level,String runtime){}
 record SampleSeat(Common common,String face,String markerProof,String originProof,String profileProof){}
 record CommercialSeat(Common common,UUID serial,String action,int grade,int minerXP,int smithXP,List<String> qualification,String authProof){CommercialSeat{qualification=List.copyOf(qualification);}}
 interface Host{
  SampleSeat exactSampleSeat(class_3218 w,class_3222 p,class_8150 marker);
  boolean exactDurableSampleMarkerAndProfile(class_3218 w,class_3222 p,class_8150 marker,SampleSeat seat);
  CommercialSeat exactCommercialSeat(class_3218 w,class_3222 p,class_8150 marker,String action,int grade);
  boolean exactDurableCommercialQualificationAndMarker(class_3218 w,class_3222 p,class_8150 marker,CommercialSeat seat);
 }
 private final CorrectedProfessionEconomyUnit.Seat active;private final Host host;private final Field connection,attack;private final Method hitTick,hitOwner;
 private CorrectedFrostironNativeObserver(CorrectedProfessionEconomyUnit.Seat a,Host h,Field c,Field f,Method t,Method o){active=a;host=h;connection=c;attack=f;hitTick=t;hitOwner=o;}
 static CorrectedFrostironNativeObserver composed(CorrectedProfessionEconomyUnit.Seat seat,Host h)throws Exception{
  if(seat==null||!seat.current()||h==null)return null;var c=class_8609.class.getDeclaredField("field_45013");var a=class_8150.class.getDeclaredField("field_42633");var t=a.getType().getDeclaredMethod("comp_1285");var o=a.getType().getDeclaredMethod("comp_1284");if(c.getType()!=class_2535.class||t.getReturnType()!=long.class||o.getReturnType()!=UUID.class||!c.trySetAccessible()||!a.trySetAccessible()||!t.trySetAccessible()||!o.trySetAccessible())return null;return new CorrectedFrostironNativeObserver(seat,h,c,a,t,o);
 }
 static final class Observation{
  private final String domain;private final byte[] raw;
  private Observation(String d,JsonObject o){domain=d;raw=CorrectedFrostironCommercialReceipt.canonical(o);}
  byte[] canonical(){return raw.clone();}
  byte[] seal(byte[] key)throws Exception{if(key==null||key.length!=32||Arrays.equals(key,new byte[32]))throw new IllegalArgumentException("exact native commercial key");var mac=javax.crypto.Mac.getInstance("HmacSHA256");mac.init(new javax.crypto.spec.SecretKeySpec(key,"HmacSHA256"));mac.update((domain+"\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(raw);}
 }
 // Historical PAID first service is validated by the concrete Host against the retained native receipt,
 // never by legacy owxw_r1/owsuv_step scoreboard aliases.
 private boolean actor(class_3218 w,class_3222 p,Common c){
  if(c==null||!active.acceptsActor(w,p,c.runtime)||!p.method_5667().equals(c.owner)||!active.scope().world().equals(c.world)||!active.scope().deployment().equals(c.deployment)||c.level<6||c.level>10||c.selected<0||c.selected>8||c.selected!=p.method_31548().field_7545||c.leave<0||c.leave!=NativeGatherCallback.score(w,p,"owrp_leaves")||NativeGatherCallback.score(w,p,"owz_realm")!=1||NativeGatherCallback.score(w,p,"owz_entry_safe")!=0||NativeGatherCallback.score(w,p,"owzp_lv")!=c.level||!p.method_24828()||p.field_13974.method_14257().method_8379()!=2||NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owic_gate")!=0||NativeGatherCallback.score(w,class_9015.method_55422("#native_host"),"owic_host")!=0||NativeGatherCallback.score(w,class_9015.method_55422("#armed"),"owxmf_gate")!=0)return false;
  try{var s=w.method_8503();var handler=p.field_13987;var peer=handler==null?null:(class_2535)connection.get(handler);return s.method_18854()&&s.method_3828()&&s.method_3860()&&!s.method_3724()&&s.method_43500()&&s.method_30002()==w&&peer!=null&&!peer.method_10756()&&peer.method_10758()&&peer.method_10771()&&peer.method_10755() instanceof InetSocketAddress address&&address.getAddress()!=null&&s.method_3760().method_14614()&&s.method_3760().method_14587(p.method_7334())&&!s.method_3760().method_14569(p.method_7334());}catch(Exception|LinkageError e){return false;}
 }
 private boolean direct(class_3218 w,class_3222 p,class_8150 m,Face f,Common c){
  if(f==null||m==null||w.method_14190(m.method_5667())!=m||m.method_37908()!=w||!m.method_5805()||Math.abs(m.method_17681()-(f.key.equals("commercial")?.36f:.52f))>.01f||Math.abs(m.method_17682()-(f.key.equals("commercial")?1f:1.2f))>.01f||!m.method_5667().equals(c.marker)||!m.method_5752().equals(Set.of("origins.corrected.frostiron."+f.key))||!NativeGatherCallback.close(m.method_23317()-f.x,m.method_23318()-f.y,m.method_23321()-f.z,.04)||!NativeGatherCallback.close(p.method_23317()-f.sx,p.method_23318()-f.sy,p.method_23321()-f.sz,f.range)||!p.method_6057(m)||!CorrectedFrostironShape.blocks(w,f.key.equals("commercial")))return false;
  try{var matches=w.method_8390(class_8150.class,new class_238(f.x-.1,f.y-.1,f.z-.1,f.x+.1,f.y+.1,f.z+.1),x->x.method_5752().contains("origins.corrected.frostiron."+f.key));Object hit=attack.get(m);return matches.size()==1&&matches.getFirst()==m&&m.method_49107()==p&&hit!=null&&Long.valueOf(w.method_8510()).equals(hitTick.invoke(hit))&&p.method_5667().equals(hitOwner.invoke(hit));}catch(Exception|LinkageError e){return false;}
 }
 private static JsonObject base(Common c,long tick,String domain){
  var o=new JsonObject();o.addProperty("schema",domain);o.addProperty("source",CorrectedFrostironCommercialReceipt.SOURCE);o.addProperty("owner",c.owner.toString());o.addProperty("world",c.world.toString());o.addProperty("deployment",c.deployment.toString());o.addProperty("session",c.session.toString());o.addProperty("tick",tick);o.addProperty("leave",c.leave);o.addProperty("level",c.level);return o;
 }
 private static boolean hashes(String... values){return Arrays.stream(values).allMatch(NativeCaptureStockReceipt::hash);}
 Observation sample(class_3218 w,class_3222 p,class_8150 m){
  if(w==null||p==null||m==null)return null;try{var s=host.exactSampleSeat(w,p,m);if(s==null||s.face.equals("commercial")||!actor(w,p,s.common)||!direct(w,p,m,FACES.get(s.face),s.common)||!p.method_6047().method_7960()||!hashes(s.markerProof,s.originProof,s.profileProof)||!host.exactDurableSampleMarkerAndProfile(w,p,m,s)||!s.equals(host.exactSampleSeat(w,p,m)))return null;
   long tick=w.method_8510();var c=s.common;var o=base(c,tick,SAMPLE);o.addProperty("stage",active.scope().stage());o.addProperty("geometry",active.scope().geometry());o.addProperty("packset",active.scope().packset());o.addProperty("event",UUID.nameUUIDFromBytes((SAMPLE+"/"+CorrectedFrostironCommercialReceipt.SOURCE+"/"+c.owner+"/"+c.session+"/"+s.face+"/"+c.marker+"/"+tick).getBytes(StandardCharsets.US_ASCII)).toString());o.addProperty("marker",c.marker.toString());o.addProperty("markerProof",s.markerProof);o.addProperty("face",s.face);o.addProperty("originProof",s.originProof);o.addProperty("profileProof",s.profileProof);return new Observation(SAMPLE,o);
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 Observation commercial(class_3218 w,class_3222 p,class_8150 marker,String action,int grade){
  if(w==null||p==null||action==null||CorrectedFrostironCommercialReceipt.lane(action).isEmpty()||grade<1||grade>3)return null;
  try{var s=host.exactCommercialSeat(w,p,marker,action,grade);if(s==null||!actor(w,p,s.common)||!action.equals(s.action)||grade!=s.grade||s.serial==null||s.minerXP<96||s.minerXP>720||s.smithXP<0||s.smithXP>576||(!action.equals("issue")&&!action.equals("harvest")&&s.smithXP<40)||s.qualification.size()!=3||new HashSet<>(s.qualification).size()!=3||!s.qualification.stream().allMatch(NativeCaptureStockReceipt::hash)||!hashes(s.authProof))return null;
   boolean harvest=action.equals("harvest");if(harvest?(grade!=1||!direct(w,p,marker,FACES.get("commercial"),s.common)):(marker!=null||s.common.marker!=null||!CorrectedFrostironShape.exact(w,p,false)))return null;
   var c=s.common;var slots=CorrectedCommercialProjection.read(CorrectedRecurringToolWriter.inventory(p),c.selected,w.method_30349());if(slots==null)return null;var tools=slots.stream().filter(x->x!=null&&x.pickOwner()!=null).toList();
   if(action.equals("issue")?(!tools.isEmpty()||grade!=1): (tools.size()!=1||!tools.getFirst().equals(slots.get(c.selected))||!c.owner.equals(tools.getFirst().pickOwner())||!s.serial.equals(tools.getFirst().serial())||harvest&&tools.getFirst().uses()<3))return null;
   if(!host.exactDurableCommercialQualificationAndMarker(w,p,marker,s)||!s.equals(host.exactCommercialSeat(w,p,marker,action,grade)))return null;
   long tick=w.method_8510();var o=base(c,tick,COMMERCIAL);o.addProperty("nonce",UUID.nameUUIDFromBytes((COMMERCIAL+"/"+CorrectedFrostironCommercialReceipt.SOURCE+"/"+c.owner+"/"+c.session+"/"+action+"/"+s.serial+"/"+c.marker+"/"+tick).getBytes(StandardCharsets.US_ASCII)).toString());o.addProperty("serial",s.serial.toString());o.addProperty("action",action);o.addProperty("grade",grade);if(c.marker==null)o.add("marker",JsonNull.INSTANCE);else o.addProperty("marker",c.marker.toString());o.addProperty("minerXP",s.minerXP);o.addProperty("smithXP",s.smithXP);var proof=new JsonArray();s.qualification.forEach(proof::add);o.add("qualification",proof);o.addProperty("authProof",s.authProof);return new Observation(COMMERCIAL,o);
  }catch(RuntimeException|LinkageError denied){return null;}
 }
}
