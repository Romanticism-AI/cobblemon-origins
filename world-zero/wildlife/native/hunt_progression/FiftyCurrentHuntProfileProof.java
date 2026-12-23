package origins.huntxp;
import com.google.gson.Gson;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import javax.crypto.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.minecraft.*;
/** Read-only current actor proof from actual independently durable stage33
 * hunt XP marker and score mirror. No scoreboard fallback or mutation. */
public final class FiftyCurrentHuntProfileProof{
 public interface Host{default boolean exactCurrentDurableProfile(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof proof,long t){return false;}default boolean exactSelectedScopeCurrent(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof proof,long t){return false;}}
 private final Map<String,Object> fields;
 private FiftyCurrentHuntProfileProof(Map<String,Object> f){
   var copy=new TreeMap<String,Object>(f);Object nested=copy.get("scope");
   if(!(nested instanceof Map<?,?> source))throw new IllegalArgumentException("exact current profile scope");
   var scope=new TreeMap<String,Object>();for(var e:source.entrySet()){if(!(e.getKey() instanceof String key)||!(e.getValue() instanceof String))throw new IllegalArgumentException("exact profile scope value");scope.put(key,e.getValue());}
   copy.put("scope",Collections.unmodifiableMap(scope));fields=Collections.unmodifiableMap(copy);
 }
 public Map<String,Object> fields(){return fields;}
 private static byte[] canonical(Object v){return new Gson().toJson(v).getBytes(StandardCharsets.US_ASCII);}
 private static String sha(byte[] v)throws GeneralSecurityException{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(v));}
 private static String hex(UUID u){return u.toString().replace("-","");}
 public byte[] seal(SecretKey key)throws GeneralSecurityException{
   if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32||Arrays.equals(key.getEncoded(),new byte[32]))throw new GeneralSecurityException("independent native current profile key");
   var mac=Mac.getInstance("HmacSHA256");mac.init(key);return mac.doFinal(canonical(List.of("ORIGINS-STAGE33-CURRENT-CHARACTER-PROFILE-V1",fields)));
 }
 static DungeonRewardCommitWire.Wire rewardProfile(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof proof,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> type,Host h,byte[] key)throws GeneralSecurityException{
   var current=observe(w,a,proof,mirror,type,h);if(current==null)return null;
   var m=proof.mark();var v=new TreeMap<String,Object>();
   for(String k:List.of("scope","actor","session","role","xp","observed","nativeProfileSha"))v.put(k,current.fields().get(k));
   v.put("realm",List.of("articuno","zapdos","moltres").get(m.realm()-1));v.put("level",m.level());v.put("points",m.points());v.put("talents",m.talents());v.put("milestones",m.milestones());v.put("revision",m.revision());v.put("nativeFileSha",proof.playerFileSha());if(m.migration())v.put("migrationProofSha",m.claim());
   return DungeonRewardCommitWire.signed("ORIGINS-STAGE33-DUNGEON-REWARD-PROFILE-V1",v,key);
 }
 static FiftyCurrentHuntProfileProof observe(class_3218 w,class_3222 a,FiftyHuntXpNativeSave.DurableProof proof,FiftyHuntXpScoreMirror.MirrorProof mirror,AttachmentType<FiftyHuntXpPersistentProfile> type,Host h){
   if(w==null||a==null||proof==null||mirror==null||!mirror.exact(proof)||h==null||!FiftyHuntXpNativeSave.descriptor(type))return null;
   try{
     var m=proof.mark();var s=w.method_8503();long t=w.method_8510();if(!m.valid()||m.selected()&&(!FiftyHuntXpScoreMirror.currentExact(w,a,proof,type)||!h.exactSelectedScopeCurrent(w,a,proof,t))||!m.owner().equals(a.method_5667())||!s.method_18854()||!(s instanceof class_3176 d)||!s.method_3860()||!s.method_3828()||!s.method_43500()||s.method_3724()||s.method_30002()!=w||w.method_8503()!=s||a.method_37908()!=w||a.method_31481()||!a.method_5805()||a.field_13974.method_14257()!=class_1934.field_9216)return null;
     var settings=d.method_16705();if(!settings.field_16813||!settings.field_39018||!settings.field_16805||settings.field_16818||settings.field_16819||settings.field_16806||settings.field_44985||!"127.0.0.1".equals(settings.field_16829)||!"127.0.0.1".equals(s.method_3819())||!"ORIGINS-Private-Rehearsal".equals(settings.field_16820)||!s.method_3760().method_14614())return null;
     var session=a.method_45163();var profile=a.method_7334();if(session==null||session.method_51466()||session.comp_1085()==null||session.comp_1085().equals(new UUID(0,0))||profile==null||!a.method_5667().equals(profile.getId())||a.field_13987==null||a.field_13987.method_32311()!=a)return null;
     var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;var conn=(class_2535)f.get(a.field_13987);
     if(conn==null||!conn.method_10758()||!conn.method_10771()||conn.method_10756()||!(conn.method_10755() instanceof InetSocketAddress ip)||ip.getAddress()==null||!ip.getAddress().isLoopbackAddress()||s.method_3760().method_14602(a.method_5667())!=a||!s.method_3760().method_14587(profile)||s.method_3760().method_14569(profile)||!m.equals(((AttachmentTarget)a).getAttached(type))||!h.exactCurrentDurableProfile(w,a,proof,t))return null;
     var scope=new TreeMap<String,Object>(DungeonRewardCommitWire.scope(m));
     var marker=new TreeMap<String,Object>(scope);marker.put("owner",hex(m.owner()));marker.put("session",hex(m.session()));marker.put("claim",m.claim());marker.put("terminal",m.terminal());marker.put("slot",m.slot());marker.put("generation",m.generation());marker.put("realm",m.realm());marker.put("role",m.role());marker.put("xp",m.xp());marker.put("level",m.level());marker.put("points",m.points());marker.put("talents",m.talents());marker.put("milestones",m.milestones());marker.put("revision",m.revision());marker.put("previousXp",m.previousXp());marker.put("previousLevel",m.previousLevel());marker.put("previousPoints",m.previousPoints());marker.put("outcome",m.outcome());
     var v=new TreeMap<String,Object>();v.put("scope",scope);v.put("actor",hex(m.owner()));v.put("session",hex(session.comp_1085()));v.put("realm",List.of("Articuno","Zapdos","Moltres").get(m.realm()-1));v.put("role",m.role());v.put("characterLevel",m.level());v.put("xp",m.xp());v.put("profileRevision",m.revision());v.put("phase",m.dungeonReward()?"DUNGEON_REWARD":m.migration()?"SCOPE_MIGRATION":"HUNT_XP");v.put("observed",t);v.put("nativeProfileSha",sha(canonical(marker)));v.put("playerFileSha",proof.playerFileSha());
     if(a.method_45163()!=session||f.get(a.field_13987)!=conn||w.method_8510()!=t||!m.equals(((AttachmentTarget)a).getAttached(type))||!h.exactCurrentDurableProfile(w,a,proof,t)||m.selected()&&(!FiftyHuntXpScoreMirror.currentExact(w,a,proof,type)||!h.exactSelectedScopeCurrent(w,a,proof,t)))return null;
     return new FiftyCurrentHuntProfileProof(v);
   }catch(Exception|LinkageError refused){return null;}
 }
}
