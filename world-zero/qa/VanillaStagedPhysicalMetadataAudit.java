import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Arrays;

/** Independent exact offline staged metadata mode; never starts a Minecraft server. */
public class VanillaStagedPhysicalMetadataAudit {
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        if (args.length != 5) throw new IllegalArgumentException("level.dat x y z ordered-disabled-pack-list");
        List<String> disabled=Files.readAllLines(Path.of(args[4]));
        if (disabled.size()!=33 || disabled.stream().distinct().count()!=33 || disabled.stream().anyMatch(s->!s.startsWith("file/") || !s.endsWith(".zip")))
            throw new IllegalStateException("Require exact ordered 33 disabled names");
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var accounting=Class.forName("uk");
        Object limited=accounting.getMethod("a",long.class).invoke(null,4*1024*1024L);
        Object nbt=Class.forName("uo").getMethod("a",Path.class,accounting).invoke(null,Path.of(args[0]),limited);
        var compound=Class.forName("ub");var sub=compound.getMethod("p",String.class);var integer=compound.getMethod("h",String.class);
        Object data=sub.invoke(nbt,"Data");
        for(int i=0;i<3;i++) if((int)integer.invoke(data,"Spawn"+"XYZ".charAt(i))!=Integer.parseInt(args[i+1])) throw new IllegalStateException("Unexpected spawn");
        if((int)integer.invoke(data,"DataVersion")!=3955 || (int)integer.invoke(data,"GameType")!=2) throw new IllegalStateException("Unexpected version/game mode");
        var rawNbtOps=(DynamicOps<Object>)Class.forName("up").getField("a").get(null);
        Class<?> provider=Class.forName("jo$a");Object lookup=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<Object>)Class.forName("akp").getMethod("a",DynamicOps.class,provider).invoke(null,rawNbtOps,lookup);
        var worldCodec=(Codec<Object>)Class.forName("dzu").getField("a").get(null);
        worldCodec.parse(ops,sub.invoke(data,"WorldGenSettings")).getOrThrow();
        // Pinned 1.21.1 DataPackConfig class, verified by native codec itself;
        // do not infer enabled/disabled from the Python serializer alone.
        Class<?> config=Class.forName("dck");
        var codecs=Arrays.stream(config.getDeclaredFields()).filter(f->Modifier.isStatic(f.getModifiers()) && Codec.class.isAssignableFrom(f.getType())).toList();
        if(codecs.size()!=1)throw new IllegalStateException("Unexpected DataPackConfig codec ABI");
        var codecField=codecs.getFirst();codecField.setAccessible(true);var configCodec=(Codec<Object>)codecField.get(null);
        Object original=sub.invoke(data,"DataPacks");Object decoded=configCodec.parse(rawNbtOps,original).getOrThrow();
        Object roundtrip=configCodec.encodeStart(rawNbtOps,decoded).getOrThrow();
        if(!roundtrip.equals(original))throw new IllegalStateException("Native DataPackConfig roundtrip changed staged list");
        var lists=new ArrayList<List<?>>();
        for(var field:config.getDeclaredFields()) if(!Modifier.isStatic(field.getModifiers()) && List.class.isAssignableFrom(field.getType())) {
            field.setAccessible(true);lists.add((List<?>)field.get(decoded));
        }
        if(lists.size()!=2 || !lists.contains(List.of("vanilla")) || !lists.contains(disabled))throw new IllegalStateException("Native decoded list differs from reviewed vanilla-only/33 disabled set");
        System.out.println("Mojang 1.21.1 WorldGenSettings and DataPackConfig codecs decoded staged Adventure metadata: 1 enabled vanilla, 33 exact ordered disabled packs, native roundtrip equal.");
    }
}
