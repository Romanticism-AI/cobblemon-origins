package origins.wilddrops;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Exact opaque independent worker quote and native projection proof. No owner mutation,
 * receipt creation, STARTED authority or player command is accepted at this boundary. */
final class CorrectedDropQuoteTransport{
 static final String QUOTE="origins/corrected-drop-quote/1",PROJECTION="origins/corrected-drop-native-projection/1";
 private final SecretKey quoteKey,projectionKey;private final CorrectedDropBook book;
 private final String quotePin,projectionPin;
 record Signed(byte[] raw,byte[] tag){Signed{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private record Quote(CorrectedDropReceipt.Scope scope,CorrectedDropReceipt.Quote award){}
 static final class Projected{
  private final CorrectedDropReceipt.Proposal nativePlan;private final Signed wire;private final class_3222 actor;
  private Projected(CorrectedDropReceipt.Proposal p,Signed wire,class_3222 actor){nativePlan=p;this.wire=wire;this.actor=actor;}
  Signed wire(){return wire;}
  CorrectedDropReceipt.Mark mark(){return nativePlan.mark();}
  CorrectedDropLane.Request request(class_3222 p){return actor!=null&&actor==p?new CorrectedDropLane.Request(p,nativePlan.mark()):null;}
 }
 interface Admission{
  boolean current(MinecraftServer server,class_3218 world,class_3222 actor,CorrectedDropReceipt.Scope exact,long tick);
 }
 CorrectedDropQuoteTransport(boolean explicit,CorrectedDropBook book,SecretKey q,SecretKey p,String qPin,String pPin){
  if(!explicit||book==null||!CorrectedDropNativeWriter.validKey(q)||!CorrectedDropNativeWriter.validKey(p)||!CorrectedDropBook.hash(q.getEncoded()).equals(qPin)||!CorrectedDropBook.hash(p.getEncoded()).equals(pPin)||qPin.equals(pPin))throw new IllegalArgumentException("independent exact DROP quote and native projection keys");
  this.book=book;quoteKey=q;projectionKey=p;quotePin=qPin;projectionPin=pPin;
 }
 boolean independentlyPinned(String quote,String projection){return quotePin.equals(quote)&&projectionPin.equals(projection);}
 static byte[] auth(String domain,SecretKey key,byte[] raw)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);m.update((domain+"\0").getBytes(StandardCharsets.US_ASCII));return m.doFinal(raw);}
 private static byte[] canonical(JsonElement doc){return new GsonBuilder().disableHtmlEscaping().serializeNulls().create().toJson(CorrectedDropInventory.canonical(doc)).getBytes(StandardCharsets.US_ASCII);}
 private static void fields(JsonObject o,String... names){if(o==null||!o.keySet().equals(Set.of(names)))throw new IllegalArgumentException("exact quote fields required");}
 private static String str(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())throw new IllegalArgumentException(k);String s=v.getAsString();if(!s.matches("[ -~]{1,256}"))throw new IllegalArgumentException(k);return s;}
 private static long num(JsonObject o,String k){var v=o.get(k);if(v==null||!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isNumber()||!v.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException(k);return Long.parseLong(v.getAsString());}
 private static UUID id(JsonObject o,String k){String s=str(o,k);var u=UUID.fromString(s);if(!u.toString().equals(s)||!CorrectedDropInventory.id(u))throw new IllegalArgumentException(k);return u;}
 private Quote decode(Signed wire,long now){
  try{
   if(wire==null||wire.raw().length<1||wire.raw().length>16384||wire.tag().length!=32||!MessageDigest.isEqual(auth(QUOTE,quoteKey,wire.raw()),wire.tag()))return null;
   var o=JsonParser.parseString(new String(wire.raw(),StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(wire.raw(),canonical(o)))return null;
   fields(o,"schema","scope","claim","terminalSha","sourceSha","family","species","realm","slot","generation","battle","pokemon","terminalSession","policy","bookSha","items");
   if(!QUOTE.equals(str(o,"schema")))return null;var t=o.getAsJsonObject("scope");fields(t,"owner","session","world","deployment","nonce","stage","geometry","packset","runtime","revision","observed","expires");
   var s=new CorrectedDropReceipt.Scope(id(t,"owner"),id(t,"session"),id(t,"world"),id(t,"deployment"),id(t,"nonce"),str(t,"stage"),str(t,"geometry"),str(t,"packset"),str(t,"runtime"),num(t,"revision"),num(t,"observed"),num(t,"expires"));
   if(!s.valid()||s.expires()-s.observed()>40||s.expires()==s.observed()||now<s.observed()||now>s.expires())return null;
   var c=new CorrectedDropReceipt.Claim(str(o,"claim"),str(o,"terminalSha"),str(o,"sourceSha"),str(o,"family"),str(o,"species"),str(o,"realm"),str(o,"slot"),num(o,"generation"),str(o,"battle"),str(o,"pokemon"),str(o,"terminalSession"),str(o,"policy"),str(o,"bookSha"));
   var items=new ArrayList<String>();var arr=o.getAsJsonArray("items");if(arr.size()<1||arr.size()>2)return null;for(var v:arr){if(!v.isJsonPrimitive()||!v.getAsJsonPrimitive().isString())return null;items.add(v.getAsString());}
   if(!items.equals(items.stream().sorted().toList())||!book.admits(c.family(),c.species(),c.realm(),items))return null;
   return new Quote(s,new CorrectedDropReceipt.Quote(c,items));
  }catch(Exception|LinkageError denied){return null;}
 }
 CorrectedDropReceipt.Scope scope(Signed wire,long now){var q=decode(wire,now);return q==null?null:q.scope();}
 private Projected project(Quote q,class_1799[] inventory,int selected,class_7225.class_7874 registry,class_3222 actor){
  try{if(q==null)return null;var p=CorrectedDropReceipt.propose(q.scope(),q.award(),inventory,selected,book,registry);if(p==null)return null;byte[] raw=CorrectedDropReceipt.canonical(p.mark(),null,-1);return new Projected(p,new Signed(raw,auth(PROJECTION,projectionKey,raw)),actor);}catch(Exception|LinkageError denied){return null;}
 }
 Projected detachedFixture(Signed wire,long tick,class_1799[] inventory,int selected,class_7225.class_7874 registry){return project(decode(wire,tick),inventory,selected,registry,null);}
 private static class_1799[] capture(class_3222 actor){var a=new class_1799[41];var inv=actor.method_31548();for(int i=0;i<41;i++)a[i]=inv.method_5438(i).method_7972();return a;}
 Projected online(Signed wire,MinecraftServer server,class_3218 world,class_3222 actor,CorrectedNativeOwnerFence fence,Admission admission){
  try{
   if(server==null||world==null||actor==null||fence==null||admission==null||!server.method_18854()||world.method_8503()!=server||actor.method_37908()!=world||actor.method_45163()==null||server.method_3760().method_14602(actor.method_5667())!=actor||!actor.method_5805()||actor.method_31481())return null;
   long now=world.method_8510();var q=decode(wire,now);if(q==null||!q.scope().deployment(fence.scope())||!fence.accepts(server,fence.scope())||!q.scope().owner().equals(actor.method_5667())||!q.scope().session().equals(actor.method_45163().comp_1085())||!admission.current(server,world,actor,q.scope(),now))return null;
   int selected=actor.method_31548().field_7545;var a=capture(actor);var p=project(q,a,selected,world.method_30349(),actor);
   if(p==null||now!=world.method_8510()||selected!=actor.method_31548().field_7545||!CorrectedDropInventory.same(a,capture(actor))||!admission.current(server,world,actor,q.scope(),now))return null;
   return p;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
}
