package origins.qa;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.zip.ZipFile;

/** Native official client model-codec check, not a client launch. */
public final class VanillaFullDropArtModelAudit {
    private static final String CARRIER="assets/minecraft/models/item/prismarine_crystals.json";
    private static final String PREFIX="assets/origins_drop/models/item/";
    public static void main(String[] args)throws Exception {
        if(args.length!=1)throw new IllegalArgumentException("exact review ZIP required");
        var type=Class.forName("ggb");var parse=type.getMethod("a",String.class);var overrides=type.getMethod("e");
        int models=0, selectors=0, textures=0;
        try(var z=new ZipFile(args[0])){
            var all=z.stream().toList();
            if(all.stream().anyMatch(e->e.getName().startsWith("data/")))throw new IllegalStateException("not a client art-only review");
            for(var entry:all){
                String path=entry.getName();
                if(path.startsWith("assets/origins_drop/textures/item/")&&path.endsWith(".png")){textures++;continue;}
                if(!path.contains("/models/")||!path.endsWith(".json"))continue;
                if(!path.equals(CARRIER)&&!path.startsWith(PREFIX))throw new IllegalStateException("unexpected model "+path);
                try(var in=z.getInputStream(entry)){
                    var obj=parse.invoke(null,new String(in.readAllBytes(),StandardCharsets.UTF_8));int count=((List<?>)overrides.invoke(obj)).size();
                    if(count!=(path.equals(CARRIER)?272:0))throw new IllegalStateException("native override count mismatch "+path);
                    selectors+=count;models++;
                }
            }
        }
        if(models!=138||selectors!=272||textures!=136)throw new IllegalStateException("wrong full art model/selector/texture inventory");
        System.out.printf("Official Java 1.21.1 parser: %d flat models, %d carrier overrides, %d textures; no graphical client%n",models,selectors,textures);
    }
}
