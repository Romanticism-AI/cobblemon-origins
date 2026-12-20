import com.google.gson.JsonParser;
import java.io.*;
import java.lang.reflect.Proxy;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.ZipFile;

/** Offline test mapped against the exact 1.21.1 official client. No Minecraft main or window. */
public class SignatureArtClientAudit {
    private static void check(boolean condition, String why) {
        if (!condition) throw new AssertionError(why);
    }
    private static String entry(ZipFile pack, String path) throws IOException {
        var entry=pack.getEntry(path);
        if (entry==null) throw new IOException("missing " + path);
        try (var in=pack.getInputStream(entry)) { return new String(in.readAllBytes(), StandardCharsets.UTF_8); }
    }
    private static String path(akr id) { return "assets/"+id.b()+"/models/"+id.a()+".json"; }
    private static gsm marker() {
        return (gsm)Proxy.newProxyInstance(gsm.class.getClassLoader(),new Class<?>[]{gsm.class},
            (p,m,a)->{throw new AssertionError("render unexpectedly requested");});
    }
    public static void main(String[] args) throws Exception {
        if(args.length!=1) throw new IllegalArgumentException("pack only");
        ab.a();
        akt.a();
        try (var pack=new ZipFile(args[0])) {
            var proof=JsonParser.parseString(entry(pack,"Proof.json")).getAsJsonObject();
            var selector=ggb.a(entry(pack,proof.get("selector").getAsString()));
            var fallbackKey=akr.a("origins_signature_preview:item/vanilla_fallback");
            var stock=marker(); var fallback=marker();
            Map<akr,ggb> models=new HashMap<>();
            Map<akr,gsm> baked=new HashMap<>();
            models.put(fallbackKey,ggb.a(entry(pack,path(fallbackKey))));
            check(models.get(fallbackKey).c("layer0").b().toString().equals("minecraft:item/heart_of_the_sea"),
                "fallback does not resolve default stock texture");
            baked.put(fallbackKey,fallback);
            Map<Integer,gsm> exact=new HashMap<>();
            int elements=0;
            for (var e:proof.getAsJsonArray("bindings")) {
                var row=e.getAsJsonObject();
                var key=akr.a(row.get("model").getAsString());
                var alias=ggb.a(entry(pack,path(key)));
                var sourceKey=alias.f().iterator().next();
                var source=ggb.a(entry(pack,path(sourceKey)));
                alias.a(id->{check(id.equals(sourceKey),"alias requested unexpected model "+id);return source;});
                check(!alias.a().isEmpty(),"native unbaked model missing cuboids");
                elements+=alias.a().size();
                var texture=alias.c("particle").b();
                check(pack.getEntry("assets/"+texture.b()+"/textures/"+texture.a()+".png")!=null,
                    "native model references missing atlas");
                models.put(key,alias);
                var mark=marker(); baked.put(key,mark); exact.put(row.get("modelId").getAsInt(),mark);
            }
            gsr syntheticBakery=new gsr() {
                public gsy a(akr id) {return Objects.requireNonNull(models.get(id),id.toString());}
                public gsm a(akr id,gsv state) {return Objects.requireNonNull(baked.get(id),id.toString());}
            };
            check(selector.e().size()==14 && elements==180,"wrong native model/selector scope: "+elements);
            var nativeOverrides=new ggg(syntheticBakery,selector,selector.e());
            cuq item=new cuq(cut.vV);
            check(nativeOverrides.a(stock,item,null,null,0)==stock,"ordinary neutral carrier changed");
            int min=Collections.min(exact.keySet()),max=Collections.max(exact.keySet());
            for(int n=min-1;n<=max+1;n++) {
                item.b(kq.o,new cxi(n));
                check(nativeOverrides.a(stock,item,null,null,0)==exact.getOrDefault(n,n<min?stock:fallback),
                      "incorrect native override at "+n);
            }
            for(int n:new int[]{Integer.MIN_VALUE,-1,0,Integer.MAX_VALUE}) {
                item.b(kq.o,new cxi(n));
                check(nativeOverrides.a(stock,item,null,null,0)==(n<min?stock:fallback),
                      "incorrect extreme carrier selector at "+n);
            }
            System.out.println("Official Java 1.21.1 client model decoder + actual ItemOverrides: "+
              elements+" cuboids; 7 exact ItemStack IDs; "+(max-min+3)+" adjacent/interior integers; 4 extremes; no render, world, or equip.");
        }
    }
}
