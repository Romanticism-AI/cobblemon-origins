package origins.nativeproof;
import com.google.gson.JsonParser;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;
/** Reproduce exact translated 108 source-water/solid raw habitat cells in
 * a disposable native fixture; no actual map or production climate writer. */
public final class OriginsRimewoodClimateGameTest implements FabricGameTest {
    private record Cell(class_2338 pos,class_2680 state,boolean source){}
    private static class_2680 state(String id){
        return class_7923.field_41175.method_17966(class_2960.method_60654(id)).orElseThrow().method_9564();
    }
    @SuppressWarnings("unchecked")
    private static void setSnowyBiome(class_3218 w,class_2818 chunk){
        var key=class_5321.method_29179(class_7924.field_41236,class_2960.method_60654("minecraft:snowy_taiga"));
        class_6880<class_1959> snowy=w.method_30349().method_30530(class_7924.field_41236).method_40290(key);
        // Native finite fixture chunk only. All 4×4×4 quart entries in each
        // currently loaded section are exact holder references, not JSON stand-ins.
        for(var section:chunk.method_12006()){
            var palette=(class_2841<class_6880<class_1959>>)section.method_38294();
            for(int y=0;y<4;y++)for(int z=0;z<4;z++)for(int x=0;x<4;x++)palette.method_35321(x,y,z,snowy);
        }
    }
    private static void checkSource(class_4516 ctx,class_3218 w,List<Cell> cells,String why){
        int n=0;
        for(Cell c:cells){
            if(c.source){ctx.method_46226(w.method_8320(c.pos).equals(c.state),why+" "+c.pos);n++;}
        }
        ctx.method_46226(n==108,"source fixture scope");
    }
    @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=120)
    public void nativeColdwaterFreezeAndRandomTickFence(class_4516 ctx){
        var w=ctx.method_35943();var server=w.method_8503();
        var random=w.method_8450().method_20746(class_1928.field_19399);
        int oldRandom=random.method_20763();random.method_35236(0,server);
        w.method_27910(6000,0,false,false);
        var start=ctx.method_36052(new class_2338(0,2,0));
        int x=(start.method_10263()&~15)+2,z=(start.method_10260()&~15)+2,y=start.method_10264()+4;
        var origin=new class_2338(x,y,z);var chunk=w.method_8500(origin);
        setSnowyBiome(w,chunk);
        var cells=new ArrayList<Cell>();
        try(var stream=getClass().getResourceAsStream("/origins-rimewood-climate-corpus.json")){
            if(stream==null)throw new IllegalStateException("fixture corpus missing");
            var corpus=JsonParser.parseReader(new InputStreamReader(stream,StandardCharsets.UTF_8)).getAsJsonObject();
            for(var e:corpus.getAsJsonArray("actualFixtureCells")){
                var row=e.getAsJsonObject();var off=row.getAsJsonArray("offset");String id=row.getAsJsonObject("state").get("Name").getAsString();
                var at=new class_2338(x+off.get(0).getAsInt(),y+off.get(1).getAsInt(),z+off.get(2).getAsInt());
                var value=state(id);w.method_8652(at,value,3);cells.add(new Cell(at,value,id.equals("minecraft:water")));
            }
        }catch(Exception e){random.method_35236(oldRandom,server);throw new IllegalStateException(e);}
        ctx.method_46226(cells.size()==540,"fixture exact raw cell scope");
        var target=new class_2338(x+1,y+2,z+2);var water=state("minecraft:water");var ice=state("minecraft:ice");
        ctx.method_35951(10,()->{
            try{
                checkSource(ctx,w,cells,"initial authored source state changed");
                var biome=w.method_23753(target);
                ctx.method_46226(biome.method_40225(class_5321.method_29179(class_7924.field_41236,class_2960.method_60654("minecraft:snowy_taiga"))),"actual native snowy-taiga holder not mounted");
                ctx.method_46226(!w.method_8419()&&biome.comp_349().method_8705(w,target),"actual cold clear-weather freeze eligibility not found");
                // Exact native private precipitation helper from pinned
                // method branch, not custom ice placement. Demonstrate its
                // stock freeze call executes BEFORE the rain predicate.
                var precipitation=class_3218.class.getDeclaredMethod("method_52370",class_2338.class);precipitation.setAccessible(true);
                precipitation.invoke(w,target);
                ctx.method_46226(w.method_8320(target).equals(ice),"actual native helper did not freeze authored exposed source in clear skies");
                w.method_8652(target,water,3);checkSource(ctx,w,cells,"source restoration differs");
                ctx.method_46226(random.method_20763()==0&&w.method_8450().method_8356(class_1928.field_19399)==0,"actual random tick policy missing");
                for(int k=0;k<512;k++)w.method_18203(chunk,w.method_8450().method_8356(class_1928.field_19399));
                checkSource(ctx,w,cells,"zero-random native chunk ticking changed a source");
            }catch(Exception e){random.method_35236(oldRandom,server);throw new IllegalStateException(e);}
        });
        ctx.method_35951(60,()->{
            try{
                checkSource(ctx,w,cells,"actual server tick window altered authored source");
                ctx.method_46226(!w.method_8419()&&random.method_20763()==0,"native climate fence no longer current");
                System.out.println("ORIGINS_RIMEWOOD_CLIMATE {\"fixtureSourceWater\":108,\"actualColdBiome\":true,\"actualClearWeatherFreeze\":true,\"zeroRandomTickChunkCalls\":512,\"laterNativeTickWindow\":50,\"allSourcesRetained\":true,\"runtimeActivation\":false}");
                ctx.method_36036();
            }finally{random.method_35236(oldRandom,server);}
        });
    }
}
