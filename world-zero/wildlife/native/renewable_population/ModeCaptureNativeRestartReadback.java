package origins.nativeproof;

import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** One actual native authenticated fresh-session cached owned readback after
 * independently reviewed same world stopped export/new boot. No storage loads,
 * restart invocation, ownership mutation, or automatic activation. */
public final class ModeCaptureNativeRestartReadback {
 static final String PERMIT="ORIGINS-STAGE33-MODE-CAPTURE-RESTART-PERMIT-V2";
 static final String READBACK="ORIGINS-STAGE33-MODE-CAPTURE-RESTART-READBACK-V2";
 private ModeCaptureNativeRestartReadback(){}
 public record Review(FiftyRegionalAdmission.Scope scope,String slot,long generation,UUID entity,UUID pokemon,UUID actor,UUID priorSession,
      String terminalSerial,UUID originBoot,UUID restartedBoot,String manifestSha,String species,int level,String ball,String location,long observed,long expires){
  public Map<String,Object> fields(){
    return Map.ofEntries(Map.entry("schema",PERMIT),Map.entry("scope",ModeCaptureNativeObserver.modeScope(scope)),Map.entry("slot",slot),Map.entry("generation",generation),
      Map.entry("entity",hex(entity)),Map.entry("pokemon",hex(pokemon)),Map.entry("actor",hex(actor)),Map.entry("priorSession",hex(priorSession)),Map.entry("terminalSerial",terminalSerial),
      Map.entry("originBoot",hex(originBoot)),Map.entry("restartedBoot",hex(restartedBoot)),Map.entry("manifestSha",manifestSha),Map.entry("species",species),Map.entry("level",level),
      Map.entry("ball",ball),Map.entry("location",location),Map.entry("observed",observed),Map.entry("expires",expires));
  }
  public byte[] payload(){return FiftyRegionalAdmission.canonical(fields());}
  boolean exact(long now){
    var s=FiftyStage33Roster.exact(slot);return scope!=null&&scope.exact()&&s!=null&&s.species().equals(species)&&s.level()==level&&generation>0
      &&FiftyRegionalAdmission.digest(terminalSerial)&&FiftyRegionalAdmission.digest(manifestSha)&&"cobblemon:poke_ball".equals(ball)&&Set.of("PARTY","PC").contains(location)
      &&List.of(entity,pokemon,actor,priorSession,originBoot,restartedBoot).stream().allMatch(FiftyRegionalAdmission::real)
      &&new HashSet<>(List.of(entity,pokemon,actor,priorSession,originBoot,restartedBoot,scope.deployment(),scope.world())).size()==8
      &&observed>=0&&observed<=now&&now<=expires&&expires-observed<=20;
  }
 }
 public record Permit(Review review,byte[] tag){
  public Permit{tag=tag==null?null:tag.clone();}
  @Override public byte[] tag(){return tag==null?null:tag.clone();}
  boolean exact(long now,SecretKey key)throws GeneralSecurityException{return review!=null&&review.exact(now)&&ModeCaptureSpawnProof.authentic(key,review.payload(),tag);}
 }
 public interface Host {
  default FiftyRegionalAdmission.Scope independentlyReviewedScope(MinecraftServer s,class_3218 w){return null;}
  default UUID independentlyReviewedServerBoot(MinecraftServer s,class_3218 w){return null;}
  default boolean exactStoppedExportReopened(MinecraftServer s,class_3218 w,Review review){return false;}
  default Permit independentRestartPermit(MinecraftServer s,class_3218 w,class_3222 actor){return null;}
  default FiftyRegionalAdmission.StageReview currentStageReview(MinecraftServer s,class_3218 w,long tick){return null;}
  default byte[] stageTag(FiftyRegionalAdmission.StageReview review){return null;}
  default void observedRestart(Token token){}
 }
 public static final class Token{
  private final Map<String,Object> fields;private final byte[] stage,permit;private final String digest;
  private Token(Review r,UUID session,long tick,SecretKey stageKey,SecretKey permitKey)throws GeneralSecurityException{
   var f=new TreeMap<String,Object>();f.put("schema",READBACK);f.put("scope",ModeCaptureNativeObserver.modeScope(r.scope()));f.put("slot",r.slot());f.put("generation",r.generation());
   f.put("entity",hex(r.entity()));f.put("pokemon",hex(r.pokemon()));f.put("actor",hex(r.actor()));f.put("terminalSerial",r.terminalSerial());f.put("originBoot",hex(r.originBoot()));
   f.put("restartedBoot",hex(r.restartedBoot()));f.put("freshSession",hex(session));f.put("manifestSha",r.manifestSha());f.put("species",r.species());f.put("level",r.level());f.put("ball",r.ball());f.put("location",r.location());f.put("observedTick",tick);
   f.put("nativeReadbackSha",ModeCaptureSpawnProof.serial(FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-CAPTURE-RESTART-NATIVE-READBACK-V2",r.fields(),hex(session),tick,"ACTUAL_AUTHENTICATED_NATIVE_OWNER","EXACT_PARTY_PC_BACKUP_DOUBLE_READ","LOADED_ALIAS_ABSENT"))));
   fields=Map.copyOf(f);digest=ModeCaptureSpawnProof.serial(payload());stage=stageKey.getEncoded().clone();permit=permitKey.getEncoded().clone();
  }
  public Map<String,Object> fields(){return fields;}public String proofSha(){return digest;}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(fields);}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(permit,key.getEncoded()))throw new GeneralSecurityException("separate restart readback signer");
   return ModeCaptureSpawnProof.mac(key,payload());
  }
 }
 public static boolean read(boolean requested,MinecraftServer s,class_3218 w,class_3222 a,Host h,SecretKey stageKey,SecretKey permitKey,FiftyStage33NativeInventory.Witness files){
  try{
   if(!requested||s==null||w==null||a==null||h==null||!ModeCaptureSpawnProof.distinct(stageKey,permitKey)||!FiftyRegionalAdmission.runtime(s,w)||!FiftyRegionalAdmission.versions())return false;
   long now=w.method_8510();var p=h.independentRestartPermit(s,w,a);if(p==null||!p.exact(now,permitKey))return false;var r=p.review();
   var session=a.method_45163();var field=class_8609.class.getDeclaredField("field_45013");if(!field.trySetAccessible())return false;var connection=(class_2535)field.get(a.field_13987);
   if(session==null||!FiftyRegionalAdmission.real(session.comp_1085())||r.priorSession().equals(session.comp_1085())||!r.actor().equals(a.method_5667())||!current(s,w,a,h,r,session,connection,stageKey,files,now)||!aliasAbsent(s,r))return false;
   var storage=Cobblemon.INSTANCE.getStorage();
   var one=NativeOwnedStorageWitness.inspectOwned(storage,a,null,r.actor(),r.pokemon(),r.species()).orElse(null);
   var two=NativeOwnedStorageWitness.inspectOwned(storage,a,null,r.actor(),r.pokemon(),r.species()).orElse(null);
   if(!NativeOwnedStorageWitness.sameOwned(one,two)||!NativeOwnedStorageWitness.exactCaptured(one,r.actor(),r.level(),r.ball())||!NativeOwnedStorageWitness.exactCaptured(two,r.actor(),r.level(),r.ball())
      ||!r.location().equals(one.location().name())||!current(s,w,a,h,r,session,connection,stageKey,files,now)||!aliasAbsent(s,r)||!p.exact(now,permitKey))return false;
   var next=h.independentRestartPermit(s,w,a);if(next==null||!r.equals(next.review())||!MessageDigest.isEqual(p.tag(),next.tag())||!next.exact(now,permitKey))return false;
   h.observedRestart(new Token(r,session.comp_1085(),now,stageKey,permitKey));return true;
  }catch(Exception|LinkageError denied){return false;}
 }
 private static boolean current(MinecraftServer s,class_3218 w,class_3222 a,Host h,Review r,class_7822 session,class_2535 connection,SecretKey key,FiftyStage33NativeInventory.Witness files,long now)throws Exception{
   var stage=h.currentStageReview(s,w,now);
   return w.method_8510()==now&&r.scope().equals(h.independentlyReviewedScope(s,w))&&r.restartedBoot().equals(h.independentlyReviewedServerBoot(s,w))
      &&h.exactStoppedExportReopened(s,w,r)&&FiftyRegionalAdmission.actorIdentity(s,w,a,session,connection)
      &&FiftyRegionalAdmission.trustedStage(s,w,r.scope(),stage,h.stageTag(stage),key,files,now)&&stage.equals(h.currentStageReview(s,w,now));
 }
 private static boolean aliasAbsent(MinecraftServer s,Review r){
   int n=0;for(var w:s.method_3738()){
    if(w.method_14190(r.entity())!=null||w.method_14190(r.pokemon())!=null)return false;
    for(var e:w.method_27909()){
     if(++n>8192||!FiftyRegionalAdmission.real(e.method_5667())||r.entity().equals(e.method_5667())||r.pokemon().equals(e.method_5667()))return false;
     if(e instanceof PokemonEntity p){var m=p.getPokemon();if(m==null||!FiftyRegionalAdmission.real(m.getUuid())||r.entity().equals(m.getUuid())||r.pokemon().equals(m.getUuid()))return false;}
    }
   }
   return true;
 }
 private static String hex(UUID u){return FiftyRegionalAdmission.hex(u);}
}
