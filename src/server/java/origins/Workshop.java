package origins;

import java.util.*;
import net.minecraft.component.*;
import net.minecraft.component.type.*;
import net.minecraft.item.*;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import origins.EquipmentCatalog.Piece;
import static origins.Adventure.check;
import static origins.OriginsServer.game;

/** Ordinary tradeable equipment. Item metadata is descriptive, never authority for a pact. */
final class Workshop {
    static Piece design(String species) {
        String key = game.bonds().canonical(species);
        return game.gear().pieces().stream().filter(e -> e.species().equals(key)).findFirst().orElseThrow();
    }

    static ItemStack stack(Piece piece) {
        int stage = piece.stage();
        var template = switch (piece.kind()) {
            case "shield" -> Items.SHIELD;
            case "bow" -> Items.BOW;
            case "crossbow" -> Items.CROSSBOW;
            case "gauntlets","chestplate" -> stage==1 ? Items.CHAINMAIL_CHESTPLATE :
                    stage==2 ? Items.IRON_CHESTPLATE : Items.DIAMOND_CHESTPLATE;
            case "cloak","robe" -> Items.LEATHER_CHESTPLATE;
            case "boots" -> Items.LEATHER_BOOTS;
            case "focus_sword","dagger","short_spear","whip","staff","wand" ->
                    stage==1 ? Items.STONE_SWORD : stage==2 ? Items.IRON_SWORD : Items.DIAMOND_SWORD;
            default -> throw new IllegalArgumentException("Tipo sin soporte");
        };
        var stack = template.getDefaultStack();
        var color = switch(stage) { case 1 -> Formatting.GREEN; case 2 -> Formatting.AQUA; default -> Formatting.LIGHT_PURPLE; };
        stack.set(DataComponentTypes.ITEM_NAME,Text.literal(piece.name()).formatted(color));
        stack.set(DataComponentTypes.LORE,new LoreComponent(List.of(
                Text.literal(piece.species()+" · "+piece.role()+" · "+piece.kind()),
                Text.literal(piece.profession()+" · "+piece.material()),
                Text.literal("ORIGINS · Equipo ordinario T"+stage))));
        var data = new NbtCompound();
        data.putString("origins_design",piece.id());
        stack.set(DataComponentTypes.CUSTOM_DATA,NbtComponent.of(data));
        if (template==Items.LEATHER_CHESTPLATE || template==Items.LEATHER_BOOTS) {
            String type = game.bonds().family(piece.family()).types().getFirst();
            int dye = switch(type) {
                case "Water","Ice" -> 0x54BFE3;
                case "Grass","Bug" -> 0x70AC56;
                case "Fire" -> 0xDC5530;
                case "Ghost","Dark" -> 0x55416F;
                case "Rock","Ground" -> 0xBE9354;
                case "Flying" -> 0x4C689B;
                default -> 0xECBBCF;
            };
            stack.set(DataComponentTypes.DYED_COLOR,new DyedColorComponent(dye,false));
        }
        return stack;
    }

    static String craft(ServerPlayerEntity player,String species) {
        var piece=design(species);
        var state=RealmState.of(player.getServer());
        var id=player.getUuid();
        var h=state.hero(id);
        check(state.observed(id,piece.family()),"Estudia antes a un ejemplar de la familia con la mano vacía");
        int slot=player.getInventory().getEmptySlot();
        check(slot>=0,"Libera un espacio de inventario");
        check(h.level()>=piece.stage()*2,"Nivel necesario "+piece.stage()*2);
        var stack=stack(piece);
        var m=h.miner();
        var paid=m.stock().pay(4*piece.stage(),piece.stage());
        state.update(id,current -> current.withMiner(new Adventure.Miner(m.xp(),m.pick(),m.durability(),paid)));
        player.getInventory().setStack(slot,stack);
        player.getInventory().markDirty();
        return piece.name()+" · "+piece.species()+" · Equipo ordinario";
    }
}
