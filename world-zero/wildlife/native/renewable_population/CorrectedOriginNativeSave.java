package origins.nativeproof;
import java.io.*;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.*;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.fabric.api.attachment.v1.AttachmentTarget;
import net.fabricmc.fabric.api.attachment.v1.AttachmentType;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Actual corrected one-use shared owner lease -> same-player native
 * persistent marker and stock playerdata save -> off-thread fsynced actual
 * player file proof. No score-only or historical attachment fallback. */
public final class CorrectedOriginNativeSave{
 public static final String DURABLE="ORIGINS-STAGE33-CORRECTED-DURABLE-ORIGIN-V1",CURRENT="ORIGINS-STAGE33-CORRECTED-CURRENT-CHARACTER-V1",FRESH="ORIGINS-STAGE33-CORRECTED-FRESH-FIRST-SERVICE-V1",NO_EFFECT="ORIGINS-STAGE33-CORRECTED-ORIGIN-NO-EFFECT-V1";
 static final int MAX=8*1024*1024;private static final String OLD="origins:fifty_origin_profile",EARNED="origins:fifty_hunt_xp_profile";
 public interface Host{
   /** Must be actual independently durable STARTED ORIGIN plan nonce; the
    * concrete corrected shared fence still independently claims it once. */
   default UUID startedNonce(class_3218 w,class_3222 actor,CorrectedOriginNativeObserver.Observation exact){return null;}
   default boolean noLegacyOrEarned(class_3218 w,class_3222 actor){return false;}
   default boolean exactCurrentDurable(class_3218 w,class_3222 actor,DurableProof proof,long tick){return false;}
 }
 public static final class Ticket{
   private final CorrectedOriginMarker marker;private final Path dir;private final class_7225.class_7874 registry;private final Thread game;private final class_2487 inventory;private final CorrectedNativeOwnerFence.WriteToken token;private final long writeTick;
   private Ticket(CorrectedOriginMarker m,Path d,class_7225.class_7874 r,class_2487 inv,CorrectedNativeOwnerFence.WriteToken token,long tick){marker=m;dir=d;registry=r;game=Thread.currentThread();inventory=inv.method_10553();this.token=token;writeTick=tick;}
   public CorrectedOriginMarker marker(){return marker;}public CorrectedNativeOwnerFence.WriteToken writeToken(){return token;}public long writeTick(){return writeTick;}
 }
 public static final class DurableProof{
   private final CorrectedOriginMarker marker;private final String fileSha;private final class_2487 originWitness;private final long writeTick;private final Ticket source;
   private DurableProof(CorrectedOriginMarker m,String file,class_2487 o,long t,Ticket source){marker=m;fileSha=file;originWitness=o.method_10553();writeTick=t;this.source=source;}
   boolean from(Ticket ticket){return source==ticket;}
   public class_2487 originWitness(){return originWitness.method_10553();}public CorrectedOriginMarker marker(){return marker;}public String fileSha(){return fileSha;}public long writeTick(){return writeTick;}
   public Map<String,Object> profileFields(){return Map.of("marker",marker.wire(),"nativeProfileSha",marker.digest(),"nativeFileSha",fileSha,"actualWriteTick",writeTick,"originAttachment",CorrectedOriginMarker.ID);}
   public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(DURABLE,profileFields()));}
   public byte[] seal(SecretKey key)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(key,payload());}
 }
 public static final class CurrentProof{
   private final Map<String,Object> fields;private CurrentProof(Map<String,Object> f){fields=Map.copyOf(f);}
   public Map<String,Object> fields(){return fields;}public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(CURRENT,fields));}
   public byte[] seal(SecretKey key)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(key,payload());}
 }
 public static final class FreshFirstServiceProof{
   private final Map<String,Object> fields;private final String sha;
   private FreshFirstServiceProof(Map<String,Object> f)throws GeneralSecurityException{fields=Map.copyOf(f);sha=ModeCaptureSpawnProof.serial(payload());}
   public Map<String,Object> fields(){return fields;}public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(FRESH,fields));}
   public String proofSha(){return sha;}public byte[] seal(SecretKey key)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(key,payload());}
 }
 private final Host host;private final AttachmentType<CorrectedOriginMarker> type;private final Method save;private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedNativeOwnerFence fence;
 private CorrectedOriginNativeSave(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence,Host h,AttachmentType<CorrectedOriginMarker> t,Method method){server=s;world=w;this.scope=scope;this.fence=fence;host=h;type=t;save=method;}
 public static boolean descriptor(AttachmentType<CorrectedOriginMarker> t){return t!=null&&t.identifier().toString().equals(CorrectedOriginMarker.ID)&&t.isPersistent()&&!t.isSynced()&&t.copyOnDeath()&&t.persistenceCodec()==CorrectedOriginMarker.CODEC;}
 /** Later explicit approved module bootstrap only. No default registration. */
 public static synchronized AttachmentType<CorrectedOriginMarker> registerWoodlandType(boolean requested,Woodland43NativeDeploymentPrerequisite.Permit p,Full43RuntimeCodeWitness.Witness code){
   if(!requested||code==null||!code.matches(p)||!code.matchesActualClassOrigin(CorrectedOriginNativeSave.class))return null;return register();
 }
 private static AttachmentType<CorrectedOriginMarker> registered;
 private static AttachmentType<CorrectedOriginMarker> register(){
   if(registered!=null)return null;registered=AttachmentRegistry.<CorrectedOriginMarker>create(class_2960.method_60654(CorrectedOriginMarker.ID),builder->builder.persistent(CorrectedOriginMarker.CODEC).copyOnDeath());
   if(!descriptor(registered))throw new IllegalStateException("wrong corrected attachment descriptor");return registered;
 }
 public static CorrectedOriginNativeSave candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedNativeOwnerFence fence,Host host,AttachmentType<CorrectedOriginMarker> t)throws ReflectiveOperationException{
   if(!requested)return null;if(s==null||w==null||scope==null||!scope.exact()||host==null||!descriptor(t)||!FiftyRegionalAdmission.runtime(s,w)||!CorrectedOriginNativeObserver.fenceMatches(s,scope,fence))return null;
   var method=class_3324.class.getDeclaredMethod("method_14577",class_3222.class);if(method.getReturnType()!=Void.TYPE||!method.trySetAccessible())throw new IllegalStateException("native save ABI changed");
   return new CorrectedOriginNativeSave(s,w,scope,fence,host,t,method);
 }
 private boolean current(){return FiftyRegionalAdmission.runtime(server,world)&&CorrectedOriginNativeObserver.fenceMatches(server,scope,fence)&&Full43NativeInventory.dormantCore(server);}
 private static class_1799[] liveInventory(class_3222 p){var a=new class_1799[41];for(int i=0;i<41;i++)a[i]=p.method_31548().method_5438(i).method_7972();return a;}
 private static class_2487 inventoryNbt(class_3222 a){var n=new class_2487();n.method_10566("Inventory",a.method_31548().method_7384(new class_2499()));n.method_10569("SelectedItemSlot",a.method_31548().field_7545);return n;}
 private static boolean safe(Path p)throws Exception{return p!=null&&p.isAbsolute()&&p.equals(p.normalize())&&p.getFileName().toString().equals("playerdata")&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS);}
 public Ticket beginNativeSave(class_3218 w,class_3222 actor,CorrectedOriginNativeObserver.Observation o)throws Exception{
   if(w!=world||actor==null||o==null||o.actor()!=actor||o.session()!=actor.method_45163()||!o.after().follows(o.before())||!o.after().scope().equals(scope)||!o.after().owner().equals(actor.method_5667())||!current()||!host.noLegacyOrEarned(w,actor))return null;
   if(!CorrectedOriginNativeObserver.sameInventory(o.inventory(),liveInventory(actor))||o.selected()!=actor.method_31548().field_7545)return null;
   var target=(AttachmentTarget)actor;if(!Objects.equals(target.getAttached(type),o.before()))return null;
   UUID nonce=host.startedNonce(w,actor,o);if(nonce==null)return null;
   var token=fence.claim(actor,"ORIGIN",nonce,o.intentSha());if(token==null)return null;
   try{
     var plan=token.plan();long t=w.method_8510();
     if(!scope.deployment().equals(plan.deployment())||!scope.world().equals(plan.world())||!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!actor.method_5667().equals(plan.owner())||!o.after().session().equals(plan.session())||!o.intentSha().equals(plan.intent())||t<o.after().savedTick()||t<plan.observed()||t>plan.expires()||!fence.stillFrozen(token)||!current())throw new IllegalStateException("exact corrected owner lease drift");
     var dir=server.method_27050(class_5218.field_24182).toAbsolutePath().normalize();var inv=inventoryNbt(actor);
     if(!Objects.equals(target.getAttached(type),o.before())||!host.noLegacyOrEarned(w,actor)||!CorrectedOriginNativeObserver.sameInventory(o.inventory(),liveInventory(actor))||o.selected()!=actor.method_31548().field_7545)throw new IllegalStateException("corrected origin before state changed");
     if(o.resume()!=null&&!o.resume().restoreMirror(actor,token,o.after()))throw new IllegalStateException("corrected resumed paid mirror reconciliation refused");
     var ticket=new Ticket(o.after(),dir,w.method_30349(),inv,token,t);
     target.setAttached(type,o.after());if(!o.after().equals(target.getAttached(type))||!fence.stillFrozen(token))throw new IllegalStateException("uncertain corrected marker write");
     save.invoke(server.method_3760(),actor);return ticket;
   }catch(Exception|LinkageError failure){fence.quarantine(token);throw failure;}
 }
 public static final class NoEffectTicket{
  private final CorrectedOriginNativeObserver.NoEffect source;private final CorrectedNativeOwnerFence.WriteToken token;private final Path dir;private final class_7225.class_7874 registry;private final class_2487 inventory;private final Thread game;
  private NoEffectTicket(CorrectedOriginNativeObserver.NoEffect e,CorrectedNativeOwnerFence.WriteToken token,Path dir,class_7225.class_7874 registry,class_2487 inv){source=e;this.token=token;this.dir=dir;this.registry=registry;inventory=inv.method_10553();game=Thread.currentThread();}
  public CorrectedOriginMarker intended(){return source.intended();}public CorrectedNativeOwnerFence.WriteToken token(){return token;}
 }
 public static final class NoEffectProof{
  private final NoEffectTicket ticket;private final String file;private NoEffectProof(NoEffectTicket t,String f){ticket=t;file=f;}
  public boolean from(NoEffectTicket t){return ticket==t;}public Map<String,Object> fields(){var e=ticket.source;var m=e.intended();return Map.of("scope",m.scope().fields(),"owner",FiftyRegionalAdmission.hex(m.owner()),"session",FiftyRegionalAdmission.hex(m.session()),"intended",m.digest(),"prior",e.prior()==null?"none":e.prior().digest(),"due",m.savedTick(),"observed",e.observed(),"nativeFileSha",file,"outcome","NO_NATIVE_SCORE_DISPATCH");}
  public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(NO_EFFECT,fields()));}public byte[] seal(SecretKey key)throws GeneralSecurityException{return ModeCaptureSpawnProof.mac(key,payload());}
 }
 public NoEffectTicket beginNoEffect(class_3218 w,CorrectedOriginNativeObserver.NoEffect e,UUID nonce)throws Exception{
  if(w!=world||e==null||nonce==null||!e.current()||!current())return null;var a=e.actor();var target=(AttachmentTarget)a;if(!Objects.equals(target.getAttached(type),e.prior())||!host.noLegacyOrEarned(w,a)||!CorrectedOriginNativeObserver.sameInventory(e.inventory(),liveInventory(a))||e.selected()!=a.method_31548().field_7545)return null;
  var token=fence.claim(a,"ORIGIN",nonce,e.intended().digest());if(token==null)return null;try{
   var plan=token.plan();if(!scope.stage().equals(plan.stage())||!scope.archive().equals(plan.geometry())||!scope.packset().equals(plan.packset())||!scope.world().equals(plan.world())||!scope.deployment().equals(plan.deployment())||!e.intended().owner().equals(plan.owner())||!e.intended().session().equals(plan.session())||!fence.stillFrozen(token)||!Objects.equals(target.getAttached(type),e.prior())||!CorrectedOriginNativeObserver.sameInventory(e.inventory(),liveInventory(a))||e.selected()!=a.method_31548().field_7545)throw new IllegalStateException("no-effect exact lease drift");
   var t=new NoEffectTicket(e,token,server.method_27050(class_5218.field_24182).toAbsolutePath().normalize(),w.method_30349(),inventoryNbt(a));save.invoke(server.method_3760(),a);return t; // no attachment or score mutation
  }catch(Exception|LinkageError denied){fence.quarantine(token);throw denied;}
 }
 public NoEffectProof verifyNoEffect(NoEffectTicket t)throws Exception{
  if(t==null||Thread.currentThread()==t.game||!fence.stillFrozen(t.token)||!safe(t.dir))return null;Path p=t.dir.resolve(t.source.intended().owner()+".dat");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.equals(p.toRealPath())||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return null;
  var before=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>MAX)return null;byte[] raw;try(var ch=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);if(ch.size()!=before.size())return null;var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;raw=b.array();}try(var dir=FileChannel.open(t.dir,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){dir.force(true);}
  var after=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(p)))return null;var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(MAX));
  if(!exactNoEffectSaved(root,t.source.intended(),t.source.prior(),t.inventory,type,t.registry)||!fence.stillFrozen(t.token))return null;
  return new NoEffectProof(t,ModeCaptureSpawnProof.serial(raw));
 }
 static boolean exactNoEffectSaved(class_2487 root,CorrectedOriginMarker intended,CorrectedOriginMarker prior,class_2487 inventory,AttachmentType<CorrectedOriginMarker> type,class_7225.class_7874 registry){
  if(!exactSaved(root,intended,inventory)||!descriptor(type)||registry==null||!intended.follows(prior))return false;
  var holder=root.method_10562("fabric:attachments");if(holder.method_10545(OLD)||holder.method_10545(EARNED))return false;
  return prior==null?!holder.method_10545(CorrectedOriginMarker.ID):prior.equals(extract(root,type,registry));
 }
 static CorrectedOriginMarker extract(class_2487 root,AttachmentType<CorrectedOriginMarker> t,class_7225.class_7874 reg){
   if(root==null||!descriptor(t)||reg==null||!root.method_10573("fabric:attachments",10))return null;var holder=root.method_10562("fabric:attachments");
   if(holder.method_10545(OLD)||holder.method_10545(EARNED)||!holder.method_10573(CorrectedOriginMarker.ID,10))return null;
   var one=new class_2487();one.method_10566(CorrectedOriginMarker.ID,holder.method_10580(CorrectedOriginMarker.ID));var isolated=new class_2487();isolated.method_10566("fabric:attachments",one);
   var decoded=AttachmentSerializingImpl.deserializeAttachmentData(isolated,reg);Object value=decoded==null?null:decoded.get(t);return value instanceof CorrectedOriginMarker p&&p.valid()?p:null;
 }
 static boolean exactSaved(class_2487 root,CorrectedOriginMarker marker,class_2487 inv){
   return root!=null&&marker!=null&&inv!=null&&root.method_10573("DataVersion",3)&&root.method_10550("DataVersion")==3955&&root.method_25928("UUID")&&root.method_25926("UUID").equals(marker.owner())&&root.method_10573("Inventory",9)&&inv.method_10573("Inventory",9)&&root.method_10580("Inventory").equals(inv.method_10580("Inventory"))&&root.method_10573("SelectedItemSlot",3)&&inv.method_10573("SelectedItemSlot",3)&&root.method_10550("SelectedItemSlot")==inv.method_10550("SelectedItemSlot");
 }
 public DurableProof verifyOffThread(Ticket ticket)throws Exception{
   if(ticket==null||Thread.currentThread()==ticket.game||!fence.stillFrozen(ticket.token)||!safe(ticket.dir))return null;
   Path p=ticket.dir.resolve(ticket.marker.owner()+".dat");if(!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||!p.equals(p.toRealPath())||((Number)Files.getAttribute(p,"unix:nlink",LinkOption.NOFOLLOW_LINKS)).longValue()!=1)return null;
   var before=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>MAX)return null;
   byte[] raw;try(var ch=FileChannel.open(p,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){ch.force(true);if(ch.size()!=before.size())return null;var b=ByteBuffer.allocate((int)before.size());while(b.hasRemaining())if(ch.read(b)<0)return null;raw=b.array();}
   try(var dir=FileChannel.open(ticket.dir,StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS)){dir.force(true);}
   var after=Files.readAttributes(p,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(p)))return null;
   var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(MAX));
   if(!exactSaved(root,ticket.marker,ticket.inventory)||!ticket.marker.equals(extract(root,type,ticket.registry))||!fence.stillFrozen(ticket.token)){fence.quarantine(ticket.token);return null;}
   return new DurableProof(ticket.marker,ModeCaptureSpawnProof.serial(raw),root.method_10562("fabric:attachments").method_10562(CorrectedOriginMarker.ID),ticket.writeTick,ticket);
 }
 /** Reattach a previously signed, independently settled profile after native
  * playerdata load. Historical file SHA remains the prior write witness, not
  * a claim that current autosaved file bytes are unchanged. No new write. */
 DurableProof recoverReadOnly(class_3218 w,class_3222 a,byte[] raw,byte[] tag,SecretKey key){return recoverExact(w,a,raw,tag,key,null);}
 /** Only a separately issued opaque current earned readback permits reading
  * the original immutable PAID origin lineage. Never authorizes origin write. */
 DurableProof recoverHistoricalPaid(class_3218 w,class_3222 a,byte[] raw,byte[] tag,SecretKey key,origins.huntxp.FiftyCurrentHuntProfileProof earned){return earned==null?null:recoverExact(w,a,raw,tag,key,earned);}
 private DurableProof recoverExact(class_3218 w,class_3222 a,byte[] raw,byte[] tag,SecretKey key,origins.huntxp.FiftyCurrentHuntProfileProof earned){
  if(w!=world||a==null||raw==null||raw.length>8192||!current()||fence.frozen(a.method_5667())||earned==null&&!host.noLegacyOrEarned(w,a))return null;
  try{
   if(!ModeCaptureSpawnProof.authentic(key,raw,tag)||a.field_13987==null)return null;
   var m=((AttachmentTarget)a).getAttached(type);if(m==null||!m.valid()||!m.scope().equals(scope)||!m.owner().equals(a.method_5667()))return null;
   var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;var session=a.method_45163();var channel=(class_2535)f.get(a.field_13987);if(!FiftyRegionalAdmission.actorIdentity(server,w,a,session,channel))return null;
   if(earned!=null){var e=earned.fields();if(!"PAID".equals(m.phase())||!scope.fields().equals(e.get("scope"))||!FiftyRegionalAdmission.hex(m.owner()).equals(e.get("actor"))||!FiftyRegionalAdmission.hex(session.comp_1085()).equals(e.get("session"))||!List.of("Articuno","Zapdos","Moltres").get(m.realm()-1).equals(e.get("realm"))||!Objects.equals(m.role(),e.get("role"))||!(e.get("observed") instanceof Long observed)||observed!=w.method_8510()||!(e.get("characterLevel") instanceof Integer level)||level<3||level>10||!(e.get("xp") instanceof Integer xp)||xp<3||!(e.get("nativeProfileSha") instanceof String sha)||!FiftyRegionalAdmission.digest(sha))return null;}
   var arr=com.google.gson.JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();if(arr.size()!=2||!DURABLE.equals(arr.get(0).getAsString()))return null;
   var values=arr.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(values,Set.of("marker","nativeProfileSha","nativeFileSha","actualWriteTick","originAttachment"));String file=ModeV2DeploymentPermit.str(values,"nativeFileSha");long tick=ModeV2DeploymentPermit.num(values,"actualWriteTick");if(!FiftyRegionalAdmission.digest(file)||tick<m.savedTick()||tick>w.method_8510())return null;
   var encoded=CorrectedOriginMarker.CODEC.encodeStart(w.method_30349().method_57093(class_2509.field_11560),m).getOrThrow();if(!(encoded instanceof class_2487 witness))return null;
   var proof=new DurableProof(m,file,witness,tick,null);
   return Arrays.equals(raw,proof.payload())&&m.equals(((AttachmentTarget)a).getAttached(type))&&FiftyRegionalAdmission.actorIdentity(server,w,a,session,channel)&&!fence.frozen(a.method_5667())?proof:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 /** Independent historical role6 CLASS receipt, only while exact current
  * actual pre-earned profile is retained. Full intermediate lineage is joined
  * by independently authenticated worker frame; no permission to mutate. */
 DurableProof recoverGuardianClass(class_3218 w,class_3222 a,DurableProof currentProof,byte[] raw,byte[] tag,SecretKey key){
  if(w!=world||a==null||currentProof==null||currentRead(w,a,currentProof)==null||currentProof.marker().role()!=6||raw==null||raw.length>8192)return null;
  try{
   if(!ModeCaptureSpawnProof.authentic(key,raw,tag))return null;var arr=com.google.gson.JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonArray();if(arr.size()!=2||!DURABLE.equals(arr.get(0).getAsString()))return null;var v=arr.get(1).getAsJsonObject();ModeV2DeploymentPermit.exact(v,Set.of("marker","nativeProfileSha","nativeFileSha","actualWriteTick","originAttachment"));var x=v.getAsJsonObject("marker");ModeV2DeploymentPermit.exact(x,Set.of("scope","owner","session","phase","realm","role","xp","level","points","talents","revision","savedTick","previous","proof"));var sc=x.getAsJsonObject("scope");ModeV2DeploymentPermit.exact(sc,scope.fields().keySet());for(var e:scope.fields().entrySet())if(!e.getValue().equals(ModeV2DeploymentPermit.str(sc,e.getKey())))return null;
   var talents=new ArrayList<Integer>();for(var e:x.getAsJsonArray("talents")){if(!e.isJsonPrimitive()||!e.getAsJsonPrimitive().isNumber()||!e.toString().matches("[0-2]"))return null;talents.add(e.getAsInt());}
   var m=new CorrectedOriginMarker(ModeV2DeploymentPermit.uid(x,"owner"),ModeV2DeploymentPermit.uid(x,"session"),scope,ModeV2DeploymentPermit.str(x,"phase"),Math.toIntExact(ModeV2DeploymentPermit.num(x,"realm")),Math.toIntExact(ModeV2DeploymentPermit.num(x,"role")),Math.toIntExact(ModeV2DeploymentPermit.num(x,"xp")),Math.toIntExact(ModeV2DeploymentPermit.num(x,"level")),Math.toIntExact(ModeV2DeploymentPermit.num(x,"points")),talents,ModeV2DeploymentPermit.num(x,"revision"),ModeV2DeploymentPermit.num(x,"savedTick"),ModeV2DeploymentPermit.str(x,"previous"),ModeV2DeploymentPermit.str(x,"proof"));
   var head=currentProof.marker();String file=ModeV2DeploymentPermit.str(v,"nativeFileSha");long saved=ModeV2DeploymentPermit.num(v,"actualWriteTick");if(!m.valid()||!"CLASS".equals(m.phase())||m.role()!=6||!m.owner().equals(head.owner())||!scope.equals(head.scope())||m.realm()!=head.realm()||m.savedTick()>head.savedTick()||m.revision()>head.revision()||!FiftyRegionalAdmission.digest(file)||saved<m.savedTick()||saved>world.method_8510()||!m.digest().equals(ModeV2DeploymentPermit.str(v,"nativeProfileSha"))||!CorrectedOriginMarker.ID.equals(ModeV2DeploymentPermit.str(v,"originAttachment")))return null;
   if("CLASS".equals(head.phase()))return Arrays.equals(raw,currentProof.payload())?currentProof:null;
   var encoded=CorrectedOriginMarker.CODEC.encodeStart(w.method_30349().method_57093(class_2509.field_11560),m).getOrThrow();if(!(encoded instanceof class_2487 witness))return null;var p=new DurableProof(m,file,witness,saved,null);
   return Arrays.equals(raw,p.payload())&&currentRead(w,a,currentProof)!=null?p:null;
  }catch(Exception|LinkageError denied){return null;}
 }
 public CurrentProof currentRead(class_3218 w,class_3222 a,DurableProof proof){
   if(w!=world||a==null||proof==null)return null;try{
     var m=proof.marker();long t=w.method_8510();
     if(!current()||!scope.equals(m.scope())||!m.valid()||m.phase().equals("HOME")||!m.owner().equals(a.method_5667())||t<proof.writeTick()||!m.equals(((AttachmentTarget)a).getAttached(type))||!host.noLegacyOrEarned(w,a)||!host.exactCurrentDurable(w,a,proof,t)||a.field_13987==null)return null;
     var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return null;var sess=a.method_45163();var conn=(class_2535)f.get(a.field_13987);
     if(!FiftyRegionalAdmission.actorIdentity(server,w,a,sess,conn)||!host.exactCurrentDurable(w,a,proof,t)||w.method_8510()!=t)return null;
     return new CurrentProof(Map.ofEntries(Map.entry("scope",scope.fields()),Map.entry("actor",FiftyRegionalAdmission.hex(m.owner())),Map.entry("session",FiftyRegionalAdmission.hex(sess.comp_1085())),Map.entry("realm",m.realmName()),Map.entry("role",m.role()),Map.entry("characterLevel",m.level()),Map.entry("xp",m.xp()),Map.entry("points",m.points()),Map.entry("talents",m.talents()),Map.entry("profileRevision",m.revision()),Map.entry("phase",m.phase()),Map.entry("observed",t),Map.entry("markerSavedTick",m.savedTick()),Map.entry("nativeProfileSha",m.digest()),Map.entry("playerFileSha",proof.fileSha())));
   }catch(Exception|LinkageError denied){return null;}
 }
 /** Exact distinct fresh current PAID first-service proof for selected
  * dungeon earned revision1. Historical bridge and earned alias refused. */
 public FreshFirstServiceProof freshFirstService(class_3218 w,class_3222 a,DurableProof proof)throws GeneralSecurityException{
   var c=currentRead(w,a,proof);if(c==null||!proof.marker().phase().equals("PAID")||!host.noLegacyOrEarned(w,a))return null;
   var p=proof.marker();var v=new TreeMap<String,Object>();for(String k:List.of("scope","actor","session","realm","role","xp","points","talents","phase","observed","markerSavedTick","nativeProfileSha"))v.put(k,c.fields().get(k));
   v.put("level",3);v.put("originRevision",5);v.put("nativeFileSha",proof.fileSha());v.put("originAttachment",CorrectedOriginMarker.ID);v.put("paidReceiptSha",p.proof());
   var again=currentRead(w,a,proof);return again!=null&&again.fields().equals(c.fields())&&host.noLegacyOrEarned(w,a)?new FreshFirstServiceProof(v):null;
 }
}
