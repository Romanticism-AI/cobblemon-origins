package origins;

import java.util.*;
import net.minecraft.entity.EntityType;
import net.minecraft.entity.decoration.DisplayEntity.ItemDisplayEntity;
import net.minecraft.network.packet.s2c.play.*;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.util.math.Vec3d;
import origins.EquipmentCatalog.Piece;
import static origins.Adventure.check;

/** A private, short-lived item display. Never added to a chunk, inventory or save. */
final class Showcase {
    private record View(int id,int start,float yaw) {}
    private static final Map<UUID,View> views=new HashMap<>();

    static void forget(ServerPlayerEntity player) { views.remove(player.getUuid()); }
    static void close(ServerPlayerEntity player) {
        var old=views.remove(player.getUuid());
        if (old!=null) player.networkHandler.sendPacket(new EntitiesDestroyS2CPacket(old.id()));
    }

    static String open(ServerPlayerEntity player,Piece piece) {
        var world=player.getServerWorld();
        var pos=player.getEyePos().add(player.getRotationVector().multiply(2.3));
        var display=new ItemDisplayEntity(EntityType.ITEM_DISPLAY,world);
        var item=Workshop.stack(piece,player.getRegistryManager());
        check(display.getStackReference(0).set(item),"No se pudo mostrar el diseño");
        var values=display.getDataTracker().getChangedEntries();
        check(values!=null && !values.isEmpty(),"Faltan datos del modelo");
        close(player);
        float yaw=player.getYaw()+180;
        var view=new View(display.getId(),player.getServer().getTicks(),yaw);
        views.put(player.getUuid(),view);
        player.networkHandler.sendPacket(new EntitySpawnS2CPacket(view.id(),display.getUuid(),pos.x,pos.y,pos.z,
                0,yaw,EntityType.ITEM_DISPLAY,0,Vec3d.ZERO,yaw));
        player.networkHandler.sendPacket(new EntityTrackerUpdateS2CPacket(view.id(),values));
        return piece.name()+" · Vista privada durante 8 s · /origins cerrar";
    }

    static void tick(MinecraftServer server) {
        if (views.isEmpty() || server.getTicks()%3!=0) return;
        for (var p:server.getPlayerManager().getPlayerList()) {
            var view=views.get(p.getUuid());
            if (view==null) continue;
            int age=server.getTicks()-view.start();
            if (!p.isAlive() || age>=160) close(p);
            else p.networkHandler.sendPacket(new EntityS2CPacket.Rotate(view.id(),
                    (byte)(view.yaw()*256/360+age*256/160),(byte)0,false));
        }
    }
}
