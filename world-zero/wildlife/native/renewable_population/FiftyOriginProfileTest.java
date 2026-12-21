package origins.nativeproof;
import java.util.*;
import com.mojang.serialization.JsonOps;
import net.minecraft.class_2991;
import net.minecraft.server.MinecraftServer;
public final class FiftyOriginProfileTest{
 static int n;static void need(boolean q){n++;if(!q)throw new AssertionError("case "+n);}
 static UUID id(long x){return new UUID(0,x);}
 static FiftyOriginMarker m(String phase,int role,int xp,int lv,int points,long rev,long tick,String prior,String proof){return new FiftyOriginMarker(id(20),id(1),id(2),id(21),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET,phase,1,role,xp,lv,points,List.of(0,0,0,0),rev,tick,prior,proof);}
 public static void main(String[] a)throws Exception{
   var home=m("HOME",0,0,1,0,1,100,"none","a".repeat(64));var first=m("CLASS",1,0,1,0,2,101,home.digest(),"b".repeat(64));
   var mouth=m("MOUTH",1,1,2,1,3,102,first.digest(),"c".repeat(64));var field=m("FIELD",1,2,2,1,4,103,mouth.digest(),"d".repeat(64));
   var paid=m("PAID",1,3,3,2,5,104,field.digest(),"e".repeat(64));
   need(home.follows(null));need(first.follows(home));need(mouth.follows(first));need(field.follows(mouth));need(paid.follows(field));
   need(!paid.follows(mouth));need(!first.follows(null));need(!m("CLASS",6,0,1,0,2,101,home.digest(),"b".repeat(64)).valid());
   need(!m("MOUTH",1,2,2,1,3,102,first.digest(),"c".repeat(64)).valid());
   need(!m("PAID",1,3,3,2,5,104,mouth.digest(),"e".repeat(64)).follows(field));
   var raw=FiftyOriginMarker.CODEC.encodeStart(JsonOps.INSTANCE,paid).getOrThrow();
   need(paid.equals(FiftyOriginMarker.CODEC.parse(JsonOps.INSTANCE,raw).getOrThrow()));
   var r=new FiftyOriginNativeObserver.Frame(class_2991.class,"method_12904","(Lnet/minecraft/class_2158;Lnet/minecraft/class_2168;)V");
   var l=new FiftyOriginNativeObserver.Frame(class_2991.class,"method_29460","(Ljava/util/Collection;Lnet/minecraft/class_2960;)V");
   var t=new FiftyOriginNativeObserver.Frame(class_2991.class,"method_18699","()V");
   var s=new FiftyOriginNativeObserver.Frame(MinecraftServer.class,"method_3813","(Ljava/util/function/BooleanSupplier;)V");
   need(FiftyOriginNativeObserver.path(List.of(r,l,t,s)));need(!FiftyOriginNativeObserver.path(List.of(r,t,s)));need(!FiftyOriginNativeObserver.path(List.of(r,l,t)));
   need(FiftyOriginNativeObserver.allowedTop("origins_canonical_arrival:tick")&&!FiftyOriginNativeObserver.allowedTop("origins_canonical_arrival:choose/articuno"));
   need(FiftyOriginNativeObserver.Observation.class.getConstructors().length==0&&FiftyOriginNativeSave.DurableProof.class.getConstructors().length==0&&FiftyOriginNativeSave.CurrentProof.class.getConstructors().length==0);
   need(FiftyOriginNativeObserver.arm(false,null,null,null,null,null)==null);need(FiftyOriginNativeSave.candidate(false,null,null)==null);
   System.out.println(n+" exact origin XP0/1/2/3 marker lineage, native command path and opaque proof checks passed");
 }
}
