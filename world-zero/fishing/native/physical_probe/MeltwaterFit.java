package origins.fishing.qa;

import com.cobblemon.mod.common.api.pokemon.PokemonProperties;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Set;
import net.fabricmc.api.DedicatedServerModInitializer;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerTickEvents;
import net.fabricmc.fabric.api.event.lifecycle.v1.ServerLifecycleEvents;
import net.minecraft.server.MinecraftServer;
import net.minecraft.class_2338;
import net.minecraft.class_238;
import net.minecraft.class_2680;
import net.minecraft.class_2960;
import net.minecraft.class_3218;
import net.minecraft.class_2246;
import net.minecraft.class_2248;

/** QA-only server sidecar; excluded from all ordinary builds. No player/rod ingress. */
public final class MeltwaterFit implements DedicatedServerModInitializer {
    static final Path ARM=Path.of("meltwater-fit-one-shot.arm");
    static final String TOKEN="865e/a73d F005 Lower Meltwater Pocket native physical QA only";
    static final String LOG="ORIGINS_MELTWATER_FIT";
    static final double X=-1286.5,Y=104,Z=-440.5;
    static final int TICKS=24;
    static final class_238 ENVELOPE=new class_238(X-.45,Y,Z-.45,X+.45,Y+1.40,Z+.45);
    static final class_238 LOCAL=new class_238(X-3,Y-2,Z-3,X+3,Y+3,Z+3);
    static final class_2960 ID=class_2960.method_60655("cobblemon","psyduck");
    static final Set<Cell> CELLS=Set.of(new Cell(-1288,-442),new Cell(-1287,-442),
         new Cell(-1288,-441),new Cell(-1287,-441),new Cell(-1286,-441));
    record Cell(int x,int z) {}
    private boolean consumed;
    private PokemonEntity specimen;
    private int age, wet;
    @Override public void onInitializeServer() {
        if(!Boolean.getBoolean("origins.qa.meltwater.fit")) return;
        ServerTickEvents.END_SERVER_TICK.register(this::tick);
        ServerLifecycleEvents.SERVER_STOPPING.register(server->drop());
    }
    void tick(MinecraftServer server) {
        if(consumed && specimen==null) return;
        if(!consumed && !Files.exists(ARM,java.nio.file.LinkOption.NOFOLLOW_LINKS)) return;
        try {
            var w=server.method_30002();
            need(server.method_18854() && server.method_3828() && server.method_3788()==0
               && w!=null && geometry(w),"INVALID_EMPTY_WET_ENVIRONMENT");
            if(!consumed) {
                consumed=true;
                need(!Files.isSymbolicLink(ARM) && Files.isRegularFile(ARM)
                    && Files.size(ARM)<128,"INVALID_ARM_FILE");
                var token=Files.readString(ARM);
                Files.delete(ARM);
                need(TOKEN.equals(token),"INVALID_ARM_TOKEN");
                var species=PokemonSpecies.getByIdentifier(ID);
                need(species!=null && ID.equals(species.getResourceIdentifier()),"NO_F005_REGISTRY");
                need(w.method_8333(null,ENVELOPE,e->!e.method_31481()).isEmpty()
                    && found(w).isEmpty(),"ALREADY_OCCUPIED");
                String tag="cobblemon:psyduck level=3 uncatchable";
                var e=PokemonProperties.Companion.parse(tag).createEntity(w);
                e.method_5977(true); // physical fit only; no natural AI/pathing claim
                e.method_5762(0,0,0);
                e.method_5814(X,Y,Z);
                e.method_5875(true); // no-gravity fixture, only observe the anchored fit
                need(identity(e) && contained(e.method_5829()) && w.method_8587(e,e.method_5829()),"NATIVE_COLLISION_OR_IDENTITY");
                specimen=e;
                need(w.method_8649(e),"NATIVE_INSERTION_REFUSED");
                var b=e.method_5829();
                print("SPAWNED species="+ID+" form="+e.getForm().getName()+" width="+(b.field_1320-b.field_1323)
                     +" height="+(b.field_1325-b.field_1322)+" fixed="+X+","+Y+","+Z+" uncatchable=true unowned=true");
            } else {
                var excess=found(w);
                need(identity(specimen) && contained(specimen.method_5829()) && w.method_8587(specimen,specimen.method_5829())
                    && excess.size()==1 && excess.getFirst()==specimen,"DRIFT_IDENTITY_OR_DUPLICATE");
                age++;
                if(specimen.method_5799()) wet++;
                if(age==TICKS) {
                    need(wet==TICKS,"WATER_NOT_OBSERVED_FULL_WINDOW");
                    drop();
                    need(found(w).isEmpty(),"CLEANUP_NOT_EMPTY");
                    print("PASS ticks="+age+" touchingWaterTicks="+wet+" maxLocalPokemon=1 cleanup=empty");
                }
            }
        } catch(Exception | LinkageError e) {
            consumed=true;
            try { Files.deleteIfExists(ARM); } catch(Exception ignored) {}
            drop();
            print("REFUSED "+e.getMessage());
        }
    }
    private static boolean identity(PokemonEntity e) {
        var p=e.getPokemon();
        return !e.method_31481() && ID.equals(p.getSpecies().getResourceIdentifier())
            && e.getForm()==p.getSpecies().getStandardForm() && p.getLevel()==3 && e.isUncatchable()
            && !e.isBattleClone() && e.getBattleId()==null && p.getOwnerUUID()==null && p.getOriginalTrainer()==null;
    }
    static boolean contained(class_238 b) {
        return b.field_1323>=ENVELOPE.field_1323 && b.field_1320<=ENVELOPE.field_1320
            && b.field_1321>=ENVELOPE.field_1321 && b.field_1324<=ENVELOPE.field_1324
            && b.field_1322>=Y && b.field_1325<=Y+1.4 && b.field_1320>b.field_1323 && b.field_1325>b.field_1322;
    }
    private static java.util.List<net.minecraft.class_1297> found(class_3218 w) {
        return w.method_8333(null,LOCAL,e->e instanceof PokemonEntity && !e.method_31481());
    }
    private void drop() {
        if(specimen!=null) {
            specimen.method_31472(); // discard, not kill/death/drop
            specimen=null;
        }
    }
    private static boolean geometry(class_3218 w) {
        for(int x=(-1290)>>4;x<=(-1283)>>4;x++)
            for(int z=(-444)>>4;z<=(-437)>>4;z++)
                if(w.method_14178().method_21730(x,z)==null) return false;
        for(var c:CELLS) {
            var src=block(w,c.x,104,c.z);
            if(!is(src,class_2246.field_10382) || !src.method_26227().method_15771()
               || !is(block(w,c.x,103,c.z),class_2246.field_10340)
               || !is(block(w,c.x,105,c.z),class_2246.field_10124)
               || !is(block(w,c.x,106,c.z),class_2246.field_10124)) return false;
            for(int[] n:new int[][]{{1,0},{-1,0},{0,1},{0,-1}})
                if(!CELLS.contains(new Cell(c.x+n[0],c.z+n[1]))
                    && !is(block(w,c.x+n[0],104,c.z+n[1]),class_2246.field_27165)) return false;
        }
        return true;
    }
    private static class_2680 block(class_3218 w,int x,int y,int z) {
        var c=w.method_14178().method_21730(x>>4,z>>4);
        return c==null?null:c.method_8320(new class_2338(x,y,z));
    }
    private static boolean is(class_2680 s,class_2248 block) {
        return s!=null && s.method_26204()==block;
    }
    private static void need(boolean b,String why) { if(!b) throw new IllegalStateException(why); }
    private static void print(String s) { System.out.println(LOG+" "+s); }
}
