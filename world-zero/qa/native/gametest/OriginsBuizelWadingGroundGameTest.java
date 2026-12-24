package origins.partybond.root;

import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Actual loaded native water/ground reads only; no player movement or root authorization. */
public final class OriginsBuizelWadingGroundGameTest implements FabricGameTest {
    private static class_2680 state(String id){return class_7923.field_41175.method_17966(class_2960.method_60654(id)).orElseThrow().method_9564();}
    @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
    public void actualWadingTerrain(class_4516 c){
        var w=c.method_35943();var base=c.method_36052(new class_2338(2,2,2));int x=base.method_10263(),y=base.method_10264(),z=base.method_10260(),tick=w.method_8503().method_3780();
        var stone=state("minecraft:stone");var air=state("minecraft:air");var water=state("minecraft:water");
        for(int a=x-2;a<=x+4;a++)for(int b=z-2;b<=z+2;b++){w.method_8652(new class_2338(a,y-1,b),stone,3);for(int h=y;h<y+3;h++)w.method_8652(new class_2338(a,h,b),air,3);}
        var floor=new class_2338(x,y-1,z);var feet=new class_2338(x,y,z);var head=new class_2338(x,y+1,z);
        w.method_8652(feet,water,3);c.method_46226(w.method_8320(feet)==water&&water.method_26227().method_15771(),"actual exact still source");
        var actor=c.method_36021(class_1934.field_9215);double px=x+.5,pz=z+.5;actor.method_5814(px,y,pz);actor.method_24830(true);
        var room=new class_238(x-2,y-1,z-2,x+5,y+3,z+3);
        var first=NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick);
        c.method_46226(first!=null&&first.surface()==NativeBuizelWadingGround.Surface.WADING_WATER&&first.same(NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick)),"exact loaded shallow water sweep and repeat observation");
        var dry=NativeBuizelWadingGround.inspect(w,actor,room,px+1,pz,px+1.2,pz,tick);
        c.method_46226(dry!=null&&dry.surface()==NativeBuizelWadingGround.Surface.DRY,"exact reachable dry neighbour independent geometry");
        var mixed=NativeBuizelWadingGround.inspect(w,actor,room,px+.35,pz,px+.55,pz,tick);
        c.method_46226(mixed!=null&&mixed.surface()==NativeBuizelWadingGround.Surface.WADING_WATER,"continuous swept footprint includes water shore transition");
        c.method_46226(NativeBuizelWadingGround.inspect(w,actor,new class_238(x,y,z,x+.1,y+2,z+.1),px,pz,px+.15,pz,tick)==null,"room bounds denied");
        c.method_46226(NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.26,pz,tick)==null,"oversized sweep refused");
        w.method_8652(head,water,3);c.method_46226(NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick)==null,"two-layer water denied");
        w.method_8652(head,air,3);w.method_8652(feet,water.method_11657(class_2404.field_11278,3),3);c.method_46226(!w.method_8320(feet).method_26227().method_15771()&&NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick)==null,"flowing water denied");
        w.method_8652(feet,state("minecraft:lava"),3);c.method_46226(NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick)==null,"lava refused");
        w.method_8652(feet,water,3);w.method_8652(floor,air,3);c.method_46226(NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick)==null,"missing support refused");
        w.method_8652(floor,stone,3);w.method_8652(head,stone,3);c.method_46226(NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick)==null,"head obstacle refused");
        w.method_8652(head,air,3);w.method_8652(floor,state("minecraft:andesite"),3);var changed=NativeBuizelWadingGround.inspect(w,actor,room,px,pz,px+.15,pz,tick);
        c.method_46226(changed!=null&&!first.same(changed),"changed support invalidates exact observation even if similarly safe");
        c.method_46226(actor.method_19538().field_1352==px&&actor.method_19538().field_1351==y&&actor.method_19538().field_1350==pz,"no actual move");
        System.out.println("ORIGINS_BUIZEL_WADING {\"still\":true,\"dry\":true,\"shore\":true,\"refused\":7,\"changedSupport\":true,\"moved\":false,\"authenticated\":false}");c.method_36036();
    }
}
