package origins.nativeproof;

import java.util.List;

final class GuardianLoadoutSpec {
    record MoveSpec(String id,int pp) {}
    record Target(String species,int nativeLevel,List<MoveSpec> moves) {}
    static Target target(String dungeon) {
        return switch (dungeon) {
            case "moraine" -> new Target("cobblemon:swinub",5,List.of(new MoveSpec("powdersnow",25), new MoveSpec("tackle",35)));
            case "iceglass" -> new Target("cobblemon:snorunt",8,List.of(new MoveSpec("powdersnow",25), new MoveSpec("astonish",15), new MoveSpec("leer",30)));
            case "whiteout" -> new Target("cobblemon:sneasel",10,List.of(new MoveSpec("scratch",35), new MoveSpec("leer",30)));
            case "reedglass" -> new Target("cobblemon:poliwag",5,List.of(new MoveSpec("watergun",25)));
            case "fulgar" -> new Target("cobblemon:magnemite",8,List.of(new MoveSpec("thundershock",30), new MoveSpec("tackle",35)));
            case "thunderhead" -> new Target("cobblemon:luxray",10,List.of(new MoveSpec("thundershock",30), new MoveSpec("tackle",35), new MoveSpec("leer",30)));
            case "cinderline" -> new Target("cobblemon:numel",5,List.of(new MoveSpec("ember",25), new MoveSpec("tackle",35), new MoveSpec("growl",40)));
            case "blackglass" -> new Target("cobblemon:rhyhorn",8,List.of(new MoveSpec("smackdown",15), new MoveSpec("tackle",35), new MoveSpec("tailwhip",30)));
            case "ashencrown" -> new Target("cobblemon:camerupt",10,List.of(new MoveSpec("ember",25), new MoveSpec("tackle",35), new MoveSpec("growl",40)));
            default -> null;
        };
    }
}
