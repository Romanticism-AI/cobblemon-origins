import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.JsonOps;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;

/** Offline registry only; never constructs a level or server. */
public class StillwaterStateCodec {
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var codec=(Codec<Object>)Class.forName("dtc").getField("b").get(null);
        var results=new ArrayList<String>();
        for(String line:Files.readAllLines(Path.of(args[0]))) {
            var input=JsonParser.parseString(line).getAsJsonObject();
            var decoded=codec.parse(JsonOps.INSTANCE,input).getOrThrow();
            var encoded=codec.encodeStart(JsonOps.INSTANCE,decoded).getOrThrow().getAsJsonObject();
            if(!input.get("Name").equals(encoded.get("Name")))
                throw new IllegalArgumentException("Identity changed by registry");
            if(input.has("Properties")) {
                var provided=input.getAsJsonObject("Properties");
                var canonical=encoded.getAsJsonObject("Properties");
                for(var e:provided.entrySet()) {
                    if(canonical==null || !e.getValue().equals(canonical.get(e.getKey())))
                        throw new IllegalArgumentException("Explicit property not represented: "+line);
                }
            }
            results.add(encoded.toString());
        }
        Files.write(Path.of(args[1]),results);
    }
}
