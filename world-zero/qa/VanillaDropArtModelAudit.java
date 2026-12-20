package origins.qa;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.zip.ZipFile;

/** Exact client model parser, no texture atlas initialization or graphical client. */
public final class VanillaDropArtModelAudit {
    public static void main(String[] args)throws Exception {
        var type=Class.forName("ggb");
        var parse=type.getMethod("a",String.class);
        var overrides=type.getMethod("e");
        int count=0;
        try(var pack=new ZipFile(args[0])){
            for(var entry:pack.stream().filter(e->e.getName().contains("/models/")&&e.getName().endsWith(".json")).toList()){
                try(var in=pack.getInputStream(entry)){
                    var obj=parse.invoke(null,new String(in.readAllBytes(),StandardCharsets.UTF_8));
                    int found=((List<?>)overrides.invoke(obj)).size();
                    int expected=entry.getName().equals("assets/minecraft/models/item/prismarine_crystals.json")?12:0;
                    if(found!=expected)throw new IllegalStateException("Native override count mismatch "+entry.getName());
                    count++;
                }
            }
        }
        if(count!=8)throw new IllegalStateException("Incorrect native flat model count "+count);
        System.out.println("Official 1.21.1 client parser: 8 flat item models and 12 actual carrier overrides; no rendering");
    }
}
