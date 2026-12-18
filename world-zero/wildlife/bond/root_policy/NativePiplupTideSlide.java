package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.Objects;
import java.util.Set;
import java.util.UUID;
import net.minecraft.class_1934;
import net.minecraft.class_2338;
import net.minecraft.class_2350;
import net.minecraft.class_238;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.TideSlidePolicy.*;

/** Package-private, not an installed or authorised player ability. */
final class NativePiplupTideSlide {
    private static final String DESIGN="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    private static final Set<String> FLOOR=Set.of("minecraft:stone","minecraft:andesite","minecraft:polished_andesite",
        "minecraft:cobblestone","minecraft:stone_bricks","minecraft:calcite","minecraft:tuff","minecraft:packed_mud",
        "minecraft:basalt","minecraft:polished_basalt","minecraft:deepslate");
    record Lease(Object exactRoom,Box signedLeash) {}
    interface Host {
        /** Trusted authority for actual live realm/room, no root, knockback, mount, fall,
            teleport correction, cast lock, or other movement control. Never derived from client claims. */
        Lease current(MinecraftServer server,class_3218 world,class_3222 owner,int tick);
        /**
         * Main-thread compare-and-commit; independently confirm this exact current lease, position,
         * tick and no root/control before the native position write. No delayed command, velocity,
         * immunity, threat reset or packet authority. A false result promises no position write.
         * No such host/writer is installed by this source.
         */
        boolean commit(MinecraftServer server,class_3218 world,class_3222 owner,int tick,
                       Object exactRoom,V expected,V destination);
    }
    private final NativeRootBondEligibility eligibility;
    private final MinecraftServer server;
    private final UUID exactAccount;
    private final Host host;
    private final TideSlidePolicy state;
    private NativePiplupTideSlide(NativeRootBondEligibility eligibility,MinecraftServer server,UUID exactAccount,Host host) {
        this.eligibility=eligibility;this.server=server;this.exactAccount=exactAccount;this.host=host;
        state=new TideSlidePolicy(host!=null);
    }
    static NativePiplupTideSlide candidateOnly(boolean enabled,MinecraftServer server,UUID account,
            Path roots,Path exactStageII,NativeRootBondEligibility.PrivateAdmission admit,Host host) throws IOException {
        if(!enabled)return new NativePiplupTideSlide(null,null,null,null);
        if(server==null||account==null||account.equals(new UUID(0L,0L))||exactStageII==null||host==null)
            throw new IllegalArgumentException("missing exact private Tide Slide scope");
        if(!DESIGN.equals(RootBondPolicy.digest(exactStageII)))throw new IOException("unreviewed F017 Stage II");
        return new NativePiplupTideSlide(NativeRootBondEligibility.candidateOnly(true,server,roots,admit),server,account,host);
    }
    static boolean f017(Decision decision,PlayerClass role,Read read){
        return decision!=null&&decision.reason()==Reason.BASE_ELIGIBLE&&"F017".equals(decision.family())
            &&role==PlayerClass.HUNTER&&read!=null&&"cobblemon:piplup".equals(read.species());
    }
    private Frame frame(class_3218 world,class_3222 owner,int tick,UUID pokemon){
        if(host==null||world==null||owner==null||!exactAccount.equals(owner.method_5667())
            ||!server.method_18854()||server.method_3780()!=tick||!owner.method_24828()||owner.method_5765()
            ||owner.method_5799()||owner.field_13974.method_14257()!=class_1934.field_9216)return null;
        var lease=host.current(server,world,owner,tick);
        var seen=eligibility.observe(world,owner,tick,pokemon);
        if(!f017(seen.decision(),seen.role(),seen.ownership())||lease==null||lease.exactRoom()==null
            ||lease.signedLeash()==null||!sameLease(lease,host.current(server,world,owner,tick)))return null;
        var v=owner.method_19538();
        var b=owner.method_5829();
        return new Frame(seen.ownership(),lease.exactRoom(),lease.signedLeash(),new V(v.method_10216(),v.method_10214(),v.method_10215()),
            owner.method_36454(),new Box(b.field_1323,b.field_1322,b.field_1321,b.field_1320,b.field_1325,b.field_1324));
    }
    private static boolean sameLease(Lease x,Lease y){
        return y!=null&&x.exactRoom()==y.exactRoom()&&Objects.equals(x.signedLeash(),y.signedLeash());
    }
    Result begin(long id,class_3218 world,class_3222 owner,int tick,UUID pokemon,Input dir){
        if(host==null||!server.method_18854())return Result.OFF;
        try {return state.begin(id,tick,dir,frame(world,owner,tick,pokemon));}
        catch(RuntimeException|LinkageError unavailable){state.revoke();return Result.OFF;}
    }
    Result finish(long id,class_3218 world,class_3222 owner,int tick,UUID pokemon){
        if(host==null||!server.method_18854())return Result.OFF;
        return state.finish(id,tick,new Attempt(){
            public Frame current(){return frame(world,owner,tick,pokemon);}
            public Ground ground(){return nativeGround(world,owner);}
            public boolean commit(Frame expected,TideSlidePolicy.Path result){
                return host.commit(server,world,owner,tick,expected.room(),expected.position(),result.arrival());
            }
        });
    }
    boolean recovering(int tick){
        return host!=null&&server.method_18854()&&server.method_3780()==tick&&state.recovering(tick);
    }
    void revoke(){state.revoke();}
    private static Ground nativeGround(class_3218 world,class_3222 owner){
        return new Ground(){
            public boolean loaded(int x,int z){return world.method_14178().method_21730(x>>4,z>>4)!=null;}
            public boolean drySupport(int x,int y,int z){
                var p=new class_2338(x,y,z);
                var state=world.method_8320(p);
                return state.method_26227().method_15769()&&state.method_26206(world,p,class_2350.field_11036)
                    &&FLOOR.contains(class_7923.field_41175.method_10221(state.method_26204()).toString());
            }
            public boolean dryAir(int x,int y,int z){
                var state=world.method_8320(new class_2338(x,y,z));
                return state.method_26215()&&state.method_26227().method_15769();
            }
            public boolean collisionFree(Box swept){
                var box=new class_238(swept.x0(),swept.y0(),swept.z0(),swept.x1(),swept.y1(),swept.z1());
                var border=world.method_8621();
                return border.method_35317(swept.x0(),swept.z0())&&border.method_35317(swept.x0(),swept.z1())
                    &&border.method_35317(swept.x1(),swept.z0())&&border.method_35317(swept.x1(),swept.z1())
                    &&world.method_8587(owner,box);
            }
        };
    }
}
