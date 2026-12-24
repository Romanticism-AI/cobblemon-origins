package origins.nativeproof;

import com.cobblemon.mod.common.battles.BattleRegistry;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;

/** Successful but unreturned terminal only. Concrete exact retained
 * selected assembly + independent short worker review + actual original
 * actor safety + native idle removal/force-save. Does not grant a reward
 * or milestone; detached worker must still verify saved absence. */
final class GuardianUnreturnedRetirementAuthority {
 record Wire(byte[] raw,String tag){Wire{raw=raw.clone();}public byte[] raw(){return raw.clone();}}
 private final CorrectedPartyDungeonFactory.Assembly assembly;
 private final MinecraftServer server;private final class_3218 world;private final UUID boot;
 private final GuardianSelectedBattleSession.Terminal terminal;private final GuardianUnreturnedReviewWire.Review review;
 private final byte[] flushKey;private boolean attempted;
 private GuardianUnreturnedRetirementAuthority(CorrectedPartyDungeonFactory.Assembly a,MinecraftServer s,class_3218 w,UUID boot,GuardianSelectedBattleSession.Terminal t,GuardianUnreturnedReviewWire.Review review,byte[] key){assembly=a;server=s;world=w;this.boot=boot;terminal=t;this.review=review;flushKey=key.clone();}
 private static boolean key(byte[] bytes,String pin){return bytes!=null&&bytes.length==32&&!Arrays.equals(bytes,new byte[32])&&Stage33SoloGuardianEventExporter.sha(bytes).equals(pin);}
 static GuardianUnreturnedRetirementAuthority candidate(boolean explicit,CorrectedPartyDungeonFactory.Assembly a,MinecraftServer s,class_3218 w,UUID boot,String run,byte[] raw,String tag,byte[] reviewKey,String reviewPin,byte[] flushKey,String flushPin){
  if(!explicit||a==null||s==null||w==null||boot==null||!FiftyRegionalAdmission.real(boot)||!boot.equals(a.failureBoot())||!s.method_18854()||s.method_30002()!=w||!Stage33ReturnEventExporter.context(w)||!key(reviewKey,reviewPin)||!key(flushKey,flushPin)||reviewPin.equals(flushPin)||run==null)return null;
  try{long now=w.method_8510();var t=a.retainedUnreturned(run);if(t==null||!a.terminalCurrent(t,w,now))return null;var r=GuardianUnreturnedReviewWire.verify(t,boot,now,raw,tag,reviewKey,reviewPin);return r==null?null:new GuardianUnreturnedRetirementAuthority(a,s,w,boot,t,r,flushKey);}
  catch(RuntimeException|LinkageError denied){return null;}
 }
 private boolean current(GuardianSelectedSpawnHost.Bound b,long now){return terminal.bound()==b&&server.method_18854()&&server.method_30002()==world&&world.method_8510()==now&&review.deadline()<=review.issued()&&review.issued()<=now&&now<review.expires()&&assembly.terminalCurrent(terminal,world,now);}
 private String safe(GuardianSelectedSpawnHost.Bound b,long now){
  if(!current(b,now))return null;
  try{
   var room=CorrectedPartyDungeonCompositionUnit.RoomGeometry.create(b.prepared().selected());if(room==null)return null;var rows=new ArrayList<Object>();
   for(var seat:b.prepared().permit().seats()){
    var player=server.method_3760().method_14602(seat.actor());
    if(player==null){if(server.method_3760().method_14571().stream().anyMatch(x->x.method_5667().equals(seat.actor())))return null;for(var w:server.method_3738())if(w.method_14190(seat.actor())!=null)return null;rows.add(List.of(FiftyRegionalAdmission.hex(seat.actor()),FiftyRegionalAdmission.hex(seat.session()),"native-absent"));continue;}
    if(!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,player)||player.method_45163()==null||BattleRegistry.getBattleByParticipatingPlayer(player)!=null||!player.method_24828()||!player.method_5805())return null;
    var box=player.method_5829();if(!(box.field_1320<room.minX()-2||box.field_1323>room.maxX()+2||box.field_1321<room.minZ()-2||box.field_1324>room.maxZ()+2))return null;
    var pos=player.method_24515();var below=pos.method_10074();var chunk=world.method_14178().method_21730(pos.method_10263()>>4,pos.method_10260()>>4);if(chunk==null)return null;var ground=chunk.method_8320(below);var feet=chunk.method_8320(pos);var head=chunk.method_8320(pos.method_10084());
    if(!ground.method_26227().method_15769()||!class_2248.method_9614(ground.method_26218(world,below))||!feet.method_26215()||!head.method_26215())return null;
    rows.add(List.of(FiftyRegionalAdmission.hex(seat.actor()),FiftyRegionalAdmission.hex(player.method_45163().comp_1085()),"grounded-outside-arena",pos.method_10263(),pos.method_10264(),pos.method_10260()));
   }
   return current(b,now)?Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(List.of("ORIGINS-CORRECTED-GUARDIAN-SAFE-UNRETURNED-SEATS-V1",b.prepared().permit().run(),terminal.digest(),FiftyRegionalAdmission.hex(boot),rows))):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 synchronized boolean attempted(){return attempted;}
 synchronized Wire execute(){
  if(!server.method_18854())return null;long now=world.method_8510();var b=terminal.bound();
  if(attempted||!current(b,now)||safe(b,now)==null)return null;attempted=true;
  try{
   var flush=GuardianSelectedRetirement.abandon(true,world,terminal,review.deadline(),new GuardianSelectedRetirement.Host(){
    public boolean approvedAbandon(GuardianSelectedBattleSession.Terminal original,long deadline,long tick){return original==terminal&&deadline==review.deadline()&&current(b,tick);}
    public String safeOriginalSeatsProof(GuardianSelectedSpawnHost.Bound original,long tick){return original==b?safe(b,tick):null;}
    public UUID independentlyReviewedBoot(class_3218 w){return w==world?boot:null;}
   });
   return flush==null?null:new Wire(flush.raw(),flush.seal(flushKey));
  }finally{Arrays.fill(flushKey,(byte)0);}
 }
}
