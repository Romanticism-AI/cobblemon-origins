package origins.nativeproof;
import java.util.*;
import com.google.gson.*;
import javax.crypto.SecretKey;
import origins.huntxp.Stage33ClassProfileView;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Independently signed selected regional actor grant joined to sealed actual
 * native current profile and authenticated session (never scoreboard-only). */
public final class CorrectedCaptureActorGate {
 public static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-ACTOR-GATE-V1";
 public record Profile(Stage33ClassProfileView nativeProfile,Object admittedSession,Object life,Object combatProfile,Object room){}
 private final CorrectedOriginScope scope;private final UUID actor,session;private final String realm,profileSha,authSha,regionalSha,wireSha;private final int level,milestone;private final long observed,expires;
 private CorrectedCaptureActorGate(CorrectedOriginScope scope,UUID actor,UUID session,String realm,int level,int milestone,String profile,String auth,String regional,long observed,long expires,String wireSha){this.scope=scope;this.actor=actor;this.session=session;this.realm=realm;this.level=level;this.milestone=milestone;profileSha=profile;authSha=auth;regionalSha=regional;this.observed=observed;this.expires=expires;this.wireSha=wireSha;}
 public String wireSha(){return wireSha;}
 public String realm(){return realm;}public UUID actor(){return actor;}public UUID session(){return session;}
 public boolean current(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,class_3222 p,Profile profile,long now){
  try{if(!scope.equals(sc)||now<observed||now>expires||w.method_8503()!=s||w.method_8510()!=now||p==null||p.method_45163()==null||!actor.equals(p.method_5667())||!session.equals(p.method_45163().comp_1085())||profile==null||profile.nativeProfile()==null)return false;
   var v=profile.nativeProfile();return v.correctedSelected()&&actor.equals(v.account())&&v.level()==level&&profileSha.equals(v.nativeProfileSha())&&exactRealm(realm,v.fields().get("realm"),v.originOnly())&&v.current(s,w,p,profile.admittedSession(),profile.life(),profile.combatProfile(),profile.room(),s.method_3780());
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 static boolean exactRealm(String gate,Object nativeRealm,boolean originOnly){
  if(!(nativeRealm instanceof String realm))return false;
  return switch(gate){case "Articuno"->(originOnly?"articuno":"Articuno").equals(realm);case "Zapdos"->(originOnly?"zapdos":"Zapdos").equals(realm);case "Moltres"->(originOnly?"moltres":"Moltres").equals(realm);default->false;};
 }
 public CorrectedCaptureSpawnHost.Gate gate(CorrectedOriginScope sc,MinecraftServer s,class_3218 w,class_3222 p,Profile profile,CorrectedOrdinarySiteCatalog.Site site,long now){
  return site!=null&&realm.equals(site.realm())&&level>=site.level()&&milestone>=site.regionalFloor()&&current(sc,s,w,p,profile,now)?new CorrectedCaptureSpawnHost.Gate(level,milestone,profileSha,authSha,regionalSha):null;
 }
 public static CorrectedCaptureActorGate verify(CorrectedOriginScope scope,byte[] raw,byte[] tag,SecretKey key,long now){
  try{if(scope==null||!scope.exact()||raw==null||raw.length>32768||!ModeCaptureSpawnProof.authentic(key,raw,tag))return null;var d=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII));if(!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(d).getBytes(java.nio.charset.StandardCharsets.US_ASCII)))return null;var a=d.getAsJsonArray();if(a.size()!=2||!DOMAIN.equals(a.get(0).getAsString()))return null;
   var v=a.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("scope","actor","session","realm","characterLevel","regionalMilestoneLevel","profileProofSha","authProofSha","regionalProofSha","observed","expires"));var sc=v.getAsJsonObject("scope");var expected=CorrectedCaptureNativeObserver.modeScope(scope);ModeV2DeploymentPermit.exact(sc,expected.keySet());for(var e:expected.entrySet())if(!e.getValue().equals(ModeV2DeploymentPermit.str(sc,e.getKey())))return null;
   var actor=ModeV2DeploymentPermit.uid(v,"actor");var session=ModeV2DeploymentPermit.uid(v,"session");String realm=ModeV2DeploymentPermit.str(v,"realm"),profile=ModeV2DeploymentPermit.str(v,"profileProofSha"),auth=ModeV2DeploymentPermit.str(v,"authProofSha"),regional=ModeV2DeploymentPermit.str(v,"regionalProofSha");int level=Math.toIntExact(ModeV2DeploymentPermit.num(v,"characterLevel")),milestone=Math.toIntExact(ModeV2DeploymentPermit.num(v,"regionalMilestoneLevel"));long t=ModeV2DeploymentPermit.num(v,"observed"),u=ModeV2DeploymentPermit.num(v,"expires");
   if(actor.equals(session)||!FiftyRegionalAdmission.real(actor)||!FiftyRegionalAdmission.real(session)||!Set.of("Articuno","Zapdos","Moltres").contains(realm)||level<1||level>10||!Set.of(0,3,6,10).contains(milestone)||!FiftyRegionalAdmission.digest(profile)||!FiftyRegionalAdmission.digest(auth)||!FiftyRegionalAdmission.digest(regional)||new HashSet<>(List.of(profile,auth,regional)).size()!=3||t>now||u<now||u-t>20)return null;
   return new CorrectedCaptureActorGate(scope,actor,session,realm,level,milestone,profile,auth,regional,t,u,ModeCaptureSpawnProof.serial(raw));
  }catch(Exception|LinkageError denied){return null;}
 }
}
