import com.mojang.brigadier.CommandDispatcher;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import com.google.gson.JsonParser;
import com.google.gson.JsonElement;
import java.io.InputStreamReader;
import java.lang.reflect.InvocationTargetException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.zip.ZipFile;

public class VanillaPackAudit {
    public static void main(String... args) throws Exception {
        // Official Mojang server mappings for 1.21.1. The runner pins the exact
        // JAR so these identifiers never silently resolve under a different version.
        Class.forName("ab").getMethod("a").invoke(null);  // SharedConstants.tryDetectVersion
        Class.forName("akt").getMethod("a").invoke(null); // Bootstrap.bootStrap
        Class<?> lookupClass = Class.forName("jo$a"); // HolderLookup.Provider
        Object lookup = Class.forName("pd").getMethod("a").invoke(null); // VanillaRegistries.createLookup

        Class<?> commands = Class.forName("eu"); // Commands
        Class<?> selection = Class.forName("eu$a"); // Commands.CommandSelection
        Class<?> contextClass = Class.forName("ep"); // CommandBuildContext
        Object context = commands.getMethod("a", lookupClass).invoke(null, lookup); // createValidationContext
        Object cmd = commands.getConstructor(selection, contextClass).newInstance(selection.getField("b").get(null), context);
        Object dispatcher = commands.getMethod("a").invoke(cmd); // getDispatcher

        // Server uses permission level 2 for datapack functions by default.
        // Only the parser is invoked; none of the commands is executed.
        Class<?> stack = Class.forName("et"); // CommandSourceStack
        var source = java.util.Arrays.stream(stack.getConstructors())
            .filter(c -> c.getParameterCount() == 9).findFirst().orElseThrow()
            .newInstance(null, null, null, null, 2, "offline-audit", null, null, null);
        Class<?> resource = Class.forName("akr"); // ResourceLocation
        var idMethod = resource.getMethod("a", String.class, String.class); // fromNamespaceAndPath
        var parser = Class.forName("ig").getMethod("a", resource, CommandDispatcher.class,
            Class.forName("ev"), List.class); // CommandFunction.fromLines

        // Negative controls: the engine must reject an unknown command and block.
        for (String invalid : List.of("not_a_minecraft_command", "setblock 0 100 0 minecraft:missing_fixture_block")) {
            try {
                parser.invoke(null, idMethod.invoke(null, "origins_zero", "audit/negative"), dispatcher, source,
                    List.of(invalid));
                throw new IllegalStateException("Unexpectedly accepted: " + invalid);
            } catch (InvocationTargetException rejected) {
                if (!(rejected.getCause() instanceof IllegalArgumentException)) throw rejected;
            }
        }

        @SuppressWarnings("unchecked")
        var ops = (DynamicOps<JsonElement>) Class.forName("akp")
            .getMethod("a", DynamicOps.class, lookupClass).invoke(null, JsonOps.INSTANCE, lookup); // RegistryOps.create
        var presetCodec = (Codec<?>) Class.forName("ejg").getField("a").get(null); // WorldPreset.DIRECT_CODEC
        var advancementCodec = (Codec<?>) Class.forName("af").getField("a").get(null); // Advancement.CODEC
        int files = 0, bad = 0, lines = 0, advancements = 0;
        for (int packIndex = 0; packIndex < args.length; packIndex++) {
            try (var z = new ZipFile(args[packIndex])) {
                if (packIndex == 0) {
                    try (var input = new InputStreamReader(z.getInputStream(
                        z.getEntry("data/origins_zero/worldgen/world_preset/void.json")), StandardCharsets.UTF_8)) {
                        presetCodec.parse(ops, JsonParser.parseReader(input)).getOrThrow();
                        System.out.println("World preset decoded with the Minecraft 1.21.1 registry.");
                    }
                }
                for (var entry : z.stream().filter(e -> e.getName().matches(
                    "data/[a-z0-9_.-]+/advancement/.*[.]json")).toList()) {
                    try (var in = new InputStreamReader(z.getInputStream(entry), StandardCharsets.UTF_8)) {
                        advancementCodec.parse(ops, JsonParser.parseReader(in)).getOrThrow();
                        advancements++;
                    } catch (RuntimeException e) {
                        ++bad;
                        System.out.println(args[packIndex] + ":" + entry.getName() + ": " + e);
                    }
                }
                for (var entry : z.stream().filter(e -> e.getName().endsWith(".mcfunction")).toList()) {
                    var path = entry.getName().split("/", 4);
                    if (path.length != 4 || !path[0].equals("data") || !path[2].equals("function")) {
                        throw new IllegalArgumentException("Misplaced function: " + entry.getName());
                    }
                    var id = idMethod.invoke(null, path[1],
                        path[3].substring(0, path[3].length() - ".mcfunction".length()));
                    try (var in = z.getInputStream(entry)) {
                        var commandsInFile = new String(in.readAllBytes(), StandardCharsets.UTF_8).lines().toList();
                        lines += commandsInFile.size();
                        try {
                            parser.invoke(null, id, dispatcher, source, commandsInFile);
                        } catch (InvocationTargetException e) {
                            ++bad;
                            System.out.println(args[packIndex] + ":" + entry.getName() + ": " + e.getCause());
                        }
                    }
                    ++files;
                }
            }
        }
        System.out.printf("Parsed %d function files, %d lines, %d advancement files; rejected %d%n", files, lines, advancements, bad);
        if (files==0 || bad!=0) System.exit(1);
    }
}
