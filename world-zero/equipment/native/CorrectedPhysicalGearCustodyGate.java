package origins.equipment;

import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** OFF precise native physical custody fence for corrected ordinary gear. Stock click classification
 * never mutates a title, reserves a lease, changes equipment, or blocks ordinary stack sorting. */
public final class CorrectedPhysicalGearCustodyGate{
 public interface ScreenMounted{} public interface ActionMounted{}
 public static boolean transformed(){return ScreenMounted.class.isAssignableFrom(class_1703.class)&&ActionMounted.class.isAssignableFrom(class_3244.class);}
 public static synchronized boolean installedExact(MinecraftServer s,CorrectedPhysicalGearCustodyGate g){return g!=null&&INSTALLED.get(s)==g;}
 public static final String DOMAIN="origins/corrected-woodland-physical-binding-status/1";
 public record Status(UUID owner,UUID session,UUID serial,long epoch,String fingerprint,String stage,String geometry,String packset,UUID world,UUID deployment,long tick,String binding,String titleReceipt,String equipReceipt){
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("owner",owner.toString());m.put("session",session.toString());m.put("serial",serial.toString());m.put("epoch",epoch);m.put("fingerprint",fingerprint);m.put("stage",stage);m.put("geometry",geometry);m.put("packset",packset);m.put("world",world.toString());m.put("deployment",deployment.toString());m.put("tick",tick);m.put("binding",binding);m.put("titleReceipt",titleReceipt);m.put("equipReceipt",equipReceipt);return m;}
 }
 public record Signed(Status status,byte[] tag){public Signed{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 public interface Host{
  boolean exactReviewedPhysicalCustody(MinecraftServer server,CorrectedNativeOwnerFence.Scope scope,Full43RuntimeCodeWitness.Witness code);
  /** Independent signed current local genesis+BINDING journal proof. Null/unknown never authorizes a marked stack move. */
  Signed currentPhysicalStatus(class_3218 w,class_3222 p,UUID serial,long epoch,String fingerprint,long now);
 }
 private static final Map<MinecraftServer,CorrectedPhysicalGearCustodyGate> INSTALLED=new WeakHashMap<>();
 private final MinecraftServer server;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final Host host;private final SecretKey key;
 private CorrectedPhysicalGearCustodyGate(MinecraftServer s,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Host h,SecretKey k){server=s;fence=f;code=c;host=h;key=k;}
 private static boolean scope(CorrectedNativeOwnerFence.Scope s,Full43RuntimeCodeWitness.Witness c){
  if(s==null||!s.valid()||!CorrectedGearScope.STAGE.equals(s.stage())||c==null||!c.matchesActualClassOrigin(CorrectedPhysicalGearCustodyGate.class))return false;
  var f=c.fields();if(!(f.get("scope") instanceof Map<?,?> m))return false;
  return "WOODLAND_43_CORE_OFF".equals(f.get("profile"))&&s.world().toString().replace("-","").equals(m.get("world"))&&s.deployment().toString().replace("-","").equals(m.get("deployment"))&&s.stage().equals(m.get("reviewStage"))&&s.geometry().equals(m.get("geometry"))&&s.packset().equals(m.get("providerPackset"))&&s.runtime().equals(f.get("runtimeJarSha"));
 }
 public static CorrectedPhysicalGearCustodyGate candidate(boolean requested,MinecraftServer s,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,Host h,SecretKey k){
  if(!requested)return null;if(s==null||f==null||h==null||!CorrectedGearAdmissionProof.key(k)||!s.method_18854()||!scope(f.scope(),c)||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,f)||!h.exactReviewedPhysicalCustody(s,f.scope(),c))return null;return new CorrectedPhysicalGearCustodyGate(s,f,c,h,k);
 }
 public static synchronized boolean install(CorrectedPhysicalGearCustodyGate g){if(g==null||!transformed()||!g.server.method_18854()||!scope(g.fence.scope(),g.code)||!Stage33OwnerFreezeHooks.installedCorrectedExact(g.server,g.fence)||!g.host.exactReviewedPhysicalCustody(g.server,g.fence.scope(),g.code)||INSTALLED.containsKey(g.server))return false;INSTALLED.put(g.server,g);return true;}
 private static CorrectedPhysicalGearCustodyGate gate(class_1657 p){if(!(p instanceof class_3222 actor)||!(p.method_37908() instanceof class_3218 w)||w.method_8503()==null)return null;var s=w.method_8503();synchronized(CorrectedPhysicalGearCustodyGate.class){var g=INSTALLED.get(s);return g!=null&&actor.method_37908()==w?g:null;}}
 static boolean marked(class_1799 stack){return CorrectedGearTitle.correctedOrdinary(stack);}
 static boolean weapon(class_1799 stack){var id=marked(stack)?Stage33GearSlotProjection.identity(stack):null;return id!=null&&"weapon".equals(id.kind());}
 static boolean destination(int index,int selected,class_1799 stack){return marked(stack)&&(index>=36&&index<=40||index==selected&&weapon(stack));}
 static boolean source(int index,class_1799 stack,boolean signedUnbound){return marked(stack)&&(index>=36&&index<=40||!signedUnbound);}
 static boolean authenticate(Signed signed,Status wanted,SecretKey k){try{if(signed==null||wanted==null||!wanted.equals(signed.status())||signed.tag()==null||signed.tag().length!=32||!CorrectedGearAdmissionProof.key(k))return false;var mac=Mac.getInstance("HmacSHA256");mac.init(k);mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(signed.tag(),mac.doFinal(new com.google.gson.Gson().toJson(wanted.fields()).getBytes(StandardCharsets.US_ASCII)));}catch(Exception ex){return false;}}
 private boolean unbound(class_3222 p,class_1799 stack){
  if(!marked(stack))return true;var id=Stage33GearSlotProjection.identity(stack);
  try{if(p.method_45163()==null||!id.owner().equals(p.method_5667())||!server.method_18854()||!server.method_3828()||!server.method_43500()||server.method_3724()||p.field_13987==null||p.field_13987.method_32311()!=p||p.method_45163().method_51466()||!(p.method_37908() instanceof class_3218 w)||!Stage33OwnerFreezeHooks.installedCorrectedExact(server,fence)||server.method_3760().method_14602(p.method_5667())!=p)return false;
   long now=w.method_8510();String fp=CorrectedGearSlotProjection.fingerprint(stack,w.method_30349());if(!CorrectedGearReceipt.hash(fp))return false;var s=fence.scope();
   var first=host.currentPhysicalStatus(w,p,id.instance(),id.epoch(),fp,now);if(first==null||first.status()==null)return false;var x=first.status();
   if(!CorrectedGearReceipt.hash(x.titleReceipt())||!"NONE".equals(x.binding())||!"none".equals(x.equipReceipt()))return false;
   var want=new Status(id.owner(),p.method_45163().comp_1085(),id.instance(),id.epoch(),fp,s.stage(),s.geometry(),s.packset(),s.world(),s.deployment(),now,"NONE",x.titleReceipt(),"none");
   return authenticate(first,want,key)&&authenticate(host.currentPhysicalStatus(w,p,id.instance(),id.epoch(),fp,now),want,key)&&w.method_8510()==now;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 private static int index(class_1735 slot,class_1661 inventory){return slot!=null&&slot.field_7871==inventory?slot.method_34266():-1;}
 private boolean protectedSource(class_3222 p,int index,class_1799 stack){return marked(stack)&&source(index,stack,unbound(p,stack));}
 /** Packet click preflight. Drag end rechecks all current target slots, not merely drag-add packet. */
 public static boolean denyClick(class_1703 handler,int slotId,int button,class_1713 action,class_1657 player,Set<class_1735> drag){
  var g=gate(player);if(g==null||handler==null||action==null||!(player instanceof class_3222 p))return false;var inv=p.method_31548();var cursor=handler.method_34255();
  var slot=slotId>=0&&slotId<handler.field_7761.size()?handler.field_7761.get(slotId):null;int index=index(slot,inv);var current=slot==null?class_1799.field_8037:slot.method_7677();
  if(action==class_1713.field_7789){
   if(g.protectedSource(p,-1,cursor))return true;
   if(marked(cursor)){if(destination(index,inv.field_7545,cursor))return true;if(drag!=null)for(var target:drag)if(destination(index(target,inv),inv.field_7545,cursor))return true;}return false;
  }
  if(action==class_1713.field_7791&&(button>=0&&button<9||button==40)){
   var second=inv.method_5438(button);if(index==button)return false;
   return g.protectedSource(p,index,current)||g.protectedSource(p,button,second)||destination(index,inv.field_7545,second)||destination(button,inv.field_7545,current);
  }
  if(action==class_1713.field_7796||action==class_1713.field_7795)return marked(current)||g.protectedSource(p,-1,cursor);
  if(action==class_1713.field_7790&&slotId==-999&&marked(cursor))return true;
  if(action==class_1713.field_7793){return g.protectedSource(p,-1,cursor)||g.protectedSource(p,index,current);}
  if(g.protectedSource(p,index,current)||g.protectedSource(p,-1,cursor))return true;
  if(action==class_1713.field_7790&&destination(index,inv.field_7545,cursor))return true;
  return false;
 }
 /** Stock merge helper: exact marked stacks have maxCount=1, so stock skips merge; inspect only
  * first acceptable empty slot in actual direction. Preserve earlier valid ordinary bag destination. */
 public static boolean denyInsert(class_1703 handler,class_1799 item,int first,int end,boolean reverse){
  if(!marked(item)||handler==null||first<0||end<first||end>handler.field_7761.size())return false;
  for(int i=reverse?end-1:first;reverse?i>=first:i<end;i+=reverse?-1:1){
   var slot=handler.field_7761.get(i);if(!slot.method_7677().method_7960()||!slot.method_7680(item))continue;
   if(slot.field_7871 instanceof class_1661 inv&&gate(inv.field_7546)!=null)return destination(slot.method_34266(),inv.field_7545,item);return false;
  }return false;
 }
 /** Direct swap/drop player-action packet is separate from ScreenHandler. Hotbar selection is not mutation. */
 public static boolean denyAction(class_1657 player,class_2846.class_2847 action){
  var g=gate(player);if(g==null||!(player instanceof class_3222 p)||action==null)return false;var inv=p.method_31548();var hand=inv.method_5438(inv.field_7545);var off=inv.method_5438(40);
  if(action==class_2846.class_2847.field_12969)return marked(hand)||marked(off);
  if(action==class_2846.class_2847.field_12970||action==class_2846.class_2847.field_12975)return marked(hand);
  return false;
 }
}
