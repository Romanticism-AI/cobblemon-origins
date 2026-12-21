package origins.workshop;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2509;
import net.minecraft.class_2522;
import net.minecraft.class_7225;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Closed final native gathering output (+1 commodity) and authoritative three-wear commit boundary. */
final class NativeGatherProjection{
 record Plan(UUID owner,UUID nonce,String stage,NativeGatherCallback.Site site,int grade,int selected,int output,long beforeDue,long tick,long afterDue,int wearBefore,int wearAfter,String toolDigest,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after){
  Plan{before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));}
 }
 interface Host{
  /** Independent accepted final direct hit, current signed map/provider, durable shared node/owner STARTED reserve, quality, native tool custody. */
  boolean sealedStarted(class_3218 world,class_3222 player,Plan plan);
  /** Native same-file wear and output receipt initiation; not a durable acknowledgement. */
  boolean beginSameFile(class_3218 world,class_3222 player,Plan plan);
  void quarantine(class_3218 world,class_3222 player,Plan plan);
 }
 private final Host host;private final String stage;
 private NativeGatherProjection(Host h,String stage){host=h;this.stage=stage;}
 static NativeGatherProjection explicitReview(boolean enabled,Host h){return new NativeGatherProjection(enabled?Objects.requireNonNull(h):null,WorkshopNativeProjection.PHYSICAL_STAGE);}
 static NativeGatherProjection explicitPhysicalHostsReview(boolean enabled,Host h){return new NativeGatherProjection(enabled?Objects.requireNonNull(h):null,NativeGatherCallback.PHYSICAL_HOSTS);}
 static String commodityText(NativeGatherCallback.Site site,int q){
  if(site.realm==1)return "{components:{\"minecraft:custom_data\":{stillwing:{quality:"+q+",timber:1b}},\"minecraft:custom_model_data\":423211,\"minecraft:custom_name\":'\"Frostpine Timber · Q"+q+"\"'},count:1,id:\"minecraft:stick\"}";
  return "{components:{\"minecraft:custom_data\":{origins_realm_harvest:{gather:1b,quality:"+q+",realm:3}},\"minecraft:custom_model_data\":423233,\"minecraft:custom_name\":'\"Blackglass Copper Q"+q+"\"'},count:1,id:\"minecraft:raw_copper\"}";
 }
 static boolean valid(Plan p){return p!=null&&WorkshopNativeProjection.uuid(p.owner)&&WorkshopNativeProjection.uuid(p.nonce)&&Set.of(WorkshopNativeProjection.PHYSICAL_STAGE,NativeGatherCallback.PHYSICAL_HOSTS).contains(p.stage)&&p.site!=null&&p.grade>=1&&p.grade<=3&&p.selected>=0&&p.selected<9&&p.output>=0&&p.output<36&&p.beforeDue>=0&&p.tick>=p.beforeDue&&p.tick<=Long.MAX_VALUE-700&&p.afterDue==p.tick+(p.site.realm==1?600:700)&&p.wearBefore>=3&&p.wearBefore<=12&&p.wearAfter==p.wearBefore-3&&WorkshopNativeProjection.hash(p.toolDigest)&&p.before.size()==41&&p.after.size()==41;}
 static class_1799[] project(Plan p,class_1799[] original,class_7225.class_7874 reg){
  if(!valid(p)||!p.before.equals(WorkshopNativeProjection.read(original,reg)))return null;
  String key=p.site.realm==1?"frostpine_timber":"blackglass_copper",text=commodityText(p.site,p.grade),unit=WorkshopNativeProjection.digest(text);
  if(!FieldUseNativeProjection.mainTool(original[p.selected],reg,p.site.realm==1?"frostiron_brace":"cistern_fitting",p.toolDigest))return null;
  int expected=-1;if(p.site.realm==3)for(int i=0;i<36;i++){var c=p.before.get(i);if(c!=null&&c.count()<64&&unit.equals(c.digest())&&key.equals(c.key())&&Objects.equals(c.grade(),p.grade)){expected=i;break;}}
  if(expected<0)for(int i=0;i<36;i++)if(p.before.get(i)==null){expected=i;break;}
  if(expected!=p.output)return null;
  try{
   var next=original.clone();var c=p.before.get(expected);
   if(c==null)next[expected]=class_1799.field_24671.parse(reg.method_57093(class_2509.field_11560),class_2522.method_10718(text)).getOrThrow();
   else next[expected]=original[expected].method_46651(c.count()+1);
   return p.after.equals(WorkshopNativeProjection.read(next,reg))?next:null;
  }catch(Exception|LinkageError refused){return null;}
 }
 boolean commit(class_3218 world,class_3222 player,Plan p){
  if(host==null||world==null||player==null||!valid(p)||!stage.equals(p.stage))return false;boolean started=false;
  try{
   var server=world.method_8503();if(!server.method_18854()||player.method_37908()!=world||!p.owner.equals(player.method_5667())||server.method_3760().method_14602(p.owner)!=player||!NativeGatherCallback.siteShape(world,p.site)||!host.sealedStarted(world,player,p))return false;
   var inventory=player.method_31548();if(inventory.field_7545!=p.selected)return false;var original=new class_1799[41];for(int i=0;i<41;i++)original[i]=inventory.method_5438(i);var next=project(p,original,world.method_30349());if(next==null||!host.sealedStarted(world,player,p))return false;
   started=true;inventory.method_5447(p.output,next[p.output]);inventory.method_5431();var observed=new class_1799[41];for(int i=0;i<41;i++)observed[i]=inventory.method_5438(i);if(!p.after.equals(WorkshopNativeProjection.read(observed,world.method_30349()))||!host.beginSameFile(world,player,p))throw new IllegalStateException("native gather same-file intent refused");return true;
  }catch(RuntimeException|LinkageError uncertain){if(started)host.quarantine(world,player,p);return false;}
 }
}
