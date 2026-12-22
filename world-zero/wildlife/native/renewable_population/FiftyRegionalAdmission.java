package origins.nativeproof;
import java.lang.reflect.Field;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import net.fabricmc.loader.api.FabricLoader;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Passive exact stage33 authenticated regional admission. No stock spawn,
 * progress write, key creation, or registration. Default OFF. */
public final class FiftyRegionalAdmission {
 static final String DOMAIN="ORIGINS-FIFTY-REGIONAL-ADMISSION-V1",PROJECTION="ORIGINS-STAGE33-DURABLE-REGIONAL-PROJECTION-V1",STAGE="ORIGINS-STAGE33-EXACT-NATIVE-REGISTRY-REVIEW-V1";
 public record Scope(UUID deployment,UUID world,String archive,String policy,String stage,String packset){
   boolean exact(){return real(deployment)&&real(world)&&!deployment.equals(world)&&FiftyStage33Roster.ARCHIVE.equals(archive)&&FiftyStage33Roster.POLICY.equals(policy)&&FiftyStage33Roster.STAGE.equals(stage)&&FiftyStage33Roster.PACKSET.equals(packset);}
   Map<String,Object> fields(){return Map.of("deployment",hex(deployment),"world",hex(world),"archive",archive,"policy",policy,"stage",stage,"packset",packset);}
 }
 public record Projection(Scope scope,UUID actor,UUID session,String realm,int characterLevel,int regionalMilestoneLevel,long observed,String nativeRegionalProofSha){
   Map<String,Object> fields(){return Map.of("scope",scope.fields(),"actor",hex(actor),"session",hex(session),"realm",realm,"characterLevel",characterLevel,"regionalMilestoneLevel",regionalMilestoneLevel,"observed",observed,"nativeRegionalProofSha",nativeRegionalProofSha);}
 }
 public record StageReview(Scope scope,String rootPathSha,String rootDevice,String rootInode,List<String> orderedEnabled,long issuedTick,long expiresTick){
   public StageReview{if(orderedEnabled!=null)orderedEnabled=List.copyOf(orderedEnabled);}
   Map<String,Object> fields(){return Map.of("scope",scope.fields(),"rootPathSha",rootPathSha,"rootDevice",rootDevice,"rootInode",rootInode,"orderedEnabled",orderedEnabled,"issuedTick",issuedTick,"expiresTick",expiresTick);}
 }
 public interface Host {
   default Projection projection(MinecraftServer s,class_3218 w,class_3222 actor,long tick){return null;}
   default byte[] projectionTag(Projection p){return null;}
   default boolean independentWorldAndSeatCurrent(MinecraftServer s,class_3218 w,class_3222 actor,Scope scope,String slot,long generation,long tick){return false;}
 }
 public static final class Gate {
   private final Map<String,Object> fields;private final byte[] stageKeyDigest,schedulerKeyDigest;
   private Gate(Map<String,Object> f,SecretKey stageKey,SecretKey schedulerKey)throws GeneralSecurityException{fields=Map.copyOf(f);var sha=MessageDigest.getInstance("SHA-256");stageKeyDigest=sha.digest(stageKey.getEncoded());schedulerKeyDigest=sha.digest(schedulerKey.getEncoded());}
   public byte[] payload(){return canonical(fields);}
   int issuedLevel(){return (Integer)fields.get("characterLevel");}
   String issuedRealm(){return (String)fields.get("realm");}
   /** Separate mode-v2 regional wire from the same proven native observation.
    * The original V1 gate bytes and signatures remain unchanged. */
   byte[] modeV2Payload(){
      var f=new TreeMap<String,Object>(fields);var raw=fields.get("scope");
      if(!(raw instanceof Map<?,?> map))throw new IllegalStateException("missing actual gate scope");
      var scope=new TreeMap<String,Object>();for(var e:map.entrySet())scope.put((String)e.getKey(),e.getValue());
      scope.put("modeSchema","ordinary-and-capture-v2");f.put("scope",scope);f.put("schema","ORIGINS-STAGE33-MODE-CAPABLE-REGIONAL-V1");return canonical(f);
   }
   boolean independentModeSigner(SecretKey key)throws GeneralSecurityException{
      if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)return false;
      var d=MessageDigest.getInstance("SHA-256").digest(key.getEncoded());
      return !MessageDigest.isEqual(d,stageKeyDigest)&&!MessageDigest.isEqual(d,schedulerKeyDigest);
   }
   byte[] sealModeV2(SecretKey key)throws GeneralSecurityException{
      if(key==null||key.getEncoded()==null)throw new GeneralSecurityException("independent mode regional key required");
      var d=MessageDigest.getInstance("SHA-256").digest(key.getEncoded());
      if(MessageDigest.isEqual(d,stageKeyDigest)||MessageDigest.isEqual(d,schedulerKeyDigest))throw new GeneralSecurityException("mode regional signer must be independent");
      return mac(key,modeV2Payload());
   }

   boolean exact(Scope scope,String slot,long generation,String purpose,UUID actor,UUID session,long now){
      return scope.fields().equals(fields.get("scope"))&&slot.equals(fields.get("slot"))&&Long.valueOf(generation).equals(fields.get("generation"))&&purpose.equals(fields.get("purpose"))
         &&hex(actor).equals(fields.get("actor"))&&hex(session).equals(fields.get("session"))&&fields.get("observed") instanceof Long issued&&fields.get("expires") instanceof Long until&&issued<=now&&now<=until;
   }
   public byte[] seal(SecretKey key)throws GeneralSecurityException{if(key==null||key.getEncoded()==null)throw new GeneralSecurityException("independent regional key required");var d=MessageDigest.getInstance("SHA-256").digest(key.getEncoded());if(MessageDigest.isEqual(d,stageKeyDigest)||MessageDigest.isEqual(d,schedulerKeyDigest))throw new GeneralSecurityException("regional signer must be independent");return mac(key,payload());}
 }
 static String hex(UUID u){return u.toString().replace("-","");}
 static boolean real(UUID u){return u!=null&&!u.equals(new UUID(0,0));}
 static boolean digest(String s){return s!=null&&s.matches("[a-f0-9]{64}")&&!s.equals("0".repeat(64));}
 static byte[] canonical(Object value){return json(value).getBytes(StandardCharsets.US_ASCII);}
 private static String json(Object v){
   if(v==null)return "null";
   if(v instanceof String s&&s.matches("[A-Za-z0-9_.:/-]{1,200}"))return "\""+s+"\"";
   if(v instanceof Integer||v instanceof Long)return v.toString();
   if(v instanceof List<?> a){var out=new StringJoiner(",","[","]");for(var e:a)out.add(json(e));return out.toString();}
   if(v instanceof Map<?,?> m){var sorted=new TreeMap<String,Object>();for(var e:m.entrySet()){if(!(e.getKey() instanceof String k))throw new IllegalArgumentException("noncanonical field");sorted.put(k,e.getValue());}var out=new StringJoiner(",","{","}");for(var e:sorted.entrySet())out.add(json(e.getKey())+":"+json(e.getValue()));return out.toString();}
   throw new IllegalArgumentException("noncanonical value");
 }
 private static byte[] mac(SecretKey k,byte[] raw)throws GeneralSecurityException{
   if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32)throw new GeneralSecurityException("exact supplied key required");
   var h=Mac.getInstance("HmacSHA256");h.init(k);return h.doFinal(raw);
 }
 private static boolean authentic(SecretKey k,String domain,Map<String,Object> f,byte[] tag)throws GeneralSecurityException{
   return tag!=null&&tag.length==32&&MessageDigest.isEqual(tag,mac(k,canonical(List.of(domain,f))));
 }
 static boolean eligible(Projection p,Scope scope,FiftyStage33Roster.Site site,UUID actor,UUID session,long now){
   return p!=null&&scope!=null&&scope.exact()&&site!=null&&scope.equals(p.scope())&&real(actor)&&real(session)&&!actor.equals(session)
       &&actor.equals(p.actor())&&session.equals(p.session())&&site.realm().equals(p.realm())&&p.characterLevel()>=site.level()&&p.characterLevel()<=10
       &&(p.regionalMilestoneLevel()==0||p.regionalMilestoneLevel()==3||p.regionalMilestoneLevel()==6)&&p.regionalMilestoneLevel()>=site.milestone()
       &&p.observed()>=0&&p.observed()<=now&&now-p.observed()<=40&&digest(p.nativeRegionalProofSha());
 }
 static Map<String,Object> gateFields(Projection p,FiftyStage33Roster.Site s,String purpose,long generation,long now){
   Map<String,Object> f=new TreeMap<>();
   f.put("schema",DOMAIN);f.put("scope",p.scope().fields());f.put("purpose",purpose);f.put("slot",s.slot());f.put("generation",generation);
   f.put("actor",hex(p.actor()));f.put("session",hex(p.session()));f.put("realm",s.realm());f.put("characterLevel",p.characterLevel());f.put("regionalMilestoneLevel",p.regionalMilestoneLevel());
   f.put("observed",p.observed());f.put("expires",Math.min(p.observed()+40,now+10));f.put("nativeRegionalProofSha",p.nativeRegionalProofSha());return Map.copyOf(f);
 }
 static boolean runtime(MinecraftServer s,class_3218 w){
   if(s==null||w==null||!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||s.method_3724()||!s.method_43500()||s.method_30002()!=w||w.method_8503()!=s||!w.method_27983().equals(class_1937.field_25179))return false;
   var p=d.method_16705();return p.field_16813&&p.field_39018&&p.field_16805&&!p.field_16818&&!p.field_16819&&!p.field_16806&&!p.field_44985
     &&"127.0.0.1".equals(p.field_16829)&&"127.0.0.1".equals(s.method_3819())&&"ORIGINS-Private-Rehearsal".equals(p.field_16820)&&s.method_3760().method_14614();
 }
 static boolean versions(){return release("minecraft","1.21.1")&&release("fabricloader","0.20.1")&&release("fabric-api","0.116.19+1.21.1")&&release("cobblemon","1.8.4+1.21.1");}
 private static boolean release(String id,String v){return FabricLoader.getInstance().getModContainer(id).map(m->v.equals(m.getMetadata().getVersion().getFriendlyString())).orElse(false);}
 static boolean actor(MinecraftServer s,class_3218 w,class_3222 a,class_7822 session,class_2535 connection){return actorIdentity(s,w,a,session,connection)&&a.method_24828();}
 static boolean actorIdentity(MinecraftServer s,class_3218 w,class_3222 a,class_7822 session,class_2535 connection){
   if(a==null||session==null||connection==null||session.method_51466()||!real(session.comp_1085())||a.field_13987==null||a.field_13987.method_32311()!=a||a.method_45163()!=session
       ||a.method_37908()!=w||a.method_31481()||!a.method_5805()||a.field_13974.method_14257()!=class_1934.field_9216||!connection.method_10758()||!connection.method_10771()||connection.method_10756())return false;
   var profile=a.method_7334();var mgr=s.method_3760();var peer=connection.method_10755();
   return profile!=null&&a.method_5667().equals(profile.getId())&&mgr.method_14602(a.method_5667())==a&&mgr.method_14587(profile)&&!mgr.method_14569(profile)&&peer instanceof InetSocketAddress ip&&ip.getAddress()!=null&&ip.getAddress().isLoopbackAddress();
 }
 static boolean onSite(class_3218 w,class_3222 a,FiftyStage33Roster.Site q){
   if(Math.abs(a.method_23317()-q.ox()-.5)>.31||Math.abs(a.method_23318()-q.oy())>.08||Math.abs(a.method_23321()-q.oz()-.5)>.31)return false;
   for(int x=(q.bx()-8)>>4;x<=(q.bx()+8)>>4;x++)for(int z=(q.bz()-8)>>4;z<=(q.bz()+8)>>4;z++)if(!w.method_8398().method_12123(x,z))return false;
   return w.method_8398().method_12123(q.ox()>>4,q.oz()>>4)&&w.method_8320(new class_2338(q.ox(),q.oy(),q.oz())).method_26215()&&w.method_8320(new class_2338(q.ox(),q.oy()+1,q.oz())).method_26215();
 }
 static boolean trustedStage(MinecraftServer s,class_3218 w,Scope scope,StageReview review,byte[] stageTag,SecretKey stageKey,FiftyStage33NativeInventory.Witness files,long now)throws Exception{
   if(review==null||!scope.equals(review.scope())||!digest(review.rootPathSha())||review.issuedTick()<0||review.issuedTick()>now||review.expiresTick()<now||review.expiresTick()-review.issuedTick()>1200
       ||!authentic(stageKey,STAGE,review.fields(),stageTag)||!FiftyStage33NativeInventory.loaded(s,files,review.orderedEnabled()))return false;
   return files.rootMatches(review)&&w.method_8510()==now;
 }
 public static Gate observe(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,Scope scope,String slot,long generation,String purpose,
                            StageReview review,byte[] stageTag,SecretKey stageKey,SecretKey schedulerKey,FiftyStage33NativeInventory.Witness files,Host host){
   if(!requested||scope==null||!scope.exact()||host==null||generation<=0||(!"SAFE_NATIVE_SPAWN_PREPARE".equals(purpose)&&!"FIRST_NATIVE_ENGAGEMENT".equals(purpose))||!runtime(s,w)||!versions()||a==null)return null;
   try{
     if(stageKey==null||schedulerKey==null||Arrays.equals(stageKey.getEncoded(),schedulerKey.getEncoded()))return null;
     var site=FiftyStage33Roster.exact(slot);if(site==null)return null;
     long now=w.method_8510();if(now<0||!trustedStage(s,w,scope,review,stageTag,stageKey,files,now))return null;
     Field f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible()||a.field_13987==null)return null;
     var session=a.method_45163();var connection=(class_2535)f.get(a.field_13987);
     if(!actor(s,w,a,session,connection)||!onSite(w,a,site)||!host.independentWorldAndSeatCurrent(s,w,a,scope,slot,generation,now))return null;
     var p=host.projection(s,w,a,now);if(!eligible(p,scope,site,a.method_5667(),session.comp_1085(),now)||!authentic(schedulerKey,PROJECTION,p.fields(),host.projectionTag(p)))return null;
     if(!p.equals(host.projection(s,w,a,now))||!host.independentWorldAndSeatCurrent(s,w,a,scope,slot,generation,now)||!actor(s,w,a,session,connection)||f.get(a.field_13987)!=connection
       ||!onSite(w,a,site)||!trustedStage(s,w,scope,review,stageTag,stageKey,files,now))return null;
     return new Gate(gateFields(p,site,purpose,generation,now),stageKey,schedulerKey);
   }catch(Exception|LinkageError refused){return null;}
 }
 private FiftyRegionalAdmission(){}
}
