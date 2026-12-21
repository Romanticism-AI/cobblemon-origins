package origins.workshop;
import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2509;
import net.minecraft.class_7225;
import net.minecraft.class_1293;
import net.minecraft.class_1294;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Closed native offhand field action. Independent same-file wear/effect authority required. */
final class FieldUseNativeProjection{
 record Plan(UUID owner,UUID nonce,int selected,String key,int grade,int wearBefore,int wearAfter,boolean residual,int effectTicks,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after,String mainDigest,long tick,String beforeSha,String afterSha){
  Plan(UUID owner,UUID nonce,int selected,String key,int grade,int wearBefore,int wearAfter,boolean residual,int effectTicks,List<WorkshopNativeProjection.Cell> before,List<WorkshopNativeProjection.Cell> after,String mainDigest){this(owner,nonce,selected,key,grade,wearBefore,wearAfter,residual,effectTicks,before,after,mainDigest,100,"a".repeat(64),"b".repeat(64));}
  Plan{before=Collections.unmodifiableList(new ArrayList<>(before));after=Collections.unmodifiableList(new ArrayList<>(after));}
 }
 interface Host{
  /** Independent exact current stage, typed request, signed tool issuance, shared freeze and authoritative saved wear/progression. */
  boolean sealedStarted(class_3218 w,class_3222 p,Plan plan);
  /** Update authoritative native wear and persist same-file inventory/effect/nonce. Never change an unrelated writer or old scoreboard. */
  boolean beginSameFile(class_3218 w,class_3222 p,Plan plan);
  void quarantine(class_3218 w,class_3222 p,Plan plan);
 }
 private final Host host;
 private FieldUseNativeProjection(Host host){this.host=host;}
 static FieldUseNativeProjection explicitReview(boolean enabled,Host host){return new FieldUseNativeProjection(enabled?Objects.requireNonNull(host):null);}
 static boolean valid(Plan p){
  if(p==null||!WorkshopNativeProjection.uuid(p.owner)||!WorkshopNativeProjection.uuid(p.nonce)||p.selected<0||p.selected>8||p.grade<1||p.grade>3||p.before.size()!=41||p.after.size()!=41||p.tick<0||p.tick>Long.MAX_VALUE-100||!WorkshopNativeProjection.hash(p.beforeSha)||!WorkshopNativeProjection.hash(p.afterSha))return false;
  return switch(p.key){
   case "frostiron_brace"->!p.residual&&p.effectTicks==0&&p.wearBefore>=0&&p.wearBefore<=12-(2+p.grade*2)&&p.wearAfter==p.wearBefore+2+p.grade*2&&WorkshopNativeProjection.hash(p.mainDigest);
   case "stormfern_wrap"->!p.residual&&p.effectTicks==0&&p.wearBefore>=0&&p.wearBefore<=12-(6+p.grade*2)&&p.wearAfter==p.wearBefore+6+p.grade*2&&WorkshopNativeProjection.hash(p.mainDigest);
   case "cistern_fitting"->p.effectTicks==0&&WorkshopNativeProjection.hash(p.mainDigest)&&(p.residual?p.grade>=2&&p.wearBefore>=1&&p.wearBefore<=2&&p.wearAfter==12:p.wearBefore>=0&&p.wearBefore<=(p.grade==1?2:0)&&p.wearAfter==p.wearBefore+(p.grade==1?10:12));
   case "reedlock_poultice"->!p.residual&&p.wearBefore==-1&&p.wearAfter==-1&&p.mainDigest==null&&p.effectTicks==20*(2+p.grade);
   default->false;
  };
 }
 static boolean mainTool(class_1799 stack,class_7225.class_7874 registry,String key,String digest){
  try{
   var cell=WorkshopNativeProjection.cell(stack,registry);if(cell==null||cell.count()!=1||!cell.digest().equals(digest))return false;
   var tag=class_1799.field_24671.encodeStart(registry.method_57093(class_2509.field_11560),stack.method_46651(1)).getOrThrow();
   if(!(tag instanceof class_2487 root))return false;
   var comp=root.method_10562("components");var custom=comp.method_10562("minecraft:custom_data");int model=comp.method_10550("minecraft:custom_model_data");String id=root.method_10558("id");
   if(key.equals("frostiron_brace")){var data=custom.method_10562("stillwing");return id.equals("minecraft:wooden_axe")&&model==423210&&data.method_10573("tool",1)&&data.method_10550("tool")==1;}
   if(key.equals("stormfern_wrap")){var data=custom.method_10562("origins_realm_harvest");return id.equals("minecraft:shears")&&model==423230&&data.method_10573("tool",1)&&data.method_10550("tool")==1&&data.method_10573("realm",3)&&data.method_10550("realm")==2&&data.method_10573("tier",3)&&data.method_10550("tier")==1;}
   if(key.equals("cistern_fitting")){var data=custom.method_10562("origins_realm_harvest");return id.equals("minecraft:wooden_pickaxe")&&model==423232&&data.method_10573("tool",1)&&data.method_10550("tool")==1&&data.method_10573("realm",3)&&data.method_10550("realm")==3&&data.method_10573("tier",3)&&data.method_10550("tier")==1;}
   return false;
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 static class_1799[] project(Plan p,class_1799[] original,class_7225.class_7874 reg,boolean activeSpeed){
  if(!valid(p)||!p.before.equals(WorkshopNativeProjection.read(original,reg)))return null;
  var off=p.before.get(40);if(off==null||!p.key.equals(off.key())||!Objects.equals(p.grade,off.grade())||!off.digest().equals(WorkshopNativeProjection.digest(WorkshopNativeProjection.outputText(p.key,p.grade))))return null;
  if(p.effectTicks>0?activeSpeed:!mainTool(original[p.selected],reg,p.key,p.mainDigest))return null;
  var next=original.clone();next[40]=off.count()==1?class_1799.field_8037:original[40].method_46651(off.count()-1);
  return p.after.equals(WorkshopNativeProjection.read(next,reg))?next:null;
 }
 static class_1293 speed(Plan p){return valid(p)&&p.effectTicks>0?new class_1293(class_1294.field_5904,p.effectTicks,0,false,false):null;}
 boolean commit(class_3218 world,class_3222 player,Plan p){
  if(host==null||world==null||player==null||!valid(p))return false;boolean started=false;
  try{
   var server=world.method_8503();if("stormfern_wrap".equals(p.key)&&(!WorkshopAdmission.exactCourt(world,WorkshopAdmission.Realm.ZAPDOS)||!FieldUseAdmission.stormfernServiceNear(player.method_23317(),player.method_23318(),player.method_23321())))return false;
   if(p.residual&&(!WorkshopAdmission.exactCourt(world,WorkshopAdmission.Realm.MOLTRES)||!WorkshopAdmission.near(WorkshopAdmission.Realm.MOLTRES,player.method_23317(),player.method_23318(),player.method_23321())))return false;
   if(!server.method_18854()||player.method_37908()!=world||!p.owner.equals(player.method_5667())||server.method_3760().method_14602(p.owner)!=player||!host.sealedStarted(world,player,p))return false;
   var inv=player.method_31548();if(inv.field_7545!=p.selected)return false;var original=new class_1799[41];for(int i=0;i<41;i++)original[i]=inv.method_5438(i);
   var after=project(p,original,world.method_30349(),player.method_6059(class_1294.field_5904));if(after==null||!host.sealedStarted(world,player,p))return false;
   started=true;inv.method_5447(40,after[40]);inv.method_5431();
   if(p.effectTicks>0){if(!player.method_6092(speed(p)))throw new IllegalStateException("native effect refused");var observed=player.method_6112(class_1294.field_5904);if(observed==null||observed.method_5584()!=p.effectTicks||observed.method_5578()!=0)throw new IllegalStateException("native effect mismatch");}
   var observed=new class_1799[41];for(int i=0;i<41;i++)observed[i]=inv.method_5438(i);if(!p.after.equals(WorkshopNativeProjection.read(observed,world.method_30349()))||!host.beginSameFile(world,player,p))throw new IllegalStateException("native field save ticket absent");
   return true; // save initiated only; never durable receipt
  }catch(RuntimeException|LinkageError uncertain){if(started)host.quarantine(world,player,p);return false;}
 }
}
