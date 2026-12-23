package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
import java.util.concurrent.atomic.AtomicBoolean;
/** Actual settings refusal fixture. No production mount/writer. */
public final class OriginsCuratedClimateGuardGameTest implements FabricGameTest {
    @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=80)
    public void actualCuratedClimateClearOnlyFence(class_4516 ctx){
        var w=ctx.method_35943();var s=w.method_8503();var g=w.method_8450();
        var random=g.method_20746(class_1928.field_19399);
        var weather=g.method_20746(class_1928.field_19406);
        var fire=g.method_20746(class_1928.field_19387);
        var mob=g.method_20746(class_1928.field_19390);
        var cob=Cobblemon.INSTANCE.getConfig();var starter=Cobblemon.INSTANCE.getStarterConfig();
        int oldRandom=random.method_20763();boolean oldWeather=weather.method_20753(),oldFire=fire.method_20753(),oldMob=mob.method_20753(),oldCob=cob.getEnableSpawning(),oldStarter=starter.getAllowStarterOnJoin();
        try{
            random.method_35236(0,s);weather.method_20758(false,s);fire.method_20758(false,s);mob.method_20758(false,s);cob.setEnableSpawning(false);starter.setAllowStarterOnJoin(false);
            w.method_27910(6000,0,false,false);w.method_8496(0);w.method_8519(0);
            ctx.method_46226(NativeCuratedClimateRules.currentSettings(s,w),"actual exact clear-only review rules did not pass");
            random.method_35236(3,s);ctx.method_46226(!NativeCuratedClimateRules.currentSettings(s,w),"positive random tick speed escaped");random.method_35236(0,s);
            weather.method_20758(true,s);ctx.method_46226(!NativeCuratedClimateRules.currentSettings(s,w),"automatic weather escaped");weather.method_20758(false,s);
            fire.method_20758(true,s);ctx.method_46226(!NativeCuratedClimateRules.currentSettings(s,w),"random fire escaped");fire.method_20758(false,s);
            mob.method_20758(true,s);ctx.method_46226(!NativeCuratedClimateRules.currentSettings(s,w),"vanilla natural spawning escaped");mob.method_20758(false,s);
            cob.setEnableSpawning(true);ctx.method_46226(!NativeCuratedClimateRules.currentSettings(s,w),"Cobblemon natural spawning escaped");cob.setEnableSpawning(false);
            starter.setAllowStarterOnJoin(true);ctx.method_46226(!NativeCuratedClimateRules.currentSettings(s,w),"unreviewed starter authority escaped");starter.setAllowStarterOnJoin(false);
            w.method_27910(0,6000,true,false);w.method_8496(1);w.method_8519(1);
            ctx.method_46226(w.method_8419()&&!NativeCuratedClimateRules.currentSettings(s,w),"actual rain did not close clear-only gate");
            w.method_27910(0,6000,true,true);w.method_8496(1);w.method_8519(1);
            ctx.method_46226(w.method_8546()&&!NativeCuratedClimateRules.currentSettings(s,w),"actual thunder did not close clear-only gate");
            w.method_27910(6000,0,false,false);w.method_8496(0);w.method_8519(0);
            ctx.method_46226(!NativeCuratedClimateRules.currentSettings(null,w)&&!NativeCuratedClimateRules.currentSettings(s,null),"missing native context escaped");
            var wrongThread=new AtomicBoolean(true);var worker=new Thread(()->wrongThread.set(NativeCuratedClimateRules.currentSettings(s,w)),"origins-climate-fixture-wrong-thread");
            worker.start();worker.join(1000);ctx.method_46226(!worker.isAlive()&&!wrongThread.get(),"off-server-thread climate check escaped");
            ctx.method_46226(NativeCuratedClimateRules.currentSettings(s,w),"restored exact clear-only fixture rules failed");
            System.out.println("ORIGINS_CURATED_CLIMATE_GUARD {\"actualRuleRefusals\":8,\"missingNativeContextRefused\":2,\"offServerThreadRefused\":true,\"readOnlyGate\":true,\"fixtureOnly\":true}");
            ctx.method_36036();
        }catch(InterruptedException e){Thread.currentThread().interrupt();throw new IllegalStateException(e);}
        finally{random.method_35236(oldRandom,s);weather.method_20758(oldWeather,s);fire.method_20758(oldFire,s);mob.method_20758(oldMob,s);cob.setEnableSpawning(oldCob);starter.setAllowStarterOnJoin(oldStarter);}
    }
}
