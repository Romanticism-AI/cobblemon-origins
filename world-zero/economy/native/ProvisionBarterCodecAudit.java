package origins.economy;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.HexFormat;

/** Exact 1.21.1 native representation of the two authored OFF portable foods, never an issuer. */
final class ProvisionBarterCodecAudit {
    private ProvisionBarterCodecAudit(){}
    private record Product(String id,String marker,String label,int nutrition,float saturation,float seconds) {}
    private static final Product Z=new Product("bread","origins_rushwater:{ration:1b,quality:2}",
        "Rushwater Trail Ration Q2",3,.6f,1.6f);
    private static final Product M=new Product("cookie","origins_ember_scrape:{crumble:1b,quality:3}",
        "Cinder Cap Crumble Q3",3,1.4f,2.4f);

    private static String stack(Product a,int count,boolean reverse){
        var marker="\"minecraft:custom_data\":{"+a.marker()+"}";
        var name="\"minecraft:custom_name\":'{\"text\":\""+a.label()+"\"}'";
        var food="\"minecraft:food\":{nutrition:"+a.nutrition()+",saturation:"+a.saturation()+
            "f,can_always_eat:0b,eat_seconds:"+a.seconds()+"f}";
        return "{id:\"minecraft:"+a.id()+"\",count:"+count+",components:{"+
            (reverse?food+","+name+","+marker:marker+","+name+","+food)+"}}";
    }

    private static void expect(boolean v,String why){if(!v)throw new AssertionError(why);}
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var reg=Class.forName("pd").getMethod("a").invoke(null);
        var nbt=Class.forName("ub");
        var ops=(DynamicOps<Object>)Class.forName("akp").getMethod("a",DynamicOps.class,Class.forName("jo$a"))
            .invoke(null,Class.forName("up").getField("a").get(null),reg);
        var owner=Class.forName("cuq");
        var codec=(Codec<Object>)owner.getField("b").get(null);
        var parse=Class.forName("uz").getMethod("a",String.class);
        var cloneOne=owner.getMethod("c",int.class);
        var same=owner.getMethod("c",owner,owner);
        for(var product:new Product[]{Z,M}){
            var ordinary=codec.parse(ops,parse.invoke(null,stack(product,1,false))).getOrThrow();
            var reordered=codec.parse(ops,parse.invoke(null,stack(product,12,true))).getOrThrow();
            var single=cloneOne.invoke(reordered,1);
            expect((Boolean)same.invoke(null,ordinary,single),"native components differ at normalized count");
            var bytes=codec.encodeStart(ops,ordinary).getOrThrow();
            expect(nbt.isInstance(bytes),"not typed native NBT");
            var text=bytes.toString();
            var canonical=codec.encodeStart(ops,single).getOrThrow().toString();
            expect(text.equals(canonical),"serialization changed under field/stack order");
            var fake=codec.parse(ops,parse.invoke(null,stack(product,1,false).replace("nutrition:3","nutrition:9"))).getOrThrow();
            expect(!(Boolean)same.invoke(null,ordinary,fake),"nutrition change treated as identical");
            var spoof=codec.parse(ops,parse.invoke(null,stack(product,1,false).replace(":1b,quality",":1,quality"))).getOrThrow();
            expect(!(Boolean)same.invoke(null,ordinary,spoof),"wrong marker width treated as identical");
            var expected=HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                .digest(("origins/provision-native-unit/v1\n"+text).getBytes(StandardCharsets.UTF_8)));
            System.out.println(product.label()+"\t"+expected+"\t"+text);
        }
    }
}
