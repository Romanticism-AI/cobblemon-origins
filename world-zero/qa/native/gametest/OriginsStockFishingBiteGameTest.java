package origins.fishing;
import origins.fishing.mixin.FrostpineBiteAccessor;

import java.util.*;
import net.minecraft.*;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;

/** Actual stock rod cast and natural native bite on an isolated fixture.
 * No authenticated player, live private owner fence, paid credit or specimen.
 * Test geometry/initial placement only; never set native bite state. */
@SuppressWarnings("removal")
public final class OriginsStockFishingBiteGameTest implements FabricGameTest {
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=1600,method_35933="origins-fishing-stock")
 public void nativeBiteAndStockReel(class_4516 c){probe(c,false);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=1600,method_35933="origins-fishing-discard")
 public void nativeBiteAndDiscardNoStockLoot(class_4516 c){probe(c,true);}
 private static void probe(class_4516 c,boolean discard){
  var w=c.method_35943();var f=c.method_36052(new class_2338(2,2,2));int x=f.method_10263(),y=f.method_10264(),z=f.method_10260();
  var solid=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:stone")).orElseThrow().method_9564();
  var wet=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:water")).orElseThrow().method_9564();
  var air=class_7923.field_41175.method_17966(class_2960.method_60654("minecraft:air")).orElseThrow().method_9564();
  // Deterministic actual open water geometry; stock fish timer/RNG untouched.
  for(int a=x-4;a<=x+4;a++)for(int b=z-3;b<=z+8;b++){
   w.method_8652(new class_2338(a,y-3,b),solid,3);
   for(int h=y-2;h<=y+4;h++)w.method_8652(new class_2338(a,h,b),h<y&&(!discard||h==y-1)&&(b>=z+1&&b<=z+7&&a>x-4&&a<x+4)?wet:h==y-1||discard&&h==y-2?solid:air,3);
  }
  var callback=new Runnable[1];
  c.method_36003(8,()->{
   var p=c.method_51891();p.method_7336(class_1934.field_9215);p.method_5814(x+.5,y,z-.5);p.method_36456(0);p.method_36457(5);
   c.method_46226(w.method_8503().method_3760().method_14602(p.method_5667())==p,"Actual registered stock mock");
   p.method_31548().field_7545=0;var rod=new class_1799(class_1802.field_8378);p.method_31548().method_5447(0,rod);var xp=p.field_7495;int damage=rod.method_7919();
   class_1802.field_8378.method_7836(w,p,class_1268.field_5808);
   var h=p.field_7513;c.method_46226(h!=null&&h.method_6947()==p&&h.method_37908()==w&&h instanceof FrostpineBiteAccessor,"Actual stock rod cast transformed bobber");
   c.method_46226(w.method_8316(new class_2338(x,y-1,z+4)).method_15771()&&(discard?!w.method_8316(new class_2338(x,y-2,z+4)).method_15767(class_3486.field_15517):w.method_8316(new class_2338(x,y-2,z+4)).method_15771()),"Exact stock source-water depth fixture backing");
   h.method_5814(x+.5,y-.35,z+4.5);h.method_18799(new class_243(0,0,0));
   var box=new class_238(x-5,y-4,z-5,x+6,y+8,z+10);boolean[] ended={false};long begin=c.method_36045();boolean[] waiting={false};int[] transientDryFlag={0};
   Runnable poll=()->{
    if(ended[0])return;
    c.method_46226(p.field_7513==h&&!h.method_31481()&&h.method_6947()==p,"Actual original bobber no longer live");
    int left=FrostpineNativeBite.readyFromNative(p,h);
    if(!h.method_5799()&&FrostpineNativeBite.actualWaterCell(p,h)){transientDryFlag[0]++;var raw=(FrostpineBiteAccessor)h;c.method_46226(FrostpineBiteState.ofNativeValues(raw.origins$getHookCountdown(),raw.origins$getTrackedBiteMirror())==FrostpineBiteState.UNKNOWN||left==raw.origins$getHookCountdown(),"Transient entity water flag must not cancel valid exact native water-cell bite");}

    if(left==0)waiting[0]=true;
    if(left<1){c.method_46226(c.method_36045()-begin<1450,"Natural stock READY not observed: "+left+" pos "+h.method_19538());return;}
    c.method_46226(waiting[0]&&left<=40&&FrostpineNativeBite.readCurrent(p,h)==FrostpineBiteState.READY_TO_REEL,"Original stock bite countdown/mirror not coherent");
    var off=CorrectedFishingReelIngress.candidateOnly(false,null,null);
    var r=off.interact(p,w,class_1268.field_5808);c.method_46226(r.method_5467()==class_1269.field_5811&&r.method_5466()==rod&&p.field_7513==h,"Unactivated real source interfered with stock reel");
    c.method_46226(w.method_8390(class_1542.class,box,e->true).isEmpty()&&w.method_8390(class_1303.class,box,e->true).isEmpty(),"Unexpected fixture loot or XP before native outcome");
    if(discard){
     h.method_31472();c.method_46226(h.method_31481()&&p.field_7513==null&&p.field_7495==xp&&rod.method_7919()==damage&&w.method_8390(class_1542.class,box,e->true).isEmpty()&&w.method_8390(class_1303.class,box,e->true).isEmpty(),"Actual native discard produced stock loot/wear");
    }else{
     class_1802.field_8378.method_7836(w,p,class_1268.field_5808);
     c.method_46226(h.method_31481()&&p.field_7513==null&&rod.method_7919()>damage&&!w.method_8390(class_1542.class,box,e->true).isEmpty()&&!w.method_8390(class_1303.class,box,e->true).isEmpty(),"Unmounted released stock Fishing reel did not yield actual stock loot, wear and XP orb");
    }
    ended[0]=true;System.out.println("ORIGINS_STOCK_FISHING_BITE PASS "+(discard?"DISCARD":"STOCK")+" countdown="+left+" waited="+(c.method_36045()-begin)+" transientEntityDryFlag="+transientDryFlag[0]+" waterDepth="+(discard?1:2)+" actualRod=true originalBobber=true unmountedPass=true");
    w.method_8503().method_3760().method_14611(p);c.method_36036();
   };
   callback[0]=poll;
  });
  // Register unique tasks before the native scheduler starts iterating its task map.
  for(int i=9;i<=1488;i++){final int offset=i;c.method_36003(i,()->{if(offset>8&&callback[0]!=null)callback[0].run();});}
 }
}
