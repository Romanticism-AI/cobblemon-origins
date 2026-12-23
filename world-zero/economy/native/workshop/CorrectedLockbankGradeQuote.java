package origins.workshop;
import com.google.gson.*;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.nativeproof.CorrectedOriginPrivateAdmission;
import origins.qa.lifecycle.*;
/** Separate OFF paid pick quote/consent. No direct item or grade substitution:
 * server verifies an independently signed exact quote then must receive an
 * original guarded player's exact explicit consent before native spool. */
final class CorrectedLockbankGradeQuote{
 static final String DOMAIN="origins/corrected-lockbank-paid-pick-grade-choice/2",SOURCE="474f85b6522e3cbce89f6b019ad5f5cf8d66fce02886c95c91921658e2fdd98e";
 interface Discovery{String currentEarnedDiscovery(class_3218 w,class_3222 p);}
 record Wire(byte[] raw,byte[] tag){Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private record Request(UUID owner,UUID session,UUID nonce,UUID serial,long tick,String profile,String lineage,String discovery,String station,int level,int selected,List<WorkshopNativeProjection.Cell> cells){}
 static final class Offer{
  private final Request request;private final String hash;private final long expires;private final boolean higher;private final List<List<Object>> grades;private final int reserve;
  private Offer(Request r,String hash,long expires,boolean higher,List<List<Object>> grades,int reserve){request=r;this.hash=hash;this.expires=expires;this.higher=higher;this.grades=List.copyOf(grades);this.reserve=reserve;}
  String hash(){return hash;}boolean higher(){return higher;}String summary(){var lines=new ArrayList<String>();for(var g:grades)lines.add(g.get(2)+" "+g.get(0)+" Q"+g.get(1));return String.join(", ",lines)+"; retain one Stormfern Wrap Q"+reserve+".";}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedCharacterTalentUnit character;private final CorrectedOriginPrivateAdmission origin;private final Discovery discovery;private final UUID boot;private final SecretKey nativeKey,replyKey;
 private final Map<UUID,Request> requests=new HashMap<>();
 CorrectedLockbankGradeQuote(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedCharacterTalentUnit ch,CorrectedOriginPrivateAdmission origin,Discovery discovery,UUID boot,SecretKey n,SecretKey reply){
  if(s==null||w==null||f==null||ch==null||origin==null||discovery==null||boot==null||!valid(n)||!valid(reply)||Arrays.equals(n.getEncoded(),reply.getEncoded())||!f.accepts(s,f.scope()))throw new IllegalArgumentException("independently prepared native Lockbank grade quote source");server=s;world=w;fence=f;character=ch;this.origin=origin;this.discovery=discovery;this.boot=boot;nativeKey=n;replyKey=reply;
 }
 private static boolean valid(SecretKey k){return k!=null&&"HmacSHA256".equals(k.getAlgorithm())&&k.getEncoded()!=null&&k.getEncoded().length==32&&!Arrays.equals(k.getEncoded(),new byte[32]);}
 private static String s(JsonObject x,String k){return CorrectedRecurringToolReceipt.s(x,k);}private static long l(JsonObject x,String k){return CorrectedRecurringToolReceipt.l(x,k);}
 private JsonObject sc(){var q=new JsonObject();var s=fence.scope();q.addProperty("stage",s.stage());q.addProperty("geometry",s.geometry());q.addProperty("packset",s.packset());q.addProperty("world",s.world().toString());q.addProperty("deployment",s.deployment().toString());q.addProperty("runtime",s.runtime());return q;}
 static JsonArray cells(List<WorkshopNativeProjection.Cell> rows){var a=new JsonArray();for(var c:rows){if(c==null){a.add(JsonNull.INSTANCE);continue;}var x=new JsonObject();x.addProperty("digest",c.digest());x.addProperty("count",c.count());if(c.key()==null)x.add("key",JsonNull.INSTANCE);else x.addProperty("key",c.key());if(c.grade()==null)x.add("grade",JsonNull.INSTANCE);else x.addProperty("grade",c.grade());a.add(x);}return a;}
 private boolean court(class_3222 p){return p!=null&&server.method_18854()&&fence.accepts(server,fence.scope())&&!fence.frozen(p.method_5667())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p)&&p.method_24828()&&p.field_13974.method_14257().method_8379()==2&&NativeGatherCallback.score(world,p,"owz_realm")==2&&NativeGatherCallback.score(world,p,"owpa_home")==2&&NativeGatherCallback.score(world,p,"owz_entry_safe")==0&&CorrectedStarterHarvestWriter.oldOff(world)&&CorrectedWorkshopPaidWriter.oldOff(world)&&WorkshopAdmission.exactCourt(world,WorkshopAdmission.Realm.ZAPDOS)&&WorkshopAdmission.near(WorkshopAdmission.Realm.ZAPDOS,p.method_23317(),p.method_23318(),p.method_23321())&&p.field_7512==p.field_7498&&p.field_7512.method_34255().method_7960();}
 private Request actual(class_3222 p,UUID nonce,UUID serial,long now){
  if(!court(p))return null;var profile=character.currentEarnedProof(world,p);if(profile==null)return null;var f=profile.fields();if(!(f.get("characterLevel") instanceof Number level)||level.intValue()<3||level.intValue()>10||!"Zapdos".equalsIgnoreCase(String.valueOf(f.get("realm")))||!(f.get("observed") instanceof Number observed)||observed.longValue()!=world.method_8510()||!(f.get("nativeProfileSha") instanceof String sha)||!NativeCaptureStockReceipt.hash(sha))return null;
  var lineage=origin.historicalPaidLineage(p,profile);if(lineage==null||!"PAID".equals(lineage.marker().phase())||!lineage.marker().owner().equals(p.method_5667()))return null;String prior=discovery.currentEarnedDiscovery(world,p);if(!NativeCaptureStockReceipt.hash(prior))return null;
  var inv=CorrectedRecurringToolWriter.inventory(p);for(var stack:inv){var data=stack.method_57824(class_9334.field_49628);if(data!=null&&data.method_57461().method_10545("origins_lockbank_tool"))return null;}
  var cells=WorkshopNativeProjection.read(inv,world.method_30349());int selected=p.method_31548().field_7545;if(cells==null||selected<0||selected>8||!cells.subList(0,36).contains(null))return null;
  String old=FinalPhysicalStageScope.digest(lineage.payload());var station=new TreeMap<String,Object>();station.put("domain","ORIGINS-CORRECTED-NATIVE-LOCKBANK-QUOTE-COURT-V2");station.put("scope",sc());station.put("owner",p.method_5667().toString());station.put("session",p.method_45163().comp_1085().toString());station.put("profile",sha);station.put("origin",old);station.put("discovery",prior);station.put("court",List.of(672,78,290,"andesite"));String stationSha=FinalPhysicalStageScope.digest(CorrectedFrostironCommercialReceipt.canonical(new Gson().toJsonTree(station)));
  return new Request(p.method_5667(),p.method_45163().comp_1085(),nonce,serial,now,sha,old,prior,stationSha,level.intValue(),selected,cells);
 }
 private JsonObject request(Request r){var q=new JsonObject();q.addProperty("owner",r.owner.toString());q.addProperty("world",fence.scope().world().toString());q.addProperty("deployment",fence.scope().deployment().toString());q.addProperty("session",r.session.toString());q.addProperty("nonce",r.nonce.toString());q.addProperty("serial",r.serial.toString());q.addProperty("tick",r.tick);q.addProperty("selected",r.selected);q.addProperty("profileSha",r.profile);q.addProperty("originPaidSha",r.lineage);q.addProperty("discovery",r.discovery);q.addProperty("stationSha",r.station);q.addProperty("level",r.level);return q;}
 private Wire wire(String domain,JsonObject x)throws Exception{x.addProperty("schema",domain);x.add("scope",sc());x.addProperty("boot",boot.toString());byte[] raw=CorrectedFrostironCommercialReceipt.canonical(x);return new Wire(raw,seal(domain,raw,nativeKey));}
 static byte[] seal(String domain,byte[] raw,SecretKey key)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);m.update((domain+"\0").getBytes(java.nio.charset.StandardCharsets.US_ASCII));return m.doFinal(raw);}
 Wire quote(class_3222 p){
  try{if(!court(p)||requests.size()>=64&&!requests.containsKey(p.method_5667()))return null;long now=world.method_8510();requests.entrySet().removeIf(e->now>=e.getValue().tick&&now-e.getValue().tick>60);var r=requests.get(p.method_5667());if(r!=null)return null;r=actual(p,UUID.randomUUID(),UUID.randomUUID(),now);if(r==null)return null;requests.put(r.owner,r);var x=new JsonObject();x.addProperty("observed",now);x.add("request",request(r));x.add("cells",cells(r.cells));return wire(DOMAIN+"/native-quote",x);
  }catch(Exception|LinkageError denied){return null;}
 }
 Offer offer(class_3222 p,byte[] raw,byte[] tag){
  try{if(!court(p)||raw==null||raw.length>24000||tag==null||!java.security.MessageDigest.isEqual(tag,seal(DOMAIN+"/quote-ack",raw,replyKey)))return null;var d=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();long now=world.method_8510();if(!Arrays.equals(raw,CorrectedFrostironCommercialReceipt.canonical(d))||!d.keySet().equals(Set.of("schema","scope","source","boot","owner","session","nonce","quote","quoteSha","grades","phase","observed"))||!s(d,"schema").equals(DOMAIN+"/quote-ack")||!d.getAsJsonObject("scope").equals(sc())||!SOURCE.equals(s(d,"source"))||!boot.toString().equals(s(d,"boot"))||!"QUOTED".equals(s(d,"phase"))||now<l(d,"observed")||now-l(d,"observed")>20)return null;var r=requests.get(p.method_5667());if(r==null||!r.owner.toString().equals(s(d,"owner"))||!r.session.toString().equals(s(d,"session"))||!r.nonce.toString().equals(s(d,"nonce")))return null;
   var q=d.getAsJsonObject("quote");if(!q.keySet().equals(Set.of("schema","request","source","materialEvidence","inventorySha","issued","expires","debits","reserve","slot","higher"))||!q.getAsJsonObject("request").equals(request(r))||!DOMAIN.equals(s(q,"schema"))||!SOURCE.equals(s(q,"source"))||!NativeCaptureStockReceipt.hash(s(q,"materialEvidence"))||!FinalGatherXpReceipt.inventoryDigest(r.cells).equals(s(q,"inventorySha"))||l(q,"issued")!=r.tick||l(q,"expires")!=r.tick+60||now>l(q,"expires"))return null;
   String hash=FinalPhysicalStageScope.digest(CorrectedFrostironCommercialReceipt.canonical(q));if(!hash.equals(s(d,"quoteSha")))return null;var grades=new ArrayList<List<Object>>();var totals=new HashMap<String,Integer>();boolean higher=false;var exact=new TreeMap<String,Integer>();for(var x:q.getAsJsonArray("debits")){var a=x.getAsJsonArray();if(a.size()!=4)return null;String k=a.get(1).getAsString();int g=a.get(2).getAsInt(),n=a.get(3).getAsInt(),slot=a.get(0).getAsInt();if(!Set.of("stormfern_fiber","stormfern_wrap").contains(k)||g<1||g>3||n<1||slot<0||slot>=36)return null;exact.merge(k+":"+g,n,Integer::sum);}
   for(var x:d.getAsJsonArray("grades")){var a=x.getAsJsonArray();if(a.size()!=3)return null;String k=a.get(0).getAsString();int g=a.get(1).getAsInt(),n=a.get(2).getAsInt();if(!Set.of("stormfern_fiber","stormfern_wrap").contains(k)||g<1||g>3||n<1||!Objects.equals(exact.remove(k+":"+g),n))return null;totals.merge(k,n,Integer::sum);higher|=g>1;grades.add(List.of(k,g,n));}if(!exact.isEmpty()||!totals.equals(Map.of("stormfern_fiber",2,"stormfern_wrap",1))||q.get("higher").getAsBoolean()!=higher)return null;
   var reserve=q.getAsJsonArray("reserve");if(reserve.size()!=1)return null;var rr=reserve.get(0).getAsJsonArray();if(rr.size()!=3||!"stormfern_wrap".equals(rr.get(0).getAsString())||rr.get(2).getAsInt()!=1||rr.get(1).getAsInt()<1||rr.get(1).getAsInt()>3)return null;
   return new Offer(r,hash,l(q,"expires"),higher,grades,rr.get(1).getAsInt());
  }catch(Exception|LinkageError denied){return null;}
 }
 Wire confirm(class_3222 p,Offer shown,String exactTypedHash,boolean explicitHigher){
  try{if(!court(p)||shown==null||!shown.hash.equals(exactTypedHash)||shown.higher!=explicitHigher||requests.get(p.method_5667())!=shown.request)return null;long now=world.method_8510();if(now<shown.request.tick||now>shown.expires)return null;var r=actual(p,shown.request.nonce,shown.request.serial,shown.request.tick);if(!shown.request.equals(r))return null;
   var q=new JsonObject();q.addProperty("owner",r.owner.toString());q.addProperty("session",r.session.toString());q.addProperty("quoteSha",shown.hash);q.addProperty("tick",now);q.addProperty("explicitHigher",explicitHigher);q.add("grades",new Gson().toJsonTree(shown.grades));var x=new JsonObject();x.addProperty("observed",now);x.add("confirm",q);x.add("cells",cells(r.cells));return wire(DOMAIN+"/native-confirm",x);
  }catch(Exception|LinkageError denied){return null;}
 }
}
