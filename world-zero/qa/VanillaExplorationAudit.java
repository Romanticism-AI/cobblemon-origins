import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.nio.file.Path;

/** Pinned Mojang Java 1.21.1 metadata load; no server/client boot. */
public class VanillaExplorationAudit {
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var account = Class.forName("uk");
        Object limited = account.getMethod("a",long.class).invoke(null,4*1024*1024L);
        Object nbt = Class.forName("uo").getMethod("a",Path.class,account)
            .invoke(null,Path.of(args[0]),limited);
        var compound = Class.forName("ub");
        var sub = compound.getMethod("p",String.class);
        var integer = compound.getMethod("h",String.class);
        var data = sub.invoke(nbt,"Data");
        for (int i=0;i<3;i++)
            if ((int)integer.invoke(data,"Spawn"+"XYZ".charAt(i))!=Integer.parseInt(args[i+1]))
                throw new IllegalStateException("Unsafe or unexpected destination");
        if ((int)integer.invoke(data,"DataVersion")!=3955 || (int)integer.invoke(data,"GameType")!=(args.length==5 ? Integer.parseInt(args[4]) : 1))
            throw new IllegalStateException("Wrong version or game type");
        Class<?> provider = Class.forName("jo$a");
        Object lookup = Class.forName("pd").getMethod("a").invoke(null);
        var rawNbtOps = (DynamicOps<Object>)Class.forName("up").getField("a").get(null);
        var ops = (DynamicOps<Object>)Class.forName("akp")
            .getMethod("a",DynamicOps.class,provider).invoke(null,rawNbtOps,lookup);
        var codec = (Codec<Object>)Class.forName("dzu").getField("a").get(null);
        codec.parse(ops,sub.invoke(data,"WorldGenSettings")).getOrThrow();
        System.out.println("Mojang 1.21.1 decoded fresh save metadata, expected game mode and exact spawn.");
    }
}
