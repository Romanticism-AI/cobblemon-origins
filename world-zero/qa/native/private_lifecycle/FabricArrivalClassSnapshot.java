package origins.qa.lifecycle;

import java.util.Objects;
import java.util.Optional;
import java.util.OptionalInt;
import net.minecraft.class_1937;
import net.minecraft.class_269;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_3244;
import net.minecraft.class_9015;
import net.minecraft.server.MinecraftServer;
import static origins.qa.lifecycle.ArrivalClassSnapshot.*;

/** Typed read-only candidate. No listener, flow invocation, packet handling, or journal output. */
final class FabricArrivalClassSnapshot {
    interface Admission {
        /** Query independently proved, still-current private lifecycle state. No packet, scoreboard or client claims. */
        Session current(MinecraftServer server,class_3218 world,class_3222 player,class_3244 handler,int elapsedTick);
    }
    private final MinecraftServer ownedServer;
    private final Admission admission;

    private FabricArrivalClassSnapshot(MinecraftServer instance,Admission admission) {
        this.ownedServer=instance;
        this.admission=admission;
    }
    static FabricArrivalClassSnapshot candidateOnly(boolean armed,MinecraftServer instance,Admission admission) {
        return armed?new FabricArrivalClassSnapshot(Objects.requireNonNull(instance),Objects.requireNonNull(admission))
                :new FabricArrivalClassSnapshot(null,null);
    }
    Optional<Snapshot> read(Scope window,int elapsedTick,class_3218 world,class_3222 actor) {
        if(admission==null || window==null || elapsedTick<0) return Optional.empty();
        try {
            var pre=frame(world,actor,elapsedTick);
            if(pre==null) return Optional.empty();
            var scoreboard=world.method_8428();
            var owned=(class_9015)actor; // The exact native ScoreHolder (no UUID/name export).
            var armed=class_9015.method_55422("#armed");
            var facts=new Scores(readExisting(scoreboard,owned,"owz_realm"),
                readExisting(scoreboard,owned,"owz_entry_safe"),readExisting(scoreboard,owned,"owpa_home"),
                readExisting(scoreboard,owned,"owzp_class"),readExisting(scoreboard,owned,"owzp_lv"),
                readExisting(scoreboard,owned,"owpa_slot1"),readExisting(scoreboard,armed,"owca_gate"),
                readExisting(scoreboard,armed,"owpa_gate"));
            return sample(window,elapsedTick,pre,facts,frame(world,actor,elapsedTick));
        } catch(RuntimeException | LinkageError unavailable) { return Optional.empty(); }
    }
    private static OptionalInt readExisting(class_269 board,class_9015 holder,String name) {
        var objective=board.method_1170(name);
        if(objective==null) return OptionalInt.empty();
        var value=board.method_55430(holder,objective);
        return value==null?OptionalInt.empty():OptionalInt.of(value.method_55397());
    }
    private Frame frame(class_3218 world,class_3222 actor,int elapsedTick) {
        if(world==null || actor==null || world.method_8503()!=ownedServer || !ownedServer.method_18854()
                || !ownedServer.method_3860() || !ownedServer.method_3828() || !ownedServer.method_43500()
                || ownedServer.method_3724() || ownedServer.method_3780()!=elapsedTick
                || !world.method_27983().equals(class_1937.field_25179) || actor.method_37908()!=world
                || ownedServer.method_3760().method_14602(actor.method_5667())!=actor
                || actor.method_31481() || !actor.method_5805() || actor.field_13974.method_14257().method_8379()!=2)
            return null;
        var handler=actor.field_13987;
        if(handler==null || handler.method_32311()!=actor) return null;
        var session=admission.current(ownedServer,world,actor,handler,elapsedTick);
        if(session==null || ownedServer.method_3780()!=elapsedTick || actor.method_37908()!=world
                || actor.field_13987!=handler) return null;
        double x=actor.method_23317(),y=actor.method_23318(),z=actor.method_23321();
        if(!Double.isFinite(x) || !Double.isFinite(y) || !Double.isFinite(z)
                || world.method_14178().method_21730(((int)Math.floor(x))>>4,((int)Math.floor(z))>>4)==null) return null;
        return new Frame(ownedServer,world,actor,handler,elapsedTick,world.method_8510(),session,new Feet(x,y,z),true);
    }
}
