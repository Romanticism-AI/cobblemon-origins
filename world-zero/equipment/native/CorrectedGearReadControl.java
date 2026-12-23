package origins.equipment;

import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Worker-signed complete ordinary title/binding roster. Decode off-thread;
 * native reads immutable typed copy only. No inventory mutation or title mint. */
final class CorrectedGearReadControl {
 static final String DOMAIN="origins/corrected-equipment-read-control/2",PROFILE="origins/corrected-equipment-actual-profile/1";
 record Profile(UUID owner,UUID session,long observed,long revision,String nativeSha,String scopeSha,int role,int level,int xp,boolean origin,String phase){}
 record Row(UUID serial,String item,long epoch,String fingerprint,int grade,String kind,String appearance,String binding,int physical,String titleReceipt,String equipReceipt,Map<Long,CorrectedPhysicalGearCustodyGate.Signed> physicalProofs,Map<Long,CorrectedGearCombatView.Signed> roleProofs){}
 record Economy(List<Integer> levels,Map<String,List<Integer>> credits,String evidence){}
 record Frame(UUID owner,UUID session,long sequence,long issued,long expires,long ownerRevision,Profile profile,String lastGearPlan,Map<UUID,Row> rows,Economy economy){}
 record Wire(byte[] raw,byte[] tag){Wire{raw=raw.clone();tag=tag.clone();}@Override public byte[] raw(){return raw.clone();}@Override public byte[] tag(){return tag.clone();}}
 private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;private final SecretKey frameKey,physicalKey,roleKey;
 private volatile boolean signatureEnabled;private final Map<UUID,Frame> frames=new ConcurrentHashMap<>();private final Map<UUID,Long> heads=new ConcurrentHashMap<>();
 CorrectedGearReadControl(CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread,SecretKey frame,SecretKey physical,SecretKey role){if(scope==null||!scope.valid()||!uuid(boot)||boot.equals(scope.world())||boot.equals(scope.deployment())||nativeThread==null||!distinct(frame,physical,role))throw new IllegalArgumentException("exact independent gear control");this.scope=scope;this.boot=boot;this.nativeThread=nativeThread;frameKey=frame;physicalKey=physical;roleKey=role;}
 static boolean uuid(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
 static boolean distinct(SecretKey... keys){var p=new HashSet<String>();for(var k:keys)if(!CorrectedGearAdmissionProof.key(k)||!p.add(HexFormat.of().formatHex(k.getEncoded())))return false;return true;}
 static Map<String,Object> scope(CorrectedNativeOwnerFence.Scope x){return new TreeMap<>(Map.of("world",x.world().toString(),"deployment",x.deployment().toString(),"stage",x.stage(),"geometry",x.geometry(),"packset",x.packset(),"runtime",x.runtime()));}
 private static JsonElement sorted(JsonElement e){if(e.isJsonObject()){var o=new JsonObject();var m=new TreeMap<String,JsonElement>();e.getAsJsonObject().entrySet().forEach(x->m.put(x.getKey(),x.getValue()));m.forEach((k,v)->o.add(k,sorted(v)));return o;}if(e.isJsonArray()){var a=new JsonArray();e.getAsJsonArray().forEach(x->a.add(sorted(x)));return a;}return e;}
 static byte[] canonical(JsonElement e){return new GsonBuilder().disableHtmlEscaping().serializeNulls().create().toJson(sorted(e)).getBytes(StandardCharsets.US_ASCII);}
 static byte[] canonical(Map<String,?> m){return canonical(new GsonBuilder().serializeNulls().create().toJsonTree(m));}
 static byte[] tag(SecretKey key,String domain,byte[] raw)throws Exception{var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((domain+"\0").getBytes(StandardCharsets.US_ASCII));return mac.doFinal(raw);}
 private static void keys(JsonObject o,String... keys){if(o==null||!o.keySet().equals(Set.of(keys)))throw new IllegalArgumentException("exact fields");}
 private static String str(JsonObject o,String key){var x=o.get(key);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isString())throw new IllegalArgumentException(key);String v=x.getAsString();if(!v.matches("[ -~]{1,256}"))throw new IllegalArgumentException(key);return v;}
 private static long num(JsonObject o,String key){var x=o.get(key);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.getAsString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException(key);return Long.parseLong(x.getAsString());}
 private static int physical(JsonObject o,String key){var x=o.get(key);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isNumber()||!x.getAsString().matches("-1|0|[1-9][0-9]?"))throw new IllegalArgumentException(key);return Integer.parseInt(x.getAsString());}
 private static boolean bool(JsonObject o,String key){var x=o.get(key);if(x==null||!x.isJsonPrimitive()||!x.getAsJsonPrimitive().isBoolean())throw new IllegalArgumentException(key);return x.getAsBoolean();}
 private static UUID id(JsonObject o,String key){String x=str(o,key);UUID u=UUID.fromString(x);if(!u.toString().equals(x)||!uuid(u))throw new IllegalArgumentException(key);return u;}
 private static String hash(JsonObject o,String key){String x=str(o,key);if(!CorrectedGearReceipt.hash(x))throw new IllegalArgumentException(key);return x;}
 private static Wire wire(JsonElement e){var o=e.getAsJsonObject();keys(o,"raw","tag");var a=o.get("raw");if(!a.isJsonPrimitive()||!a.getAsJsonPrimitive().isString())throw new IllegalArgumentException("wire");String v=a.getAsString(),s=str(o,"tag");if(v.length()<2||v.length()>8192||v.length()%2!=0||!v.matches("[a-f0-9]+")||!s.matches("[a-f0-9]{64}"))throw new IllegalArgumentException("wire hex");return new Wire(HexFormat.of().parseHex(v),HexFormat.of().parseHex(s));}
 private static JsonObject read(Wire w){var o=JsonParser.parseString(new String(w.raw(),StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(w.raw(),canonical(o)))throw new IllegalArgumentException("noncanonical proof");return o;}
 private static int exactInt(JsonObject o,String key,int low,int high){int v=Math.toIntExact(num(o,key));if(v<low||v>high)throw new IllegalArgumentException(key);return v;}
 boolean matches(CorrectedNativeOwnerFence.Scope s,UUID b,Thread t){return scope.equals(s)&&boot.equals(b)&&nativeThread==t;}
 boolean enableSignature(){if(Thread.currentThread()!=nativeThread||!frames.isEmpty()||signatureEnabled)return false;signatureEnabled=true;return true;}
 boolean install(byte[] raw,byte[] sig,long now){return install(raw,sig,now,null);}
 boolean install(byte[] raw,byte[] sig,long now,UUID expectedOwner){
  if(Thread.currentThread()==nativeThread||raw==null||raw.length<1||raw.length>2000000||sig==null||sig.length!=32)return false;
  try{var w=new Wire(raw,sig);if(!MessageDigest.isEqual(w.tag(),tag(frameKey,DOMAIN,w.raw())))return false;var o=read(w);keys(o,"schema","scope","boot","owner","session","sequence","issued","expires","ownerRevision","profileObserved","nativeProfileSha","profileRevision","scopeSha","role","level","phase","originOnly","lastGearPlan","titles","economy");
   if(!DOMAIN.equals(str(o,"schema"))||!boot.equals(id(o,"boot"))||!Arrays.equals(canonical(o.get("scope")),canonical(scope(scope))))return false;
   UUID owner=id(o,"owner"),session=id(o,"session");if(expectedOwner!=null&&!expectedOwner.equals(owner))return false;long seq=num(o,"sequence"),issued=num(o,"issued"),expires=num(o,"expires"),head=num(o,"ownerRevision"),observed=num(o,"profileObserved"),pr=num(o,"profileRevision");if(new HashSet<>(List.of(owner,session,boot,scope.world(),scope.deployment())).size()!=5||seq<1||pr<1||observed>issued||issued-observed>4||issued>now||now>expires||expires-issued!=8)return false;
   String nativeSha=hash(o,"nativeProfileSha"),scopeSha=hash(o,"scopeSha"),phase=str(o,"phase"),last=str(o,"lastGearPlan");int role=exactInt(o,"role",1,6),level=exactInt(o,"level",1,10);boolean origin=bool(o,"originOnly");if(!(origin?Set.of("CLASS","MOUTH","FIELD","PAID"):Set.of("HUNT_XP","DUNGEON_REWARD","SCOPE_MIGRATION")).contains(phase)||!("none".equals(last)||CorrectedGearReceipt.hash(last)))return false;
   var profile=new Profile(owner,session,observed,pr,nativeSha,scopeSha,role,level,-1,origin,phase);var rows=new LinkedHashMap<UUID,Row>();var slots=new HashSet<String>();String previous="";var list=o.getAsJsonArray("titles");if(list.size()>45)return false;
   for(var el:list){var r=el.getAsJsonObject();keys(r,"serial","item","epoch","fingerprint","appearance","grade","kind","binding","physical","titleReceipt","equipReceipt","physicalProofs","roleProofs");UUID serial=id(r,"serial");String item=str(r,"item"),fp=hash(r,"fingerprint"),kind=str(r,"kind"),binding=str(r,"binding"),title=hash(r,"titleReceipt"),equip=str(r,"equipReceipt");long epoch=num(r,"epoch");int grade=exactInt(r,"grade",1,3),physical=physical(r,"physical");String appearance=str(r,"appearance");boolean signature="complete_signature_visual".equals(appearance);var rule=signature?CorrectedSignaturePilotPolicy.item(item,grade):null;if(epoch<1||previous.compareTo(serial.toString())>=0||!Arrays.stream(Stage33GearSlotProjection.Slot.values()).anyMatch(k->k.kind.equals(kind))||!(signature?signatureEnabled&&rule!=null&&((CorrectedSignaturePilotPolicy.TRACK.equals(item)&&"feet".equals(kind))||(CorrectedSignaturePilotPolicy.HORN.equals(item)&&"relic".equals(kind))):"plain".equals(appearance)&&item.matches("origins_equipment:(articuno|zapdos|moltres)/[a-z0-9_]{1,64}")))return false;previous=serial.toString();
    if("NONE".equals(binding)){if(!"none".equals(equip)||physical!=-1)return false;}else{var slot=Stage33GearSlotProjection.Slot.valueOf(binding);if(!slots.add(binding)||!slot.kind.equals(kind)||!CorrectedGearReceipt.hash(equip)||title.equals(equip)||!(slot.virtual()?physical==-1:slot==Stage33GearSlotProjection.Slot.WEAPON?physical>=0&&physical<=8:physical==slot.index))return false;}
    var physicalProofs=new TreeMap<Long,CorrectedPhysicalGearCustodyGate.Signed>();var pp=r.getAsJsonArray("physicalProofs");if(pp.size()!=9)return false;
    for(var e:pp){Wire proof=wire(e);var q=read(proof);long t=num(q,"tick");var want=new CorrectedPhysicalGearCustodyGate.Status(owner,session,serial,epoch,fp,scope.stage(),scope.geometry(),scope.packset(),scope.world(),scope.deployment(),t,binding,title,equip);var signed=new CorrectedPhysicalGearCustodyGate.Signed(want,proof.tag());if(t<issued||t>expires||!Arrays.equals(proof.raw(),canonical(want.fields()))||!CorrectedPhysicalGearCustodyGate.authenticate(signed,want,physicalKey)||physicalProofs.put(t,signed)!=null)return false;}
    var roleProofs=new TreeMap<Long,CorrectedGearCombatView.Signed>();var rp=r.getAsJsonArray("roleProofs");if(rp.size()!=0&&rp.size()!=9||("NONE".equals(binding)||signature)&&rp.size()!=0)return false;
    for(var e:rp){Wire proof=wire(e);var q=read(proof);long t=num(q,"observed");var want=new CorrectedGearCombatView.Binding(owner,session,serial,item,binding,epoch,grade,role,level,pr,nativeSha,t,scopeSha,fp,title,equip,CorrectedGearRolePolicy.INDEX);var signed=new CorrectedGearCombatView.Signed(want,proof.tag());if(t<issued||t>expires||!Arrays.equals(proof.raw(),canonical(want.fields()))||!CorrectedGearCombatView.authenticate(signed,want,roleKey)||roleProofs.put(t,signed)!=null)return false;}
    if(rows.put(serial,new Row(serial,item,epoch,fp,grade,kind,appearance,binding,physical,title,equip,Map.copyOf(physicalProofs),Map.copyOf(roleProofs)))!=null)return false;
   }
   if("none".equals(last)!=rows.isEmpty())return false;Economy economy=null;
   if(!o.get("economy").isJsonNull()){var ev=o.getAsJsonObject("economy");keys(ev,"levels","credits","evidence");var l=ev.getAsJsonArray("levels");if(l.size()!=3)return false;var levels=new ArrayList<Integer>();for(var e:l){int v=e.getAsInt();if(v<1||v>10||!e.getAsString().equals(Integer.toString(v)))return false;levels.add(v);}var credits=new TreeMap<String,List<Integer>>();var obligations=ev.getAsJsonObject("credits");if(obligations.size()>32)return false;for(var x:obligations.entrySet()){if(!x.getKey().matches("[a-z0-9_]{1,64}")||!x.getValue().isJsonArray()||x.getValue().getAsJsonArray().size()!=3)return false;var values=new ArrayList<Integer>();for(var e:x.getValue().getAsJsonArray()){int v=e.getAsInt();if(v<0||!e.getAsString().equals(Integer.toString(v)))return false;values.add(v);}credits.put(x.getKey(),List.copyOf(values));}economy=new Economy(List.copyOf(levels),Map.copyOf(credits),hash(ev,"evidence"));}
   var frame=new Frame(owner,session,seq,issued,expires,head,profile,last,Map.copyOf(rows),economy);synchronized(this){Long old=heads.get(owner);if(old!=null&&seq<=old||old==null&&heads.size()>=1024)return false;heads.put(owner,seq);frames.put(owner,frame);return true;}
  }catch(Exception|LinkageError denied){return false;}
 }
 Frame current(UUID owner,UUID session,long now){if(Thread.currentThread()!=nativeThread)return null;var f=frames.get(owner);return f!=null&&session.equals(f.session())&&f.issued()<=now&&now<=f.expires()?f:null;}
 /** A frame observed before reservation can only be retained under the exact
  * same claimed GEAR token, not used as a current combat/physical permission. */
 Frame retained(CorrectedOwnerPermit.Plan p,long now){if(Thread.currentThread()!=nativeThread||p==null||!"GEAR".equals(p.lane())||now<p.observed()||now>p.expires())return null;var f=frames.get(p.owner());return f!=null&&f.session().equals(p.session())&&f.issued()<=p.observed()&&p.observed()<=f.expires()&&f.ownerRevision()+1==p.revision()&&p.world().equals(scope.world())&&p.deployment().equals(scope.deployment())&&p.stage().equals(scope.stage())&&p.geometry().equals(scope.geometry())&&p.packset().equals(scope.packset())?f:null;}
 Frame last(UUID owner){return Thread.currentThread()==nativeThread?frames.get(owner):null;}
 void invalidate(UUID owner){if(Thread.currentThread()==nativeThread)frames.remove(owner);}
}
