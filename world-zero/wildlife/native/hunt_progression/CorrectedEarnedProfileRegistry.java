package origins.huntxp;
import com.google.gson.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.util.*;
import java.util.concurrent.*;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Actual read-only native earned profile recovery. Off-thread native NBT
 * readback is joined to latest independently replay-checked ledger custody;
 * the actual scoreboard is a mirror, never authority or an implicit repair. */
final class CorrectedEarnedProfileRegistry implements CorrectedTalentHost.Profiles {
 interface Context{
  boolean independentlyReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  boolean liveLegacyWritersOff(class_3218 w,class_3222 p);
  CorrectedOriginPrivateAdmission.ReleasedProfile originalEarly(class_3218 w,class_3222 p);
  Object exactRoom(class_3218 w,class_3222 p,int tick);
  CorrectedOriginNativeSave.DurableProof guardianPaidLineage(class_3218 w,class_3222 p,FiftyCurrentHuntProfileProof earned,int tick);
 }
 private record Read(class_3222 actor,Object session,FiftyHuntXpPersistentProfile marker,FiftyHuntXpNativeSave.DurableProof durable){}
 private static final class Seat{
  final class_3222 actor;final Object session,handler;FiftyHuntXpNativeSave.DurableProof durable;FiftyHuntXpPersistentProfile identity;boolean busy;long nextRead;
  Seat(class_3222 p){actor=p;session=p.method_45163();handler=p.field_13987;}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final CorrectedTalentTransport transport;private final Context context;private final AttachmentType<FiftyHuntXpPersistentProfile> type;private final AttachmentType<Stage33NineTalentBudget.Mark> old;private final AttachmentType<CorrectedOriginMarker> origin;
 private final Path playerdata;private final Map<UUID,Seat> seats=new HashMap<>();
 private final ConcurrentLinkedQueue<Read> finished=new ConcurrentLinkedQueue<>();
 private final ThreadPoolExecutor worker=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(8),r->{var t=new Thread(r,"origins-earned-playerdata-recovery");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private Object prepared;private CorrectedWoodlandRuntimeComposition.Token active;private volatile boolean retired;
 CorrectedEarnedProfileRegistry(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedTalentTransport transport,Context context,AttachmentType<FiftyHuntXpPersistentProfile> type,AttachmentType<Stage33NineTalentBudget.Mark> old,AttachmentType<CorrectedOriginMarker> origin){
  if(s==null||w==null||f==null||transport==null||context==null||!FiftyHuntXpNativeSave.descriptor(type)||!Stage33NineTalentSave.descriptor(old)||!CorrectedOriginNativeSave.descriptor(origin))throw new IllegalArgumentException("exact actual earned profile registry");
  server=s;world=w;fence=f;this.transport=transport;this.context=context;this.type=type;this.old=old;this.origin=origin;playerdata=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();
 }
 private boolean descriptors(){return AttachmentRegistryImpl.get(type.identifier())==type&&AttachmentRegistryImpl.get(old.identifier())==old&&AttachmentRegistryImpl.get(origin.identifier())==origin;}
 public Object prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope){if(retired||prepared!=null||s!=server||w!=world||!fence.accepts(s,scope)||!descriptors()||!context.independentlyReviewed(s,w,scope)||!transport.prepared(scope)||!transport.ready())return null;return prepared=new Object();}
 public boolean arm(Object p,CorrectedWoodlandRuntimeComposition.Token token){if(retired||p==null||p!=prepared||active!=null||token==null||server.method_3788()!=0||!token.current(server,fence.scope())||!descriptors())return false;active=token;return ready(token);}
 public boolean ready(CorrectedWoodlandRuntimeComposition.Token t){return !retired&&t!=null&&active==t&&t.current(server,fence.scope())&&descriptors()&&context.independentlyReviewed(server,world,fence.scope())&&transport.ready();}
 private boolean actor(class_3222 p){return ready(active)&&p!=null&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,p);}
 private Seat seat(class_3222 p){if(!actor(p))return null;var x=seats.get(p.method_5667());return x!=null&&x.actor==p&&x.session==p.method_45163()&&x.handler==p.field_13987?x:null;}
 public void join(class_3222 p){if(!actor(p)||seats.size()>=50||seats.putIfAbsent(p.method_5667(),new Seat(p))!=null)throw new IllegalStateException("actual earned session join refusal");}
 public void leave(class_3222 p){if(p!=null){var x=seats.get(p.method_5667());if(x!=null&&x.actor==p)seats.remove(p.method_5667());}}
 private FiftyHuntXpPersistentProfile marker(class_3222 p){return ((AttachmentTarget)p).getAttached(type);}
 private boolean scope(FiftyHuntXpPersistentProfile m,class_3222 p){var s=fence.scope();return m!=null&&m.valid()&&m.selected()&&m.owner().equals(p.method_5667())&&m.world().equals(s.world())&&m.deployment().equals(s.deployment())&&m.stage().equals(s.stage())&&m.geometry().equals(s.geometry())&&m.packset().equals(s.packset())&&m.talents().equals(List.of(0,0,0,0));}
 public boolean legacyWritersOff(class_3218 w,class_3222 p){return w==world&&seat(p)!=null&&((AttachmentTarget)p).getAttached(old)==null&&context.liveLegacyWritersOff(w,p);}
 public boolean legacyTalentWriterOff(class_3218 w,class_3222 p){return legacyWritersOff(w,p);}
 private byte[] observation(class_3222 p,FiftyHuntXpNativeSave.DurableProof durable,long now)throws Exception{
  var m=durable.mark();var b=new TreeMap<String,Object>();b.put("scope",DungeonRewardCommitWire.scope(m));b.put("actor",DungeonRewardCommitWire.hex(m.owner()));b.put("session",DungeonRewardCommitWire.hex(p.method_45163().comp_1085()));b.put("realm",List.of("Articuno","Zapdos","Moltres").get(m.realm()-1));b.put("role",m.role());b.put("characterLevel",m.level());b.put("xp",m.xp());b.put("profileRevision",m.revision());b.put("phase",m.dungeonReward()?"DUNGEON_REWARD":m.migration()?"SCOPE_MIGRATION":"HUNT_XP");b.put("observed",now);b.put("nativeProfileSha",DungeonRewardCommitWire.profileSha(m));b.put("playerFileSha",durable.playerFileSha());return DungeonRewardCommitWire.canonical(b);
 }
 private boolean independent(class_3222 p,FiftyHuntXpNativeSave.DurableProof d,long now){
  if(d==null||!scope(d.mark(),p)||!d.mark().equals(marker(p)))return false;
  try{byte[] raw=transport.earned(p.method_5667());if(raw==null)return false;var v=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();long t=v.get("observed").getAsLong();return CorrectedNineTalentCombatProof.fresh(t,now)&&Arrays.equals(raw,observation(p,d,t));}catch(Exception|LinkageError refused){return false;}
 }
 private void readAsync(Seat x,FiftyHuntXpPersistentProfile m,long now){
  if(x.busy||now<x.nextRead)return;x.nextRead=now+20;
  try{
   var p=x.actor;var raw=p.method_5647(new class_2487());var o=raw.method_10562("fabric:attachments").method_10580(CorrectedOriginMarker.ID);var reg=world.method_30349();
   if(!raw.method_10573("Inventory",9)||!raw.method_10573("SelectedItemSlot",3)||o==null||!(o instanceof class_2487 originWitness))return;
   x.busy=true;worker.execute(()->{FiftyHuntXpNativeSave.DurableProof d=null;try{
    if(!retired)d=FiftyHuntXpNativeSave.readback(playerdata,m,raw,type,reg,originWitness,CorrectedOriginMarker.ID);
   }catch(Exception|LinkageError refused){}finally{finished.add(new Read(p,x.session,m,d));}});
  }catch(RuntimeException|LinkageError refused){x.busy=false;}
 }
 public void tick(){
  if(!ready(active))throw new IllegalStateException("earned ledger registry inactive");long now=world.method_8510();
  for(Read r;(r=finished.poll())!=null;){var x=seats.get(r.actor().method_5667());if(x==null||x.actor!=r.actor()||x.session!=r.session())continue;x.busy=false;var a=x.actor;if(seat(a)==x&&r.durable()!=null&&scope(r.marker(),a)&&r.marker().equals(marker(a))){x.durable=r.durable();x.identity=r.marker();}}
  for(var x:List.copyOf(seats.values())){var p=x.actor;if(seat(p)!=x)continue;boolean frozen=fence.frozen(p.method_5667());var m=marker(p);
   if(!scope(m,p)){x.durable=null;x.identity=null;continue;}
   if(x.durable==null||!m.equals(x.durable.mark())){x.durable=null;x.identity=null;if(!frozen)readAsync(x,m,now);continue;}
   if(now%5==0&&legacyWritersOff(world,p)&&FiftyHuntXpScoreMirror.currentExact(world,p,x.durable,type))try{transport.earnedCandidate(observation(p,x.durable,now));}catch(Exception|LinkageError refused){/* no new signed claim */}
  }
 }
 public boolean exactSelectedScopeCurrent(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof proof,long now){return w==world&&seat(p)!=null&&proof!=null&&scope(proof.mark(),p)&&w.method_8510()==now;}
 public boolean exactCurrentDurableProfile(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof proof,long now){var x=seat(p);return w==world&&x!=null&&x.durable==proof&&w.method_8510()==now&&independent(p,proof,now)&&FiftyHuntXpScoreMirror.currentExact(w,p,proof,type);}
 public CorrectedNineTalentMenu.View earlyView(class_3218 w,class_3222 p){
  if(w!=world||seat(p)==null||marker(p)!=null||!legacyWritersOff(w,p))return null;
  try{var q=context.originalEarly(w,p);if(q==null)return null;var b=q.proof().fields();int role=((Number)b.get("role")).intValue(),lv=((Number)b.get("characterLevel")).intValue(),xp=((Number)b.get("xp")).intValue(),points=((Number)b.get("points")).intValue();
   if(role<1||role>6||lv<1||lv>3||CorrectedNineTalentBudget.lvl(xp)!=lv||points!=lv-1||!Set.of("CLASS","MOUTH","FIELD","PAID").contains(b.get("phase")))return null;
   return new CorrectedNineTalentMenu.View(role,lv,0,CorrectedNineTalentBudget.EMPTY,false);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 public CorrectedTalentHost.Profile exact(class_3218 w,class_3222 p){var x=seat(p);if(x==null||x.durable==null||!legacyWritersOff(w,p)||!exactCurrentDurableProfile(w,p,x.durable,w.method_8510()))return null;var m=FiftyHuntXpScoreMirror.observeExact(w,p,x.durable,type);return m==null?null:new CorrectedTalentHost.Profile(x.durable,m);}
 public Stage33NineTalentCombatView.Identity exactClassIdentity(class_3218 w,class_3222 p,int tick){var x=seat(p);if(w!=world||x==null||x.identity==null||!x.identity.equals(marker(p))||server.method_3780()!=tick)return null;var room=context.exactRoom(w,p,tick);return room==null?null:new Stage33NineTalentCombatView.Identity(x.session,x.actor,x.identity,room);}
 public CorrectedNineTalentCombatProof.Verified exactCorrectedTalentCustody(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof profile,int tick){return null;} // only CorrectedTalentHost may join the independent talent worker proof
 public CorrectedOriginNativeSave.DurableProof exactGuardianOriginLineage(class_3218 w,class_3222 p,FiftyHuntXpNativeSave.DurableProof d,int tick){
  if(w!=world||seat(p)==null||d==null||d.mark().role()!=6||server.method_3780()!=tick)return null;var mir=FiftyHuntXpScoreMirror.observeExact(w,p,d,type);var earned=FiftyCurrentHuntProfileProof.observe(w,p,d,mir,type,this);if(earned==null)return null;var a=context.guardianPaidLineage(w,p,earned,tick);
  return a!=null&&a.marker().equals(((AttachmentTarget)p).getAttached(origin))&&Stage33SelectedEarnedCombatView.guardianOrigin(d.mark(),a)?a:null;
 }
 public void retire(){retired=true;seats.clear();finished.clear();worker.shutdownNow();}
}
