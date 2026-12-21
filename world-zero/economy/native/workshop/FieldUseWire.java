package origins.workshop;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Current canonical field wire parser. No transport/authorization. */
final class FieldUseWire{
 static final int MAX=32768;
 record Envelope(JsonObject request,JsonObject after,FieldUseCoordinator.Intent intent){}
 static void need(boolean b){if(!b)throw new IllegalArgumentException("field wire");}
 static String str(JsonObject o,String k){var v=o.get(k);need(v!=null&&v.isJsonPrimitive()&&v.getAsJsonPrimitive().isString());return v.getAsString();}
 static long n(JsonObject o,String k){var v=o.get(k);need(v!=null&&v.isJsonPrimitive()&&v.getAsJsonPrimitive().isNumber());long a=v.getAsLong();need(Long.toString(a).equals(v.toString()));return a;}
 static List<WorkshopNativeProjection.Cell> cells(JsonObject o){
  var a=o.getAsJsonArray("cells");need(a.size()==41);var rows=new ArrayList<WorkshopNativeProjection.Cell>();
  for(int i=0;i<41;i++){var v=a.get(i);if(v.isJsonNull()){rows.add(null);continue;}var c=v.getAsJsonObject();need(c.keySet().equals(Set.of("count","grade","key","native_unit_sha","selector_sha")));n(c,"count");if(!c.get("grade").isJsonNull())n(c,"grade");String key=c.get("key").isJsonNull()?"-":str(c,"key"),grade=c.get("grade").isJsonNull()?"-":Long.toString(n(c,"grade")),selector=c.get("selector_sha").isJsonNull()?"-":str(c,"selector_sha");rows.add(WorkshopWire.cell(String.join("\t","B",Integer.toString(i),str(c,"native_unit_sha"),Long.toString(n(c,"count")),key,grade,selector),"B",i));}
  return rows;
 }
 static List<FieldUseFabricReceipt.Wear> wear(JsonObject o){
  var out=new ArrayList<FieldUseFabricReceipt.Wear>();for(var x:o.getAsJsonArray("wear")){var d=x.getAsJsonObject();need(d.keySet().equals(Set.of("key","owner","world","serial","native_unit_sha","issued_receipt_sha","uses")));var v=new FieldUseFabricReceipt.Wear(str(d,"key"),str(d,"owner"),str(d,"world"),str(d,"serial"),str(d,"native_unit_sha"),str(d,"issued_receipt_sha"),(int)n(d,"uses"));need(FieldUseFabricReceipt.valid(v));out.add(v);}need(out.size()<=3);return out;
 }
 static Envelope parse(byte[] raw){
  try{
   need(raw!=null&&raw.length>0&&raw.length<=MAX);for(byte b:raw)need(b>=32&&b<=126);String text=new String(raw,StandardCharsets.US_ASCII);var d=JsonParser.parseString(text).getAsJsonObject();need(d.toString().equals(text)&&d.keySet().equals(Set.of("schema","request","before","after","before_sha","after_sha"))&&str(d,"schema").equals("origins/field-native-plan/1"));
   var r=d.getAsJsonObject("request");var b=d.getAsJsonObject("before");var a=d.getAsJsonObject("after");var bi=b.getAsJsonObject("inventory");var ai=a.getAsJsonObject("inventory");need(r.keySet().equals(Set.of("nonce","owner","world","session","tick","key","grade")));var keys=Set.of("inventory","stage","revision","last_nonce","wear","speed_until");need(a.keySet().equals(keys)&&b.keySet().equals(keys));var invKeys=Set.of("owner","world","session","revision","last_nonce","selected","cells","progress");need(bi.keySet().equals(invKeys)&&ai.keySet().equals(invKeys));
   UUID owner=WorkshopWire.uuid(str(r,"owner")),nonce=WorkshopWire.uuid(str(r,"nonce"));String world=str(r,"world"),session=str(r,"session"),key=str(r,"key");long tick=n(r,"tick");int q=(int)n(r,"grade");
   need(str(b,"stage").equals(WorkshopNativeProjection.PHYSICAL_STAGE)&&str(a,"stage").equals(str(b,"stage"))&&n(b,"revision")>=0&&n(b,"revision")<Long.MAX_VALUE&&n(b,"revision")+1==n(a,"revision")&&(n(b,"revision")==0)==b.get("last_nonce").isJsonNull()&&str(a,"last_nonce").equals(nonce.toString())&&str(bi,"owner").equals(owner.toString())&&str(bi,"world").equals(world)&&str(bi,"session").equals(session));
   var compare=bi.deepCopy();compare.add("cells",ai.get("cells"));need(compare.equals(ai));
   String bh=str(d,"before_sha"),ah=str(d,"after_sha");need(bh.equals(WorkshopWire.sha(b.toString()))&&ah.equals(WorkshopWire.sha(a.toString())));
   var bc=cells(bi);var ac=cells(ai);var bw=wear(b);var aw=wear(a);int old=-1,next=-1,effect=0;boolean residual=false;String main=null;
   if(key.equals("reedlock_poultice")){effect=20*(2+q);need(bw.equals(aw)&&n(b,"speed_until")<=tick&&n(a,"speed_until")==tick+effect);}
   else{String wk=key.equals("frostiron_brace")?"owze_dur":key.equals("stormfern_wrap")?"owrh_uses2":"owrh_uses3";need(n(b,"speed_until")==n(a,"speed_until")&&bw.size()==aw.size());int found=0;for(int i=0;i<bw.size();i++){var t=bw.get(i);var u=aw.get(i);if(t.key().equals(wk)){found++;old=t.uses();next=u.uses();main=t.nativeUnit();need(u.equals(new FieldUseFabricReceipt.Wear(t.key(),t.owner(),t.world(),t.serial(),t.nativeUnit(),t.issuer(),next)));}else need(t.equals(u));}need(found==1);residual=key.equals("cistern_fitting")&&q>=2&&old>=1&&old<=2;}
   var p=new FieldUseNativeProjection.Plan(owner,nonce,(int)n(bi,"selected"),key,q,old,next,residual,effect,bc,ac,main,tick,bh,ah);need(FieldUseNativeProjection.valid(p));
   var off=bc.get(40);need(off!=null&&key.equals(off.key())&&Objects.equals(q,off.grade()));var predicted=new ArrayList<>(bc);predicted.set(40,off.count()==1?null:new WorkshopNativeProjection.Cell(off.digest(),off.count()-1,off.key(),off.grade()));need(predicted.equals(ac));
   var mark=new FieldUseFabricReceipt.Mark(str(a,"stage"),owner.toString(),world,nonce.toString(),n(a,"revision"),bh,ah,aw,n(a,"speed_until"));need(FieldUseFabricReceipt.matches(p,mark));return new Envelope(r,a,new FieldUseCoordinator.Intent(p,mark));
  }catch(RuntimeException|LinkageError e){return null;}
 }
 static byte[] proof(Envelope e,FieldUseFabricReceipt.Proof p){
  if(e==null||p==null||!p.mark().equals(e.intent.mark())||!WorkshopNativeProjection.hash(p.fileSha()))return null;
  var d=new JsonObject();d.add("after",e.after);d.addProperty("after_sha",e.intent.plan().afterSha());d.addProperty("before_sha",e.intent.plan().beforeSha());d.addProperty("native_save_sha",p.fileSha());d.add("request",e.request);d.addProperty("schema","origins/field-native-proof/1");byte[] raw=d.toString().getBytes(StandardCharsets.US_ASCII);return raw.length<=MAX?raw:null;
 }
}
