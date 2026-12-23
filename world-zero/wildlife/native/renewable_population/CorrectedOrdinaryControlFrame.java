package origins.nativeproof;
import com.google.gson.*;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Independently authenticated ordinary current worker projection. Immutable,
 * source-mode distinct, no unverified actor, generation or clearance. */
final class CorrectedOrdinaryControlFrame {
 static final String DOMAIN="ORIGINS-CORRECTED-ORDINARY-CONTROL-V1";
 record Grant(UUID actor,UUID session,String realm,int level,int milestone,String profile,String auth,String regional,long observed){}
 record Row(String slot,long gen,String state,UUID entity,UUID pokemon,String bound,String reservation,String engagement,UUID actor,UUID session,UUID lead,UUID battle,Long engagementTick,String terminal,Long terminalTick,String retirement){}
 final CorrectedOriginScope scope;final UUID boot;final long observed,expires;final Map<String,Long> available;final Map<UUID,Grant> actors;final Map<String,Row> rows;
 private CorrectedOrdinaryControlFrame(CorrectedOriginScope s,UUID b,long t,long u,Map<String,Long> a,Map<UUID,Grant> g,Map<String,Row> r){scope=s;boot=b;observed=t;expires=u;available=Map.copyOf(a);actors=Map.copyOf(g);rows=Map.copyOf(r);}
 boolean current(long now){return observed<=now&&now<=expires;}
 private static String str(JsonObject v,String n){return ModeV2DeploymentPermit.str(v,n);}
 private static String optional(JsonObject v,String n){return v.get(n).isJsonNull()?null:str(v,n);}
 private static UUID id(JsonObject v,String n){return ModeV2DeploymentPermit.uid(v,n);}
 private static UUID optId(JsonObject v,String n){return v.get(n).isJsonNull()?null:id(v,n);}
 private static long num(JsonObject v,String n){return ModeV2DeploymentPermit.num(v,n);}
 private static Long optNum(JsonObject v,String n){return v.get(n).isJsonNull()?null:num(v,n);}
 private static boolean digest(String s){return FiftyRegionalAdmission.digest(s);}
 static CorrectedOrdinaryControlFrame verify(CorrectedOriginScope scope,UUID boot,byte[] raw,byte[] tag,SecretKey key,long now,Set<String> roster){
  try{
   if(scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||raw==null||raw.length<1||raw.length>262144||!ModeCaptureSpawnProof.authentic(key,raw,tag))return null;
   var json=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII));if(!Arrays.equals(raw,CorrectedCaptureBallFingerprint.canonical(json).getBytes(StandardCharsets.US_ASCII)))return null;var a=json.getAsJsonArray();if(a.size()!=2||!DOMAIN.equals(a.get(0).getAsString()))return null;
   var b=a.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(b,Set.of("scope","boot","observed","expires","available","actors","rows"));if(!b.get("scope").equals(new Gson().toJsonTree(scope.fields()))||!boot.equals(id(b,"boot")))return null;
   long t=num(b,"observed"),u=num(b,"expires");if(t>now||now>u||u-t>20)return null;
   var available=new HashMap<String,Long>();var grants=new HashMap<UUID,Grant>();var rows=new HashMap<String,Row>();var sessions=new HashSet<UUID>();var targets=new HashSet<UUID>();
   var ar=b.getAsJsonArray("actors");if(ar.size()>50)return null;for(var el:ar){var v=el.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("actor","session","realm","characterLevel","regionalMilestoneLevel","profileProofSha","authProofSha","regionalProofSha","observed"));var g=new Grant(id(v,"actor"),id(v,"session"),str(v,"realm"),Math.toIntExact(num(v,"characterLevel")),Math.toIntExact(num(v,"regionalMilestoneLevel")),str(v,"profileProofSha"),str(v,"authProofSha"),str(v,"regionalProofSha"),num(v,"observed"));
    if(g.actor.equals(g.session)||!sessions.add(g.session)||g.level<1||g.level>10||!Set.of("Articuno","Zapdos","Moltres").contains(g.realm)||!Set.of(0,3,6,10).contains(g.milestone)||!digest(g.profile)||!digest(g.auth)||!digest(g.regional)||new HashSet<>(List.of(g.profile,g.auth,g.regional)).size()!=3||g.observed>t||t-g.observed>20||grants.put(g.actor,g)!=null)return null;}
   if(!Collections.disjoint(grants.keySet(),sessions))return null;
   var av=b.getAsJsonArray("available");if(av.size()>40)return null;for(var el:av){var v=el.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("slot","generation"));String slot=str(v,"slot");long gen=num(v,"generation");if(!roster.contains(slot)||gen<1||available.put(slot,gen)!=null)return null;}
   var rr=b.getAsJsonArray("rows");if(rr.size()>40)return null;for(var el:rr){var v=el.getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("slot","generation","state","entity","pokemon","boundSha","reservationSha","engagementSha","actor","session","lead","battle","engagementTick","terminalSha","terminalTick","retirementSha"));
    var r=new Row(str(v,"slot"),num(v,"generation"),str(v,"state"),id(v,"entity"),id(v,"pokemon"),optional(v,"boundSha"),optional(v,"reservationSha"),optional(v,"engagementSha"),optId(v,"actor"),optId(v,"session"),optId(v,"lead"),optId(v,"battle"),optNum(v,"engagementTick"),optional(v,"terminalSha"),optNum(v,"terminalTick"),optional(v,"retirementSha"));
    if(!roster.contains(r.slot)||r.gen<1||!targets.add(r.entity)||!targets.add(r.pokemon)||!Set.of("prepared","inserting","bound","reserved","engaged","terminal","retired").contains(r.state))return null;
    boolean bound=!Set.of("prepared","inserting").contains(r.state),reserved=Set.of("reserved","engaged","terminal","retired").contains(r.state),engaged=Set.of("engaged","terminal","retired").contains(r.state),terminal=Set.of("terminal","retired").contains(r.state);
    if((bound? !digest(r.bound):r.bound!=null)||(reserved? !digest(r.reservation)||r.actor==null||r.session==null||r.lead==null:r.reservation!=null||r.actor!=null||r.session!=null||r.lead!=null)||(engaged? !digest(r.engagement)||r.battle==null||r.engagementTick==null||r.engagementTick>t:r.engagement!=null||r.battle!=null||r.engagementTick!=null)||(terminal? !digest(r.terminal)||r.terminalTick==null||r.terminalTick<r.engagementTick||r.terminalTick>t:r.terminal!=null||r.terminalTick!=null)||("retired".equals(r.state)? !digest(r.retirement):r.retirement!=null)||available.containsKey(r.slot)&&(!"retired".equals(r.state)||available.get(r.slot)<=r.gen))return null;
    if(reserved&&new HashSet<>(List.of(r.actor,r.session,r.lead,r.entity,r.pokemon)).size()!=5||engaged&&!targets.add(r.battle)||rows.put(r.slot,r)!=null)return null;
   }
   if(!Collections.disjoint(grants.keySet(),targets)||!Collections.disjoint(sessions,targets))return null;
   for(var r:rows.values())if(r.actor!=null&&(targets.contains(r.actor)||targets.contains(r.session)||targets.contains(r.lead)))return null;
   return new CorrectedOrdinaryControlFrame(scope,boot,t,u,available,grants,rows);
  }catch(Exception|LinkageError denied){return null;}
 }
 CorrectedOrdinarySpawnHost.Gate gate(MinecraftServer s,class_3218 w,class_3222 actor,CorrectedCaptureActorGate.Profile profile,CorrectedOrdinarySiteCatalog.Site site,long now){
  try{if(!current(now)||site==null||actor==null||profile==null||actor.method_45163()==null)return null;var g=actors.get(actor.method_5667());var p=profile.nativeProfile();
   return g!=null&&now-g.observed<=20&&p!=null&&!p.retainedOnly()&&p.correctedSelected()&&g.session.equals(actor.method_45163().comp_1085())&&g.realm.equals(site.realm())&&g.level>=site.level()&&g.milestone>=site.regionalFloor()&&p.level()==g.level&&p.nativeProfileSha().equals(g.profile)&&CorrectedCaptureActorGate.exactRealm(g.realm,p.fields().get("realm"),p.originOnly())&&p.current(s,w,actor,profile.admittedSession(),profile.life(),profile.combatProfile(),profile.room(),s.method_3780())?new CorrectedOrdinarySpawnHost.Gate(g.level,g.milestone,g.profile,g.auth,g.regional):null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }

 static final class Reader{
  private final Path root;private final PosixFileAttributes identity;private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final SecretKey key;private final Set<String> roster;private volatile CorrectedOrdinaryControlFrame frame;private byte[] bytes;
  Reader(Path root,Thread game,CorrectedOriginScope scope,UUID boot,SecretKey key,Set<String> slots)throws Exception{
   if(root==null||game==null||Thread.currentThread()==game||!root.isAbsolute()||!root.equals(root.toRealPath())||scope==null||!scope.exact()||!ModeCaptureSpawnProof.key(key)||!FiftyRegionalAdmission.real(boot)||slots==null||slots.isEmpty()||slots.size()>40)throw new IllegalArgumentException("private ordinary reader");
   this.root=root;this.game=game;this.scope=scope;this.boot=boot;this.key=key;roster=Set.copyOf(slots);identity=attrs(root);if(!sameRoot())throw new IllegalArgumentException("unsafe ordinary reader root");
  }
  private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
  private boolean sameRoot()throws Exception{var a=attrs(root);return root.equals(root.toRealPath())&&identity.fileKey()!=null&&identity.fileKey().equals(a.fileKey())&&identity.owner().equals(a.owner())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"));}
  synchronized boolean refresh(long now){
   try{if(Thread.currentThread()==game||!sameRoot())return false;var p=root.resolve("current.ordinary");var a=attrs(p);if(!a.isRegularFile()||a.fileKey()==null||!identity.owner().equals(a.owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>524288||!Integer.valueOf(1).equals(Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return false;
    byte[] data;try(var c=FileChannel.open(p,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var b=ByteBuffer.allocate(Math.toIntExact(a.size()));while(b.hasRemaining())if(c.read(b)<0)return false;if(c.size()!=a.size())return false;data=b.array();}
    var a2=attrs(p);if(!sameRoot()||!a.fileKey().equals(a2.fileKey())||a.size()!=a2.size()||!a.lastModifiedTime().equals(a2.lastModifiedTime()))return false;
    var v=JsonParser.parseString(new String(data,StandardCharsets.US_ASCII)).getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("raw","tag"));if(!Arrays.equals(data,CorrectedCaptureBallFingerprint.canonical(v).getBytes(StandardCharsets.US_ASCII)))return false;
    var f=verify(scope,boot,HexFormat.of().parseHex(str(v,"raw")),HexFormat.of().parseHex(str(v,"tag")),key,now,roster);if(f==null||frame!=null&&(f.observed<frame.observed||f.observed==frame.observed&&!Arrays.equals(bytes,data)))return false;bytes=data;frame=f;return true;
   }catch(Exception|LinkageError denied){return false;}
  }
  CorrectedOrdinaryControlFrame current(long now){var f=frame;return f!=null&&f.current(now)?f:null;}
 }
}
