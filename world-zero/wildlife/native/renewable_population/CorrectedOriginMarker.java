package origins.nativeproof;
import com.mojang.serialization.*;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
/** Distinct persisted corrected fresh origin. Cannot be decoded as or
 * migrated automatically from the historical FiftyOriginMarker. Guardian
 * remains held until actual successor class-provider proof is reviewed. */
public record CorrectedOriginMarker(UUID owner,UUID session,CorrectedOriginScope scope,String phase,int realm,int role,int xp,int level,int points,List<Integer> talents,long revision,long savedTick,String previous,String proof){
 public static final String ID="origins:corrected_origin_profile";
 public CorrectedOriginMarker{talents=talents==null?null:List.copyOf(talents);}
 private record Identity(UUID owner,UUID session,CorrectedOriginScope scope){}
 private record Progress(String phase,int realm,int role,int xp,int level,int points,List<Integer> talents,long revision,long savedTick,String previous,String proof){}
 private static final Codec<Identity> IC=RecordCodecBuilder.create(i->i.group(CorrectedOriginScope.UUID_CODEC.fieldOf("owner").forGetter(Identity::owner),CorrectedOriginScope.UUID_CODEC.fieldOf("session").forGetter(Identity::session),CorrectedOriginScope.CODEC.fieldOf("scope").forGetter(Identity::scope)).apply(i,Identity::new));
 private static final Codec<Progress> PC=RecordCodecBuilder.create(i->i.group(Codec.STRING.fieldOf("phase").forGetter(Progress::phase),Codec.INT.fieldOf("realm").forGetter(Progress::realm),Codec.INT.fieldOf("role").forGetter(Progress::role),Codec.INT.fieldOf("xp").forGetter(Progress::xp),Codec.INT.fieldOf("level").forGetter(Progress::level),Codec.INT.fieldOf("points").forGetter(Progress::points),Codec.INT.listOf().fieldOf("talents").forGetter(Progress::talents),Codec.LONG.fieldOf("revision").forGetter(Progress::revision),Codec.LONG.fieldOf("saved_tick").forGetter(Progress::savedTick),Codec.STRING.fieldOf("previous").forGetter(Progress::previous),Codec.STRING.fieldOf("proof").forGetter(Progress::proof)).apply(i,Progress::new));
 public static final Codec<CorrectedOriginMarker> CODEC=RecordCodecBuilder.<CorrectedOriginMarker>create(i->i.group(IC.fieldOf("identity").forGetter(m->new Identity(m.owner,m.session,m.scope)),PC.fieldOf("progress").forGetter(m->new Progress(m.phase,m.realm,m.role,m.xp,m.level,m.points,m.talents,m.revision,m.savedTick,m.previous,m.proof))).apply(i,(a,b)->new CorrectedOriginMarker(a.owner,a.session,a.scope,b.phase,b.realm,b.role,b.xp,b.level,b.points,b.talents,b.revision,b.savedTick,b.previous,b.proof))).validate(m->m.valid()?DataResult.success(m):DataResult.error(()->"wrong corrected origin marker"));
 public boolean valid(){
  if(scope==null||!scope.exact()||!FiftyRegionalAdmission.real(owner)||!FiftyRegionalAdmission.real(session)||new HashSet<>(List.of(owner,session,scope.deployment(),scope.world())).size()!=4||realm<1||realm>3||phase==null||savedTick<0||!FiftyRegionalAdmission.digest(proof)||talents==null||talents.size()!=4||talents.stream().anyMatch(n->n==null||n<0||n>2)||points<0||points+talents.stream().filter(n->n!=0).count()!=level-1||talents.get(1)!=0||talents.get(2)!=0||talents.get(3)!=0)return false;
  if(phase.equals("HOME"))return revision==1&&"none".equals(previous)&&role==0&&xp==0&&level==1&&points==0&&talents.getFirst()==0;
  if(!FiftyRegionalAdmission.digest(previous)||role<1||role>6)return false; // Role6 issuance requires opaque native Guardian observation.
  return switch(phase){case "CLASS"->revision==2&&xp==0&&level==1&&points==0&&talents.getFirst()==0;case "MOUTH"->revision==3&&xp==1&&level==2;case "FIELD"->revision==4&&xp==2&&level==2;case "PAID"->revision==5&&xp==3&&level==3;default->false;};
 }
 public String realmName(){return realm>=1&&realm<=3?List.of("articuno","zapdos","moltres").get(realm-1):null;}
 public Map<String,Object> wire(){return Map.ofEntries(Map.entry("scope",scope.fields()),Map.entry("owner",FiftyRegionalAdmission.hex(owner)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("phase",phase),Map.entry("realm",realm),Map.entry("role",role),Map.entry("xp",xp),Map.entry("level",level),Map.entry("points",points),Map.entry("talents",talents),Map.entry("revision",revision),Map.entry("savedTick",savedTick),Map.entry("previous",previous),Map.entry("proof",proof));}
 public String digest(){try{return ModeCaptureSpawnProof.serial(FiftyRegionalAdmission.canonical(wire()));}catch(java.security.GeneralSecurityException e){throw new IllegalStateException(e);}}
 public boolean follows(CorrectedOriginMarker old){
  if(!valid())return false;if(old==null)return phase.equals("HOME");
  if(!old.valid()||!owner.equals(old.owner)||!scope.equals(old.scope)||realm!=old.realm||revision!=old.revision+1||savedTick<old.savedTick||!previous.equals(old.digest())||proof.equals(old.proof))return false;
  return switch(phase){case "CLASS"->old.phase.equals("HOME");case "MOUTH"->old.phase.equals("CLASS")&&role==old.role&&points==old.points+1&&talents.equals(old.talents);case "FIELD"->old.phase.equals("MOUTH")&&role==old.role&&points==old.points&&talents.equals(old.talents);case "PAID"->old.phase.equals("FIELD")&&role==old.role&&points==old.points+1&&talents.equals(old.talents);default->false;};
 }
}
