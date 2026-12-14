package origins;

import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import java.util.*;
import java.util.function.Function;
import net.minecraft.server.command.ServerCommandSource;
import net.minecraft.server.network.ServerPlayerEntity;
import net.minecraft.text.*;
import net.minecraft.util.Formatting;
import origins.Adventure.Hero;
import static net.minecraft.server.command.CommandManager.*;
import static origins.OriginsServer.*;
import static origins.Adventure.check;

/** Standard clickable server chat, also usable through plain commands. */
final class SkillMenu {
    private static final Map<String,String> STATS = Map.of("potencia","+1 al daño o curación de clase",
            "temple","+1 bloque de alcance o radio","agilidad","−0,75 s de espera de clase",
            "espiritu","+1 s de duración de los efectos de clase");
    private static final Map<String,String> ACTIONS = Map.of(
            "Warrior","Resiste y golpea a cuatro enemigos cercanos",
            "Rogue","Golpea a corta distancia y acelera",
            "Hunter","Marca y hace más daño a siete bloques o más",
            "Mage","Golpea a un enemigo y a los que lo rodean",
            "Priest","Cura al grupo cercano y regenera al usuario");

    static void register(LiteralArgumentBuilder<ServerCommandSource> root) {
        command(root,"clases",p -> {
            for (String role : BondModel.CLASSES.stream().sorted().toList()) {
                var paths = talents.branches(role);
                p.sendMessage(Text.literal(role+" · "+paths.getFirst().ability()+" · "+ACTIONS.get(role)
                        +"\n"+String.join(" / ",paths.stream().map(Talents.Branch::name).toList())),false);
            }
            return "Elige con /origins rito <reino> <clase>. La elección se conserva.";
        });
        command(root,"rol",RoleCombat::cast);
        command(root,"arbol",p -> show(p,state(p).hero(p.getUuid())));
        command(root,"reserva",p -> {
            var saved=state(p).reserve(p.getUuid());
            for (String s : new TreeSet<>(saved)) link(p,s,"llamar "+s,"Cambiar de compañero");
            return saved.isEmpty()?"Reserva vacía":"Solo el compañero activo modifica tu rol";
        });
        command(root,"descansar",p -> {
            state(p).switchTo(p.getUuid(),null);
            return "Compañero en reserva. Usa /origins reserva para recuperarlo";
        });
        command(root,"evolucionar",p -> {
            var h=state(p).hero(p.getUuid());
            var next=game.evolve(h);
            return "Evolución a "+next.bond().species()+". Se reasignan los puntos de especie. "
                    +"El límite puede cambiar y el vínculo excedente se pierde. Confirma con /origins evolucionar confirmar";
        });
        root.then(literal("evolucionar").then(literal("confirmar").executes(c -> {
            var p = c.getSource().getPlayerOrThrow();
            return tell(p,() -> summary(state(p).update(p.getUuid(),game::evolve)));
        })));
        command(root,"reiniciar",p -> "Reiniciar cuesta 3 minerales. Conservas la técnica y las reservas. Usa /origins reiniciar confirmar");
        root.then(literal("reiniciar").then(literal("confirmar").executes(c -> {
            var p = c.getSource().getPlayerOrThrow();
            return tell(p,() -> show(p,state(p).update(p.getUuid(),talents::reset)));
        })));
        root.then(literal("llamar").then(argument("especie",StringArgumentType.word()).executes(c -> {
            var p=c.getSource().getPlayerOrThrow();
            return tell(p,() -> summary(state(p).switchTo(p.getUuid(),StringArgumentType.getString(c,"especie"))));
        })));
        for (String verb : List.of("equipo","fabricar")) root.then(literal(verb).then(argument("especie",StringArgumentType.word()).suggests((c,b) -> {
            game.gear().pieces().stream().map(EquipmentCatalog.Piece::species)
                    .filter(s -> s.toLowerCase(Locale.ROOT).startsWith(b.getRemainingLowerCase())).forEach(b::suggest);
            return b.buildFuture();
        }).executes(c -> {
            var p=c.getSource().getPlayerOrThrow();
            return tell(p,() -> {
                var species=game.bonds().canonical(StringArgumentType.getString(c,"especie"));
                if (verb.equals("fabricar")) return Workshop.craft(p,species);
                var piece=Workshop.design(species);
                return species+" · "+piece.name()+" · "+piece.kind()+" · "+piece.role()+"\n"+piece.visual()
                        +"\n"+piece.profession()+" · "+piece.material()+" · Nv. "+(piece.stage()*2)+" · "+(piece.stage()*4)+" Q"+piece.stage();
            });
        })));
        var learn=literal("talento");
        for (String group : List.of("atributo","rol","vinculo","maestria")) {
            var keys = new LinkedHashSet<String>();
            if (group.equals("atributo") || group.equals("maestria")) keys.addAll(Talents.ATTRIBUTES);
            else if (group.equals("vinculo")) keys.addAll(Talents.NODES);
            else for (var role : BondModel.CLASSES) talents.branches(role).forEach(b -> keys.add(b.key()));
            var branch=literal(group);
            for (String key : keys) branch.then(literal(key).executes(c -> {
                var p=c.getSource().getPlayerOrThrow();
                return tell(p,() -> show(p,state(p).update(p.getUuid(),h -> talents.spend(h,group,key))));
            }));
            learn.then(branch);
        }
        root.then(learn);
    }
    private static RealmState state(ServerPlayerEntity p) { return RealmState.of(p.getServer()); }
    private static void command(LiteralArgumentBuilder<ServerCommandSource> root,String key,Function<ServerPlayerEntity,String> action) {
        root.then(literal(key).executes(c -> {
            var p=c.getSource().getPlayerOrThrow();
            return tell(p,() -> action.apply(p));
        }));
    }
    private static void link(ServerPlayerEntity p,String title,String command,String hint) {
        var text=Text.literal("["+title+"]").formatted(Formatting.AQUA).styled(s -> s
                .withClickEvent(new ClickEvent(ClickEvent.Action.RUN_COMMAND,"/origins "+command))
                .withHoverEvent(new HoverEvent(HoverEvent.Action.SHOW_TEXT,Text.literal(hint+"\n/origins "+command))));
        p.sendMessage(text,false);
    }
    private static String hint(List<String> effects) {
        return String.join("\n",effects.stream().map(e -> e+" · "+Talents.EFFECTS.get(e)).toList());
    }
    static String show(ServerPlayerEntity p,Hero h) {
        var t=h.training();
        String role=h.profile().role();
        p.sendMessage(Text.literal(role+" · Nv. "+h.level()+" · "+ACTIONS.get(role)).formatted(Formatting.GOLD),false);
        for (var b : talents.branches(role)) link(p,b.name()+" "+Collections.frequency(t.roles(),b.key())+"/3 · "
                +String.join(" → ",b.effects()),"talento rol "+b.key(),hint(b.effects()));
        for (String a : Talents.ATTRIBUTES)
            link(p,a+" "+t.rank(a)+"/3 · "+STATS.get(a),"talento atributo "+a,STATS.get(a));
        if (!t.mastery().isEmpty()) p.sendMessage(Text.literal(Talents.MASTERY.get(t.mastery())),false);
        else if (h.level()>=7) for (String a : Talents.ATTRIBUTES) {
            if (t.rank(a)==3) link(p,Talents.MASTERY.get(a),"talento maestria "+a,"Elige una única maestría");
        }
        if (h.bond()!=null) {
            var tree=talents.tree(h.bond().species());
            var path=h.bond().path();
            p.sendMessage(Text.literal(tree.species()+" · "+h.bond().basisPoints()/100+"% · "+
                    (Talents.active(h)?"modifica /origins rol":"sin modificadores activos")).formatted(Formatting.GOLD),false);
            if (!h.learned()) link(p,"10% · "+game.bonds().family(tree.family()).signature(),"aprender","Desbloquea la técnica y ambas sendas");
            for (String key : List.of("alba","ocaso")) {
                var effects=tree.fork(key);
                String label=key+" "+Collections.frequency(path,key)+"/2 · 25% "+effects.getFirst()+" → 50% "+effects.getLast();
                if (path.isEmpty() || path.getFirst().equals(key)) link(p,label,"talento vinculo "+key,hint(effects));
                else p.sendMessage(Text.literal(label+" · excluida").formatted(Formatting.GRAY),false);
            }
            link(p,"62% Dominio · +1 potencia","talento vinculo dominio","Requiere rango 2 de la senda elegida");
            link(p,"94% Resonancia · +2 s","talento vinculo resonancia","Requiere Dominio");
            link(p,"100% Plenitud · combina sendas","talento vinculo plenitud","Suma el primer efecto de la otra senda y resta 1 s de espera");
        }
        return "Libres · rol "+Talents.roleFree(h)+" · atributos "+Talents.statsFree(h)+" · vínculo "+Talents.linkFree(h)
                +" · /origins rol · /origins tecnica";
    }
}
