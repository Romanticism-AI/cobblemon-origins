package origins;

import java.util.*;
import net.minecraft.component.*;
import net.minecraft.component.type.*;
import net.minecraft.item.*;
import net.minecraft.registry.*;
import net.minecraft.util.Identifier;
import net.minecraft.item.trim.ArmorTrim;
import net.minecraft.nbt.NbtCompound;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.Text;
import net.minecraft.util.Formatting;
import origins.EquipmentCatalog.Piece;
import static origins.Adventure.check;
import static origins.OriginsServer.game;

/** Ordinary tradeable equipment. Item metadata is descriptive, never authority for a pact. */
final class Workshop {
    private record Style(int model,int dye) {}
    private static final Map<String,Style> styles=new HashMap<>();
    static void load() throws java.io.IOException {
        styles.clear();
        var ids=new HashSet<Integer>();
        for (var row : Tables.rows(Tables.bundled("models.tsv"),"design model dye")) {
            var style=new Style(Integer.parseInt(row[1]),Integer.parseInt(row[2],16));
            check(ids.add(style.model()) && styles.put(row[0],style)==null,"Diseño duplicado");
        }
        for (var piece:game.gear().pieces()) check(styles.containsKey(piece.id()),"Diseño ausente "+piece.id());
    }

    static Piece design(String species) {
        String key = game.bonds().canonical(species);
        return game.gear().pieces().stream().filter(e -> e.species().equals(key)).findFirst().orElseThrow();
    }

    static ItemStack stack(Piece piece,DynamicRegistryManager registries) {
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
        var style=styles.get(piece.id());
        stack.set(DataComponentTypes.CUSTOM_MODEL_DATA,new CustomModelDataComponent(style.model()));
        if (template==Items.LEATHER_CHESTPLATE || template==Items.LEATHER_BOOTS)
            stack.set(DataComponentTypes.DYED_COLOR,new DyedColorComponent(style.dye(),false));
        if (template instanceof ArmorItem) {
            var pattern=registries.get(RegistryKeys.TRIM_PATTERN).getEntry(Identifier.of("origins_rpg",piece.id()));
            var material=registries.get(RegistryKeys.TRIM_MATERIAL).getEntry(Identifier.ofVanilla("quartz"));
            check(pattern.isPresent() && material.isPresent(),"Falta el patrón de armadura "+piece.id());
            stack.set(DataComponentTypes.TRIM,new ArmorTrim(material.get(),pattern.get(),false));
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
        var stack=stack(piece,player.getRegistryManager());
        var m=h.miner();
        var paid=m.stock().pay(4*piece.stage(),piece.stage());
        state.update(id,current -> current.withMiner(new Adventure.Miner(m.xp(),m.pick(),m.durability(),paid)));
        player.getInventory().setStack(slot,stack);
        player.getInventory().markDirty();
        return piece.name()+" · "+piece.species()+" · Equipo ordinario";
    }
}
