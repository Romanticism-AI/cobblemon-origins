package origins.workshop;
import com.google.gson.*;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DataResult;
import java.util.*;
import java.nio.charset.StandardCharsets;
import origins.iceglass.CorrectedCommercialProjection;
import origins.qa.lifecycle.CorrectedOwnerPermit;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
/** New corrected commercial receipt, never old native Iceglass scope or authority. */
public final class CorrectedFrostironCommercialReceipt{
 static final String ID="origins:corrected_frostiron_commercial_v1",DOMAIN="origins/corrected-frostiron-paid/1/native",SOURCE="af6d00148f4b322afa0879d683c1696980288616c15e979136bb872e718c9be0";
 record Mark(String canonical){JsonObject body(){return JsonParser.parseString(canonical).getAsJsonObject();}}
 static String s(JsonObject m,String k){return CorrectedRecurringToolReceipt.s(m,k);}static int n(JsonObject m,String k){return CorrectedRecurringToolReceipt.n(m,k);}static long l(JsonObject m,String k){return CorrectedRecurringToolReceipt.l(m,k);}
 static List<Integer> nums(JsonObject m,String k){return m.getAsJsonArray(k).asList().stream().map(x->Math.toIntExact(CorrectedRecurringToolReceipt.integer(x))).toList();}
 static String lane(String a){return switch(a){case "issue"->"FROSTIRON_TOOL";case "harvest"->"FROSTIRON_HARVEST";case "smelt","repair","recovery"->"FROSTIRON_FORGE";default->"";};}
 static byte[] canonical(JsonElement e){return new GsonBuilder().serializeNulls().disableHtmlEscaping().create().toJson(FinalGatherXpWire.sorted(e)).getBytes(StandardCharsets.US_ASCII);}
 static boolean valid(Mark mark){
  if(mark==null||mark.canonical==null||mark.canonical.length()>8192)return false;
  try{var m=mark.body();if(!mark.canonical.equals(new String(canonical(m),StandardCharsets.US_ASCII))||!m.keySet().equals(Set.of("schema","source","orderSha","sharedPlanSha","tick","owner","nonce","serial","action","inventoryBefore","inventoryAfter","edited","wearBefore","wearAfter","creditsBefore","creditsAfter","minerAward","smithAward","profileMinerBefore","profileMinerAfter","profileSmithBefore","profileSmithAfter","revision","priorNonce"))||!DOMAIN.equals(s(m,"schema"))||!SOURCE.equals(s(m,"source")))return false;
   if(!List.of(s(m,"owner"),s(m,"nonce"),s(m,"serial")).stream().allMatch(NativeCaptureStockReceipt::uuid)||new HashSet<>(List.of(s(m,"owner"),s(m,"nonce"),s(m,"serial"))).size()!=3||!List.of(s(m,"orderSha"),s(m,"sharedPlanSha"),s(m,"inventoryBefore"),s(m,"inventoryAfter")).stream().allMatch(NativeCaptureStockReceipt::hash)||s(m,"inventoryBefore").equals(s(m,"inventoryAfter")))return false;
   String a=s(m,"action");int mb=n(m,"profileMinerBefore"),sb=n(m,"profileSmithBefore"),ma=n(m,"minerAward"),sa=n(m,"smithAward");
   if(lane(a).isEmpty()||mb<96||mb>720||sb>576||(!a.equals("issue")&&!a.equals("harvest")&&sb<40)||ma!=(a.equals("harvest")?Math.min(9,720-mb):0)||sa!=(lane(a).equals("FROSTIRON_FORGE")?Math.min(12,576-sb):0)||n(m,"profileMinerAfter")!=mb+ma||n(m,"profileSmithAfter")!=sb+sa||n(m,"wearBefore")>18||n(m,"wearAfter")>18||nums(m,"creditsBefore").size()!=6||nums(m,"creditsAfter").size()!=6||nums(m,"edited").isEmpty())return false;
   return a.equals("issue")?l(m,"revision")==1&&m.get("priorNonce").isJsonNull():l(m,"revision")>1&&NativeCaptureStockReceipt.uuid(s(m,"priorNonce"));
  }catch(RuntimeException denied){return false;}
 }
 static final Codec<Mark> CODEC=Codec.STRING.comapFlatMap(raw->{var m=new Mark(raw);return valid(m)?DataResult.success(m):DataResult.error(()->"invalid corrected commercial receipt");},Mark::canonical);
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 static Mark extract(class_2487 root,AttachmentType<Mark> t,class_7225.class_7874 reg){if(root==null||!descriptor(t)||reg==null)return null;var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,8))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var data=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object x=data==null?null:data.get(t);return x instanceof Mark m&&valid(m)?m:null;}
 static String planSha(CorrectedOwnerPermit.Plan p){var m=new TreeMap<String,Object>();m.put("schema","origins/corrected-owner-fence/1");m.put("stage",p.stage());m.put("geometry",p.geometry());m.put("packset",p.packset());m.put("world",p.world().toString());m.put("deployment",p.deployment().toString());m.put("owner",p.owner().toString());m.put("session",p.session().toString());m.put("nonce",p.nonce().toString());m.put("lane",p.lane());m.put("revision",p.revision());m.put("observed",p.observed());m.put("expires",p.expires());m.put("intent",p.intent());return FinalPhysicalStageScope.digest(new Gson().toJson(m).getBytes(StandardCharsets.US_ASCII));}
 static CorrectedCommercialProjection.Order order(Mark mark){var m=mark.body();return new CorrectedCommercialProjection.Order(s(m,"action"),UUID.fromString(s(m,"serial")),n(m,"wearBefore"),n(m,"wearAfter"),nums(m,"creditsBefore"),nums(m,"creditsAfter"));}
 static CorrectedCommercialProjection.Snapshot expected(Mark mark,CorrectedOwnerPermit.Plan p,CorrectedCommercialProjection.Snapshot before){
  if(!valid(mark)||p==null||before==null)return null;
  try{var m=mark.body();if(!CorrectedCaptureStockReceipt.STAGE.equals(p.stage())||!CorrectedCaptureStockReceipt.GEOMETRY.equals(p.geometry())||!CorrectedCaptureStockReceipt.PACKSET.equals(p.packset())||!p.owner().toString().equals(s(m,"owner"))||!p.nonce().toString().equals(s(m,"nonce"))||!p.lane().equals(lane(s(m,"action")))||!p.intent().equals(s(m,"orderSha"))||!planSha(p).equals(s(m,"sharedPlanSha"))||l(m,"tick")<p.observed()||l(m,"tick")>p.expires()||l(m,"tick")-p.observed()>40||!before.owner().equals(p.owner())||!before.world().equals(p.world())||!before.session().equals(p.session())||before.revision()+1!=l(m,"revision")||!CorrectedCommercialProjection.digest(before).equals(s(m,"inventoryBefore")))return null;
   var after=CorrectedCommercialProjection.project(order(mark),before);return after!=null&&CorrectedCommercialProjection.digest(after).equals(s(m,"inventoryAfter"))&&CorrectedCommercialProjection.edited(before,after).equals(nums(m,"edited"))?after:null;
  }catch(RuntimeException refused){return null;}
 }
 static boolean previous(Mark prior,Mark next){if(!valid(next))return false;var b=next.body();if(prior==null)return "issue".equals(s(b,"action"));if(!valid(prior))return false;var a=prior.body();return s(a,"owner").equals(s(b,"owner"))&&s(a,"serial").equals(s(b,"serial"))&&s(a,"nonce").equals(s(b,"priorNonce"))&&l(a,"revision")+1==l(b,"revision")&&l(a,"tick")<l(b,"tick")&&n(a,"wearAfter")==n(b,"wearBefore"); /* credit spend may have independent settled Brace edge, host verifies */}
 static byte[] wire(Mark m,String file){if(!valid(m)||!NativeCaptureStockReceipt.hash(file))throw new IllegalArgumentException("exact actual commercial marker");var b=m.body();b.addProperty("nativeFileSha",file);return canonical(b);}
 private CorrectedFrostironCommercialReceipt(){}
}
