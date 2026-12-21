package origins.nativeproof;
import com.mojang.serialization.*;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import java.util.*;
/** Initial same-player origin marker, separate from eventual hunt XP marker.
 * No receipt or marker automatically makes Guardian or old scoreboard live. */
public record FiftyOriginMarker(UUID owner,UUID deployment,UUID world,UUID session,String archive,String policy,String stage,String packset,
 String phase,int realm,int role,int xp,int level,int points,List<Integer> talents,long revision,long savedTick,String previous,String proof){
 public FiftyOriginMarker{if(talents!=null)talents=List.copyOf(talents);}
 public static final String ID="origins:fifty_origin_profile";
 record Identity(UUID owner,UUID deployment,UUID world,UUID session,String archive,String policy,String stage,String packset){}
 record Progress(String phase,int realm,int role,int xp,int level,int points,List<Integer> talents,long revision,long savedTick,String previous,String proof){}
 private static final Codec<UUID> U=Codec.STRING.comapFlatMap(v->{try{var u=UUID.fromString(v);return FiftyRegionalAdmission.real(u)&&u.toString().equals(v)?DataResult.success(u):DataResult.error(()->"invalid UUID");}catch(IllegalArgumentException e){return DataResult.error(()->"invalid UUID");}},UUID::toString);
 private static final Codec<Identity> IC=RecordCodecBuilder.create(x->x.group(U.fieldOf("owner").forGetter(Identity::owner),U.fieldOf("deployment").forGetter(Identity::deployment),U.fieldOf("world").forGetter(Identity::world),U.fieldOf("session").forGetter(Identity::session),Codec.STRING.fieldOf("archive").forGetter(Identity::archive),Codec.STRING.fieldOf("policy").forGetter(Identity::policy),Codec.STRING.fieldOf("stage").forGetter(Identity::stage),Codec.STRING.fieldOf("packset").forGetter(Identity::packset)).apply(x,Identity::new));
 private static final Codec<Progress> PC=RecordCodecBuilder.create(x->x.group(Codec.STRING.fieldOf("phase").forGetter(Progress::phase),Codec.INT.fieldOf("realm").forGetter(Progress::realm),Codec.INT.fieldOf("role").forGetter(Progress::role),Codec.INT.fieldOf("xp").forGetter(Progress::xp),Codec.INT.fieldOf("level").forGetter(Progress::level),Codec.INT.fieldOf("points").forGetter(Progress::points),Codec.INT.listOf().fieldOf("talents").forGetter(Progress::talents),Codec.LONG.fieldOf("revision").forGetter(Progress::revision),Codec.LONG.fieldOf("saved_tick").forGetter(Progress::savedTick),Codec.STRING.fieldOf("previous").forGetter(Progress::previous),Codec.STRING.fieldOf("proof").forGetter(Progress::proof)).apply(x,Progress::new));
 public static final Codec<FiftyOriginMarker> CODEC=RecordCodecBuilder.<FiftyOriginMarker>create(x->x.group(IC.fieldOf("identity").forGetter(p->new Identity(p.owner,p.deployment,p.world,p.session,p.archive,p.policy,p.stage,p.packset)),PC.fieldOf("progress").forGetter(p->new Progress(p.phase,p.realm,p.role,p.xp,p.level,p.points,p.talents,p.revision,p.savedTick,p.previous,p.proof))).apply(x,(i,p)->new FiftyOriginMarker(i.owner,i.deployment,i.world,i.session,i.archive,i.policy,i.stage,i.packset,p.phase,p.realm,p.role,p.xp,p.level,p.points,p.talents,p.revision,p.savedTick,p.previous,p.proof))).validate(p->p.valid()?DataResult.success(p):DataResult.error(()->"invalid exact initial origin marker"));
 public boolean valid(){
   if(!FiftyRegionalAdmission.real(owner)||!FiftyRegionalAdmission.real(deployment)||!FiftyRegionalAdmission.real(world)||!FiftyRegionalAdmission.real(session)||new HashSet<>(List.of(owner,deployment,world,session)).size()!=4
     ||!new FiftyRegionalAdmission.Scope(deployment,world,archive,policy,stage,packset).exact()||realm<1||realm>3||phase==null||savedTick<0||!FiftyRegionalAdmission.digest(proof)||talents==null||talents.size()!=4||talents.stream().anyMatch(t->t==null||t<0||t>2)||points<0||points+talents.stream().filter(t->t!=0).count()!=level-1||talents.get(1)!=0||talents.get(2)!=0||talents.get(3)!=0)return false;
   if(phase.equals("HOME"))return revision==1&&"none".equals(previous)&&role==0&&xp==0&&level==1&&points==0&&talents.get(0)==0;
   if(!FiftyRegionalAdmission.digest(previous)||role<1||role>5)return false; // exact current class pack intentionally reserves Guardian
   return switch(phase){case "CLASS"->revision==2&&xp==0&&level==1&&points==0&&talents.get(0)==0;case "MOUTH"->revision==3&&xp==1&&level==2;case "FIELD"->revision==4&&xp==2&&level==2;case "PAID"->revision==5&&xp==3&&level==3;default->false;};
 }
 public Map<String,Object> wire(){Map<String,Object> x=new TreeMap<>();x.put("owner",FiftyRegionalAdmission.hex(owner));x.put("deployment",FiftyRegionalAdmission.hex(deployment));x.put("world",FiftyRegionalAdmission.hex(world));x.put("session",FiftyRegionalAdmission.hex(session));x.put("archive",archive);x.put("policy",policy);x.put("stage",stage);x.put("packset",packset);x.put("phase",phase);x.put("realm",realm);x.put("role",role);x.put("xp",xp);x.put("level",level);x.put("points",points);x.put("talents",talents);x.put("revision",revision);x.put("savedTick",savedTick);x.put("previous",previous);x.put("proof",proof);return Map.copyOf(x);}
 public String digest(){try{return FiftyStage33NativeInventory.sha(FiftyRegionalAdmission.canonical(wire()));}catch(java.security.GeneralSecurityException e){throw new IllegalStateException(e);}}
 public boolean follows(FiftyOriginMarker old){
   if(!valid())return false;if(old==null)return phase.equals("HOME");
   if(!old.valid()||!owner.equals(old.owner)||!deployment.equals(old.deployment)||!world.equals(old.world)||!archive.equals(old.archive)||!policy.equals(old.policy)||!stage.equals(old.stage)||!packset.equals(old.packset)||realm!=old.realm||revision!=old.revision+1||savedTick<old.savedTick||!previous.equals(old.digest())||proof.equals(old.proof))return false;
   return switch(phase){case "CLASS"->old.phase.equals("HOME");case "MOUTH"->old.phase.equals("CLASS")&&role==old.role&&points==old.points+1&&talents.equals(old.talents);case "FIELD"->old.phase.equals("MOUTH")&&role==old.role&&points==old.points&&talents.equals(old.talents);case "PAID"->old.phase.equals("FIELD")&&role==old.role&&points==old.points+1&&talents.equals(old.talents);default->false;};
 }
}
