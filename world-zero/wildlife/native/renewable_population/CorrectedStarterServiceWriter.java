package origins.nativeproof;
import com.google.gson.*;
import com.mojang.serialization.*;
import java.io.*;
import java.lang.reflect.*;
import java.nio.*;
import java.nio.channels.*;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Actual corrected starter-service native repair CAS. Independently earned
 * tool/part custody and shared FIELD_USE STARTED required; no old issuer,
 * generic vanilla item, score-only wear, or automatic registration. */
public final class CorrectedStarterServiceWriter {
 public static final String ID="origins:corrected_starter_paid_service_v1",DOMAIN=CorrectedPaidStarterProof.DOMAIN,CUSTODY="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-CUSTODY-V1",PREFLIGHT="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-PREFLIGHT-V1",PLANNED="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-PLANNED-PREFLIGHT-V2",RESUME="ORIGINS-STAGE33-CORRECTED-PAID-STARTER-RESUME-V1";
 private static final int MAX=8*1024*1024;
 public record Custody(UUID owner,UUID serial,int realm,String toolSha,String toolIssueSha,int wear,String partSha,String partIssueSha){
  boolean valid(){return FiftyRegionalAdmission.real(owner)&&FiftyRegionalAdmission.real(serial)&&!owner.equals(serial)&&realm>=1&&realm<=3&&wear>=0&&wear<=12&&List.of(toolSha,toolIssueSha,partSha,partIssueSha).stream().allMatch(FiftyRegionalAdmission::digest);}
 }
 public interface Host{
  default boolean noLegacyPaid(class_3218 world,class_3222 actor){return false;}
  default boolean independentlySettledService(class_3218 world,class_3222 actor,Proof exact,long tick){return false;}
  boolean currentCorrectedRuntime(class_3218 world,class_3222 actor,CorrectedOriginScope scope,long tick);
  boolean independentlySettledField(class_3218 world,class_3222 actor,CorrectedOriginNativeSave.DurableProof proof,long tick);
  /** Actual independently durable corrected issued-tool serial, current wear,
   * independently earned repair-part unit credit. Not custom_data alone. */
  Custody exactCustody(class_3218 world,class_3222 actor,CorrectedOriginNativeSave.DurableProof prior);
 }
 public record Mark(CorrectedOriginScope scope,UUID owner,UUID session,UUID nonce,String prior,int realm,int role,int grade,int selected,UUID toolSerial,String toolSha,String toolIssueSha,int wearBefore,int wearAfter,String partSha,String partIssueSha,String beforeInv,String afterInv,int pointsBefore,List<Integer> talents,long tick){
  public Mark{talents=talents==null?null:List.copyOf(talents);}
  public boolean valid(){return scope!=null&&scope.exact()&&FiftyRegionalAdmission.real(owner)&&FiftyRegionalAdmission.real(session)&&FiftyRegionalAdmission.real(nonce)&&FiftyRegionalAdmission.real(toolSerial)&&new HashSet<>(List.of(scope.world(),scope.deployment(),owner,session,nonce,toolSerial)).size()==6&&realm>=1&&realm<=3&&role>=1&&role<=6&&selected>=0&&selected<=8&&restore(realm,grade)>0&&wearBefore>=0&&wearAfter==wearBefore+restore(realm,grade)&&wearAfter<=12&&pointsBefore==1&&List.of(0,0,0,0).equals(talents)&&tick>=0&&List.of(prior,toolSha,toolIssueSha,partSha,partIssueSha,beforeInv,afterInv).stream().allMatch(FiftyRegionalAdmission::digest)&&!beforeInv.equals(afterInv);}
  public Map<String,Object> fields(){return Map.ofEntries(Map.entry("scope",scope.fields()),Map.entry("owner",FiftyRegionalAdmission.hex(owner)),Map.entry("session",FiftyRegionalAdmission.hex(session)),Map.entry("nonce",FiftyRegionalAdmission.hex(nonce)),Map.entry("prior",prior),Map.entry("realm",realm),Map.entry("role",role),Map.entry("grade",grade),Map.entry("selected",selected),Map.entry("toolSerial",FiftyRegionalAdmission.hex(toolSerial)),Map.entry("toolSha",toolSha),Map.entry("toolIssueSha",toolIssueSha),Map.entry("wearBefore",wearBefore),Map.entry("wearAfter",wearAfter),Map.entry("partSha",partSha),Map.entry("partIssueSha",partIssueSha),Map.entry("beforeInv",beforeInv),Map.entry("afterInv",afterInv),Map.entry("pointsBefore",pointsBefore),Map.entry("talents",talents),Map.entry("tick",tick));}
  public String digest(){return sha(FiftyRegionalAdmission.canonical(fields()));}
 }
 static String sha(byte[] b){try{return ModeCaptureSpawnProof.serial(b);}catch(GeneralSecurityException e){throw new IllegalStateException(e);}}
 static int restore(int realm,int grade){return switch(realm){case 1->grade==0?9:0;case 2->grade>=1&&grade<=3?6+2*grade:0;case 3->grade==1?10:grade==2||grade==3?12:0;default->0;};}
 static final Codec<Mark> CODEC=Codec.STRING.comapFlatMap(raw->{try{var v=JsonParser.parseString(raw).getAsJsonObject();var s=v.getAsJsonObject("scope");var scope=new CorrectedOriginScope(ModeV2DeploymentPermit.uid(s,"deployment"),ModeV2DeploymentPermit.uid(s,"world"),ModeV2DeploymentPermit.str(s,"archive"),ModeV2DeploymentPermit.str(s,"stage"),ModeV2DeploymentPermit.str(s,"packset"),ModeV2DeploymentPermit.str(s,"policy"),ModeV2DeploymentPermit.str(s,"geometryBasis"),ModeV2DeploymentPermit.str(s,"pairSelection"),ModeV2DeploymentPermit.str(s,"soloSelection"));
  var m=new Mark(scope,ModeV2DeploymentPermit.uid(v,"owner"),ModeV2DeploymentPermit.uid(v,"session"),ModeV2DeploymentPermit.uid(v,"nonce"),ModeV2DeploymentPermit.str(v,"prior"),num(v,"realm"),num(v,"role"),num(v,"grade"),num(v,"selected"),ModeV2DeploymentPermit.uid(v,"toolSerial"),ModeV2DeploymentPermit.str(v,"toolSha"),ModeV2DeploymentPermit.str(v,"toolIssueSha"),num(v,"wearBefore"),num(v,"wearAfter"),ModeV2DeploymentPermit.str(v,"partSha"),ModeV2DeploymentPermit.str(v,"partIssueSha"),ModeV2DeploymentPermit.str(v,"beforeInv"),ModeV2DeploymentPermit.str(v,"afterInv"),num(v,"pointsBefore"),v.getAsJsonArray("talents").asList().stream().map(JsonElement::getAsInt).toList(),ModeV2DeploymentPermit.num(v,"tick"));
  return m.valid()&&raw.equals(new String(FiftyRegionalAdmission.canonical(m.fields()),StandardCharsets.US_ASCII))?DataResult.success(m):DataResult.error(()->"wrong corrected paid marker");
 }catch(Exception e){return DataResult.error(()->"invalid corrected paid marker");}},m->new String(FiftyRegionalAdmission.canonical(m.fields()),StandardCharsets.US_ASCII));
 private static int num(JsonObject v,String k){return Math.toIntExact(ModeV2DeploymentPermit.num(v,k));}
 static String partText(int realm,int grade){
  if(restore(realm,grade)==0)return null;
  if(realm==1)return "{components:{\"minecraft:custom_data\":{stillwing:{kit:1b}},\"minecraft:custom_model_data\":423212,\"minecraft:custom_name\":'\"Stillwing Repair Kit\"',\"minecraft:max_stack_size\":1},count:1,id:\"minecraft:paper\"}";
  String key=realm==2?"stormfern_wrap":"cistern_fitting",name=realm==2?"Stormfern Wrap":"Cistern Fitting",base=realm==2?"paper":"copper_ingot";int model=realm==2?423241:423244;
  return "{components:{\"minecraft:custom_data\":{origins_craft:{key:\""+key+"\",quality:"+grade+"}},\"minecraft:custom_model_data\":"+model+",\"minecraft:custom_name\":'\""+name+" Q"+grade+"\"'},count:1,id:\"minecraft:"+base+"\"}";
 }
 static class_2487 unit(class_1799 stack,class_7225.class_7874 r){if(stack==null||stack.method_7960())return null;var n=class_1799.field_24671.encodeStart(r.method_57093(class_2509.field_11560),stack.method_46651(1)).getOrThrow();return n instanceof class_2487 t?t:null;}
 static String unitSha(class_2487 n){return n==null?null:sha(("origins/iceglass-native-unit/1\n"+n).getBytes(StandardCharsets.UTF_8));}
 static boolean tool(class_1799 stack,class_7225.class_7874 r,Custody custody){
  int realm=custody.realm;String sha=custody.toolSha;
  var n=unit(stack,r);if(n==null||stack.method_7947()!=1||!Objects.equals(sha,unitSha(n)))return false;var c=n.method_10562("components");var custom=c.method_10562("minecraft:custom_data");var d=custom.method_10562(realm==1?"stillwing":"origins_realm_harvest");var issued=custom.method_10562("origins_issued");if(!issued.method_25928("owner")||!issued.method_25928("serial")||!custody.owner.equals(issued.method_25926("owner"))||!custody.serial.equals(issued.method_25926("serial"))||!issued.method_10573("schema",3)||issued.method_10550("schema")!=1||!issued.method_10573("realm",3)||issued.method_10550("realm")!=realm)return false;
  return n.method_10558("id").equals(List.of("minecraft:wooden_axe","minecraft:shears","minecraft:wooden_pickaxe").get(realm-1))&&c.method_10573("minecraft:custom_model_data",3)&&c.method_10550("minecraft:custom_model_data")==List.of(423210,423230,423232).get(realm-1)&&d.method_10573("tool",1)&&d.method_10550("tool")==1&&(realm==1||d.method_10573("realm",3)&&d.method_10550("realm")==realm&&d.method_10573("tier",3)&&d.method_10550("tier")==1);
 }
 static int grade(class_1799 stack,class_7225.class_7874 r,int realm,String sha){
  var n=unit(stack,r);if(n==null||!Objects.equals(sha,unitSha(n))||realm==1&&stack.method_7947()!=1)return -1;for(int g=realm==1?0:1;g<=(realm==1?0:3);g++)if(partText(realm,g).equals(n.toString()))return g;return -1;
 }
 static String invSha(class_1799[] a,class_7225.class_7874 r){if(a==null||a.length!=41)return null;var rows=new ArrayList<Object>();for(int i=0;i<41;i++){var n=unit(a[i],r);rows.add(n==null?List.of(i,"empty"):List.of(i,unitSha(n),a[i].method_7947()));}return sha(FiftyRegionalAdmission.canonical(List.of("ORIGINS-CORRECTED-STARTER-NATIVE-INVENTORY-V1",rows)));}
 static class_1799[] inventory(class_3222 a){var x=new class_1799[41];for(int i=0;i<41;i++)x[i]=a.method_31548().method_5438(i).method_7972();return x;}
 static class_1799[] debit(class_1799[] before){var x=before.clone();x[40]=x[40].method_7947()==1?class_1799.field_8037:x[40].method_46651(x[40].method_7947()-1);return x;}
 private static AttachmentType<Mark> registered;
 public static synchronized AttachmentType<Mark> registerWoodland(boolean requested,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code){if(!requested||permit==null||code==null||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedStarterServiceWriter.class)||registered!=null)return null;registered=AttachmentRegistry.<Mark>create(class_2960.method_60654(ID),b->b.persistent(CODEC).copyOnDeath());return descriptor(registered)?registered:null;}
 static boolean descriptor(AttachmentType<Mark> t){return t!=null&&ID.equals(t.identifier().toString())&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CODEC;}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedNativeOwnerFence fence;private final Host host;private final AttachmentType<Mark> type;private final AttachmentType<CorrectedOriginMarker> origin;private final Method save;private final Field connection;private final java.util.function.BooleanSupplier nativeRegistryCurrent;
 private CorrectedStarterServiceWriter(MinecraftServer s,class_3218 w,CorrectedOriginScope sc,CorrectedNativeOwnerFence f,Host h,AttachmentType<Mark> type,AttachmentType<CorrectedOriginMarker> origin,Method save,Field conn,java.util.function.BooleanSupplier registry){server=s;world=w;scope=sc;fence=f;host=h;this.type=type;this.origin=origin;this.save=save;connection=conn;nativeRegistryCurrent=registry;}
 public static CorrectedStarterServiceWriter candidate(boolean requested,MinecraftServer s,class_3218 w,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43RuntimeCodeWitness.Witness code,Full43NativeInventory.Witness files,CorrectedNativeOwnerFence fence,Host host,AttachmentType<Mark> type,AttachmentType<CorrectedOriginMarker> origin)throws Exception{
  if(!requested||permit==null||code==null||files==null||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedStarterServiceWriter.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null||host==null||!descriptor(type)||!CorrectedOriginNativeSave.descriptor(origin))return null;var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!CorrectedOriginNativeObserver.fenceMatches(s,sc,fence)||!FiftyRegionalAdmission.runtime(s,w)||!Full43NativeInventory.dormantCore(s))return null;
  var m=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);var c=class_8609.class.getDeclaredField("field_45013");return m.getReturnType()==Void.TYPE&&m.trySetAccessible()&&c.trySetAccessible()?new CorrectedStarterServiceWriter(s,w,sc,fence,host,type,origin,m,c,()->Full43NativeInventory.currentWoodlandRuntimeReadOnly(s,w,files,permit)&&code.matches(permit)):null;
 }
 private boolean actor(class_3222 a){try{return a!=null&&a.field_13987!=null&&FiftyRegionalAdmission.runtime(server,world)&&nativeRegistryCurrent.getAsBoolean()&&host.noLegacyPaid(world,a)&&CorrectedOriginNativeObserver.fenceMatches(server,scope,fence)&&host.currentCorrectedRuntime(world,a,scope,world.method_8510())&&FiftyRegionalAdmission.actor(server,world,a,a.method_45163(),(class_2535)connection.get(a.field_13987));}catch(Exception e){return false;}}
 private static int score(class_3218 w,class_3222 a,String name){var o=w.method_8428().method_1170(name);if(o==null)return Integer.MIN_VALUE;var x=w.method_8428().method_55430(a,o);return x==null?Integer.MIN_VALUE:x.method_55397();}
 private static final String[] WEAR={"owze_dur","owrh_uses2","owrh_uses3"};
 private static boolean home(class_3218 w,class_3222 p,int realm){int[][] c={{-1176,116,-502},{672,79,290},{-896,104,673}};var v=c[realm-1];return w.method_8398().method_12123(v[0]>>4,v[2]>>4)&&Math.hypot(p.method_23317()-v[0]-.5,p.method_23321()-v[2]-.5)<=.9&&Math.abs(p.method_23318()-v[1])<=.12&&List.of("minecraft:polished_andesite","minecraft:andesite","minecraft:polished_tuff").get(realm-1).equals(class_7923.field_41175.method_10221(w.method_8320(new class_2338(v[0],v[1]-1,v[2])).method_26204()).toString())&&w.method_8320(new class_2338(v[0],v[1],v[2])).method_26215()&&w.method_8320(new class_2338(v[0],v[1]+1,v[2])).method_26215();}
 private boolean scores(class_3222 a,Mark m,boolean after){return score(world,a,"owz_realm")==m.realm&&score(world,a,"owpa_home")==m.realm&&score(world,a,"owzp_class")==m.role&&score(world,a,"owzp_xp")== (after?3:2)&&score(world,a,"owzp_lv")== (after?3:2)&&score(world,a,"owzp_pt")==m.pointsBefore+(after?1:0)&&score(world,a,"owxw_r"+m.realm)== (after?4:3)&&score(world,a,"owxw_xp_step")== (after?3:2)&&score(world,a,WEAR[m.realm-1])==(after?m.wearAfter:m.wearBefore)&&score(world,a,"owz_entry_safe")==0&&List.of(score(world,a,"owzp_t2"),score(world,a,"owzp_t4"),score(world,a,"owzp_t7"),score(world,a,"owzp_t10")).equals(m.talents);}
 public Mark preview(class_3222 a,CorrectedOriginNativeSave.DurableProof prior,UUID nonce){return previewAt(a,prior,nonce,world.method_8510());}
 private Mark previewAt(class_3222 a,CorrectedOriginNativeSave.DurableProof prior,UUID nonce,long planned){
  try{if(!actor(a)||prior==null||nonce==null)return null;long t=world.method_8510();if(planned<t||planned-t>40)return null;var m=prior.marker();var target=(AttachmentTarget)a;if(!m.scope().equals(scope)||!m.owner().equals(a.method_5667())||!m.phase().equals("FIELD")||!m.equals(target.getAttached(origin))||target.getAttached(type)!=null||!host.independentlySettledField(world,a,prior,t)||!home(world,a,m.realm()))return null;
   var c=host.exactCustody(world,a,prior);if(c==null||!c.valid()||!c.owner.equals(m.owner())||c.realm!=m.realm())return null;var reg=world.method_30349();var inv=inventory(a);int selected=a.method_31548().field_7545;if(selected<0||selected>8||!tool(inv[selected],reg,c))return null;int g=grade(inv[40],reg,m.realm(),c.partSha);if(g<0)return null;
   var mark=new Mark(scope,m.owner(),a.method_45163().comp_1085(),nonce,m.digest(),m.realm(),m.role(),g,selected,c.serial,c.toolSha,c.toolIssueSha,c.wear,c.wear+restore(c.realm,g),c.partSha,c.partIssueSha,invSha(inv,reg),invSha(debit(inv),reg),m.points(),m.talents(),planned);
   return mark.valid()&&scores(a,mark,false)&&c.equals(host.exactCustody(world,a,prior))?mark:null;
  }catch(Exception|LinkageError e){return null;}
 }
 public static final class Preview{private final Mark marker;private final byte[] raw,tag;private final long observed;private Preview(Mark m,byte[] raw,byte[] tag,long observed){marker=m;this.raw=raw.clone();this.tag=tag.clone();this.observed=observed;}public long observed(){return observed;}public Mark marker(){return marker;}public byte[] payload(){return raw.clone();}public byte[] seal(){return tag.clone();}}
 public Preview previewSigned(class_3222 actor,CorrectedOriginNativeSave.DurableProof prior,UUID nonce,SecretKey nativeKey)throws GeneralSecurityException{
  var m=preview(actor,prior,nonce);if(m==null)return null;byte[] raw=FiftyRegionalAdmission.canonical(List.of(PREFLIGHT,m.fields()));return new Preview(m,raw,ModeCaptureSpawnProof.mac(nativeKey,raw),m.tick());
 }
 public Preview previewPlanned(class_3222 actor,CorrectedOriginNativeSave.DurableProof prior,UUID nonce,long due,SecretKey nativeKey)throws GeneralSecurityException{
  long observed=world.method_8510();if(due<=observed||due-observed>40)return null;var m=previewAt(actor,prior,nonce,due);if(m==null||world.method_8510()!=observed)return null;byte[] raw=FiftyRegionalAdmission.canonical(List.of(PLANNED,Map.of("marker",m.fields(),"observed",observed)));return new Preview(m,raw,ModeCaptureSpawnProof.mac(nativeKey,raw),observed);
 }
 public static final class Ticket{private final Mark mark;private final CorrectedNativeOwnerFence.WriteToken token;private final Path dir;private final class_7225.class_7874 reg;private final class_1799[] after;private final Thread game;private final CorrectedOriginMarker prior;private Ticket(Mark m,CorrectedNativeOwnerFence.WriteToken t,Path d,class_7225.class_7874 r,class_1799[] a,CorrectedOriginMarker p){mark=m;token=t;dir=d;reg=r;after=a;prior=p;game=Thread.currentThread();}public Mark mark(){return mark;}public CorrectedNativeOwnerFence.WriteToken token(){return token;}}
 public Ticket begin(class_3222 a,CorrectedOriginNativeSave.DurableProof prior,Mark mark)throws Exception{
  if(mark==null||!mark.equals(preview(a,prior,mark.nonce)))return null;var token=fence.claim(a,"FIELD_USE",mark.nonce,mark.digest());if(token==null)return null;
  try{var plan=token.plan();if(!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!mark.owner.equals(plan.owner())||!mark.session.equals(plan.session())||mark.tick!=world.method_8510()||!fence.stillFrozen(token)||!mark.equals(preview(a,prior,mark.nonce)))throw new IllegalStateException("corrected paid starter lease/custody drift");
   var inventory=inventory(a);var after=debit(inventory);var target=(AttachmentTarget)a;var board=world.method_8428();var objectives=new LinkedHashMap<class_266,Integer>();for(var e:Map.of("owzp_xp",3,"owzp_lv",3,"owzp_pt",mark.pointsBefore+1,"owxw_r"+mark.realm,4,"owxw_xp_step",3,WEAR[mark.realm-1],mark.wearAfter).entrySet()){var o=board.method_1170(e.getKey());if(o==null)throw new IllegalStateException("score objective missing");objectives.put(o,e.getValue());}
   a.method_31548().method_5447(40,after[40]);a.method_31548().method_5431();target.setAttached(type,mark);for(var e:objectives.entrySet())board.method_1180(a,e.getKey()).method_55410(e.getValue());
   if(!scores(a,mark,true)||!mark.equals(target.getAttached(type))||!mark.afterInv.equals(invSha(inventory(a),world.method_30349()))||!fence.stillFrozen(token))throw new IllegalStateException("corrected paid native mutation uncertain");
   var ticket=new Ticket(mark,token,server.method_27050(class_5218.field_24182).toAbsolutePath().normalize(),world.method_30349(),after,prior.marker());save.invoke(server.method_3760(),a);return ticket;
  }catch(Exception|LinkageError e){fence.quarantine(token);throw e;}
 }
 static Mark extract(class_2487 root,AttachmentType<Mark> type,class_7225.class_7874 reg){try{var holder=root.method_10562("fabric:attachments");if(!holder.method_10573(ID,8)||holder.method_10545("origins:final_native_starter_service_v1"))return null;var only=new class_2487();only.method_10566(ID,holder.method_10580(ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",only);var map=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);return map!=null&&map.get(type) instanceof Mark m&&m.valid()?m:null;}catch(Exception|LinkageError e){return null;}}
 public static final class Proof{private final Ticket source;private final Mark mark;private final CorrectedOriginMarker prior;private final String file;private Proof(Ticket t,String file){source=t;mark=t.mark;prior=t.prior;this.file=file;}private Proof(Mark mark,CorrectedOriginMarker prior,String file){source=null;this.mark=mark;this.prior=prior;this.file=file;}public Mark marker(){return mark;}public String nativeFileSha(){return file;}public Map<String,Object> fields(){var m=mark;return Map.ofEntries(Map.entry("scope",m.scope.fields()),Map.entry("actor",FiftyRegionalAdmission.hex(m.owner)),Map.entry("session",FiftyRegionalAdmission.hex(m.session)),Map.entry("nonce",FiftyRegionalAdmission.hex(m.nonce)),Map.entry("priorRevision",4),Map.entry("priorDigest",m.prior),Map.entry("receiptSha",m.digest()),Map.entry("nativeFileSha",file),Map.entry("inventoryBeforeSha",m.beforeInv),Map.entry("inventoryAfterSha",m.afterInv),Map.entry("realm",List.of("articuno","zapdos","moltres").get(m.realm-1)),Map.entry("role",m.role),Map.entry("xpBefore",2),Map.entry("xpAfter",3),Map.entry("levelBefore",2),Map.entry("levelAfter",3),Map.entry("routeBefore",3),Map.entry("routeAfter",4),Map.entry("pointsBefore",m.pointsBefore),Map.entry("pointsAfter",m.pointsBefore+1),Map.entry("talents",m.talents),Map.entry("savedTick",m.tick));}public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(DOMAIN,fields()));}public byte[] seal(SecretKey key)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(key,payload());}
  public byte[] custodyPayload(){return FiftyRegionalAdmission.canonical(List.of(CUSTODY,Map.of("marker",mark.fields(),"markerSha",mark.digest(),"nativeFileSha",file,"summarySha",sha(payload()))));}
  public byte[] custodySeal(SecretKey independentNativeKey)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(independentNativeKey,custodyPayload());}
  public boolean from(Ticket ticket){return ticket!=null&&source==ticket;}
 }
 /** Opaque readback only after independently committed acquisition/part/wear
  * and exact shared FIELD_USE SETTLED. No second debit or new score authority. */
 public CorrectedPaidStarterProof currentPaid(class_3222 actor,Proof proof,SecretKey paidKey)throws GeneralSecurityException{
  if(!actor(actor)||proof==null||!ModeCaptureSpawnProof.key(paidKey)||fence.frozen(actor.method_5667()))return null;var m=proof.marker();var a=(AttachmentTarget)actor;long t=world.method_8510();
  if(!scope.equals(m.scope)||!m.owner.equals(actor.method_5667())||!m.session.equals(actor.method_45163().comp_1085())||!m.equals(a.getAttached(type))||!proof.prior.equals(a.getAttached(origin))||!home(world,actor,m.realm)||!scores(actor,m,true)||!m.afterInv.equals(invSha(inventory(actor),world.method_30349()))||!host.independentlySettledService(world,actor,proof,t)||!host.independentlySettledService(world,actor,proof,t))return null;
  return CorrectedPaidStarterProof.verify(scope,proof.payload(),proof.seal(paidKey),paidKey,t);
 }
 /** Restart read-only rehydration of actual loaded paid marker; original
  * file witness remains historical. Both native signatures + independent
  * acquisition/common settled ledger required; no new debit or score write. */
 public Proof recoverPaid(class_3222 actor,CorrectedOriginNativeSave.DurableProof field,byte[] custodyRaw,byte[] custodyTag,byte[] summaryRaw,byte[] summaryTag,SecretKey custodyKey,SecretKey paidKey){
  try{
   if(!actor(actor)||field==null||fence.frozen(actor.method_5667())||!ModeCaptureSpawnProof.distinct(custodyKey,paidKey)||!ModeCaptureSpawnProof.authentic(custodyKey,custodyRaw,custodyTag)||!ModeCaptureSpawnProof.authentic(paidKey,summaryRaw,summaryTag))return null;var a=(AttachmentTarget)actor;var m=a.getAttached(type);var f=field.marker();long t=world.method_8510();
   if(m==null||!m.valid()||!scope.equals(m.scope)||!m.owner.equals(actor.method_5667())||!f.scope().equals(scope)||!f.phase().equals("FIELD")||!f.digest().equals(m.prior)||!f.equals(a.getAttached(origin))||!host.independentlySettledField(world,actor,field,t)||!m.afterInv.equals(invSha(inventory(actor),world.method_30349())))return null;
   var body=JsonParser.parseString(new String(summaryRaw,StandardCharsets.US_ASCII)).getAsJsonArray();if(body.size()!=2||!DOMAIN.equals(body.get(0).getAsString()))return null;String file=ModeV2DeploymentPermit.str(body.get(1).getAsJsonObject(),"nativeFileSha");if(!FiftyRegionalAdmission.digest(file))return null;
   var proof=new Proof(m,f,file);return Arrays.equals(proof.payload(),summaryRaw)&&Arrays.equals(proof.custodyPayload(),custodyRaw)&&host.independentlySettledService(world,actor,proof,t)&&host.independentlySettledService(world,actor,proof,t)?proof:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 public static final class ResumeProof{
  private final CorrectedStarterServiceWriter issuer;private final Proof source;private final class_3222 actor;private final class_7822 session;private final long observed;
  private ResumeProof(CorrectedStarterServiceWriter i,Proof source,class_3222 actor,class_7822 session,long t){issuer=i;this.source=source;this.actor=actor;this.session=session;observed=t;}
  public UUID currentSession(){return session.comp_1085();}public UUID owner(){return source.marker().owner;}public String priorDigest(){return source.marker().prior;}public String receiptSha(){return source.marker().digest();}public int role(){return source.marker().role;}public int realm(){return source.marker().realm;}public int pointsAfter(){return source.marker().pointsBefore+1;}public List<Integer> talents(){return source.marker().talents;}public long observed(){return observed;}public CorrectedOriginScope scope(){return source.marker().scope;}
  public boolean current(MinecraftServer server,class_3218 world,class_3222 actor){return issuer.server==server&&issuer.world==world&&this.actor==actor&&actor.method_45163()==session&&world.method_8510()==observed&&issuer.resumeCurrent(actor,source);}
  public byte[] payload(){var m=source.marker();return FiftyRegionalAdmission.canonical(List.of(RESUME,Map.ofEntries(Map.entry("scope",m.scope.fields()),Map.entry("actor",FiftyRegionalAdmission.hex(m.owner)),Map.entry("sourceSession",FiftyRegionalAdmission.hex(m.session)),Map.entry("currentSession",FiftyRegionalAdmission.hex(currentSession())),Map.entry("sourceReceiptSha",m.digest()),Map.entry("nativeFileSha",source.file),Map.entry("priorDigest",m.prior),Map.entry("savedTick",m.tick),Map.entry("observed",observed))));}
  public byte[] seal(SecretKey independentResumeKey)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(independentResumeKey,payload());}
  boolean restoreMirror(class_3222 actor,CorrectedNativeOwnerFence.WriteToken token,CorrectedOriginMarker after){return issuer.restoreMirror(actor,this,token,after);}
 }
 private static boolean either(int actual,int before,int after){return actual==before||actual==after;}
 private boolean projectionSafe(class_3222 a,Mark m){
  return score(world,a,"owz_realm")==m.realm&&score(world,a,"owpa_home")==m.realm&&score(world,a,"owzp_class")==m.role&&score(world,a,"owz_entry_safe")==0&&List.of(score(world,a,"owzp_t2"),score(world,a,"owzp_t4"),score(world,a,"owzp_t7"),score(world,a,"owzp_t10")).equals(m.talents)&&either(score(world,a,"owzp_xp"),2,3)&&either(score(world,a,"owzp_lv"),2,3)&&either(score(world,a,"owzp_pt"),m.pointsBefore,m.pointsBefore+1)&&either(score(world,a,"owxw_r"+m.realm),3,4)&&either(score(world,a,"owxw_xp_step"),2,3)&&either(score(world,a,WEAR[m.realm-1]),m.wearBefore,m.wearAfter);
 }
 private boolean restoreMirror(class_3222 actor,ResumeProof proof,CorrectedNativeOwnerFence.WriteToken token,CorrectedOriginMarker after){
  if(actor==null||proof==null||proof.issuer!=this||proof.actor!=actor||actor.method_45163()!=proof.session||token==null||after==null||!actor(actor)||!fence.stillFrozen(token))return false;
  var p=token.plan();var source=proof.source;var m=source.marker();long t=world.method_8510();var target=(AttachmentTarget)actor;
  if(!scope.equals(after.scope())||!after.phase().equals("PAID")||!after.owner().equals(m.owner)||!after.session().equals(proof.currentSession())||!after.previous().equals(m.prior)||!after.proof().equals(m.digest())||after.savedTick()!=proof.observed||!p.intent().equals(after.digest())||!"ORIGIN".equals(p.lane())||!p.owner().equals(after.owner())||!p.session().equals(after.session())||!m.equals(target.getAttached(type))||!source.prior.equals(target.getAttached(origin))||!home(world,actor,m.realm)||!projectionSafe(actor,m)||!m.afterInv.equals(invSha(inventory(actor),world.method_30349()))||!host.independentlySettledService(world,actor,source,t)||!host.independentlySettledService(world,actor,source,t))return false;
  var board=world.method_8428();var writes=new LinkedHashMap<class_266,Integer>();for(var e:Map.of("owzp_xp",3,"owzp_lv",3,"owzp_pt",m.pointsBefore+1,"owxw_r"+m.realm,4,"owxw_xp_step",3,WEAR[m.realm-1],m.wearAfter).entrySet()){var obj=board.method_1170(e.getKey());if(obj==null)return false;writes.put(obj,e.getValue());}
  if(!fence.stillFrozen(token)||!projectionSafe(actor,m))return false;for(var e:writes.entrySet())board.method_1180(actor,e.getKey()).method_55410(e.getValue());return scores(actor,m,true)&&m.afterInv.equals(invSha(inventory(actor),world.method_30349()))&&fence.stillFrozen(token);
 }
 private boolean resumeCurrent(class_3222 actor,Proof proof){
  if(!actor(actor)||proof==null||fence.frozen(actor.method_5667()))return false;var m=proof.marker();var a=(AttachmentTarget)actor;long t=world.method_8510();
  return scope.equals(m.scope)&&m.owner.equals(actor.method_5667())&&!m.session.equals(actor.method_45163().comp_1085())&&m.equals(a.getAttached(type))&&proof.prior.equals(a.getAttached(origin))&&home(world,actor,m.realm)&&projectionSafe(actor,m)&&m.afterInv.equals(invSha(inventory(actor),world.method_30349()))&&host.independentlySettledService(world,actor,proof,t)&&host.independentlySettledService(world,actor,proof,t);
 }
 public ResumeProof resume(class_3222 actor,Proof source){return resumeCurrent(actor,source)?new ResumeProof(this,source,actor,actor.method_45163(),world.method_8510()):null;}
 public boolean currentPaidExact(class_3222 actor,Proof nativeProof,CorrectedPaidStarterProof exact,SecretKey key){try{var current=currentPaid(actor,nativeProof,key);return current!=null&&current.same(exact);}catch(Exception|LinkageError denied){return false;}}
 public Proof verifyOffThread(Ticket t)throws Exception{
  if(t==null||Thread.currentThread()==t.game||!fence.stillFrozen(t.token)||!t.dir.equals(t.dir.toRealPath())||!t.dir.getFileName().toString().equals("playerdata"))return null;Path p=t.dir.resolve(t.mark.owner+".dat");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.equals(p.toRealPath())||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return null;
  var before=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>MAX)return null;byte[] raw;
  try(var ch=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);if(ch.size()!=before.size())return null;var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;raw=b.array();}try(var dir=FileChannel.open(t.dir,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){dir.force(true);}
  var after=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(p)))return null;
  var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(MAX));if(root.method_10550("DataVersion")!=3955||!root.method_25928("UUID")||!t.mark.owner.equals(root.method_25926("UUID"))||root.method_10550("SelectedItemSlot")!=t.mark.selected||!t.mark.equals(extract(root,type,t.reg))||!t.prior.equals(CorrectedOriginNativeSave.extract(root,origin,t.reg)))return null;
  var actual=new class_1799[41];Arrays.fill(actual,class_1799.field_8037);var seen=new boolean[41];if(!(root.method_10580("Inventory") instanceof class_2499 list)||list.size()>41)return null;for(var v:list){if(!(v instanceof class_2487 n)||!n.method_10573("Slot",1))return null;int i=Byte.toUnsignedInt(n.method_10571("Slot"));i=i<36?i:i>=100&&i<=103?i-64:i==150?40:-1;if(i<0||seen[i])return null;seen[i]=true;actual[i]=class_1799.field_24671.parse(t.reg.method_57093(class_2509.field_11560),n).getOrThrow();if(actual[i].method_7960())return null;}
  return CorrectedOriginNativeObserver.sameInventory(t.after,actual)&&t.mark.afterInv.equals(invSha(actual,t.reg))&&fence.stillFrozen(t.token)?new Proof(t,sha(raw)):null;
 }
}
