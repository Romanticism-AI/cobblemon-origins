package origins.economy;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.lang.reflect.Method;
import java.util.List;

/** Exact 1.21.1 item-component codec, no native inventory writer or issuer. */
final class IceglassCommercialCodecAudit {
    private static final String OWNER="[I;1,2,3,4]", SERIAL="[I;5,6,7,8]";
    private static final String PICK="minecraft:stone_pickaxe";
    private static final String PICK_LABEL="Moraine Pick";
    private static String stack(String item,int count,int model,String data,String label,String extra) {
        return "{id:\""+item+"\",count:"+count+",components:{\"minecraft:custom_model_data\":"+model+
            ",\"minecraft:custom_data\":{"+data+"},\"minecraft:custom_name\":'{\"text\":\""+label+"\"}'"+extra+"}}";
    }
    private static String pick(String owner,String serial,int uses) {
        return stack(PICK,1,423215,"origins_forge:{tier:2,realm:1,commercial:1b,owner:"+owner+
            ",serial:"+serial+",uses:"+uses+"}",PICK_LABEL,",\"minecraft:unbreakable\":{}");
    }
    private static String material(String kind,int grade,int count) {
        return stack(kind.equals("ore")?"minecraft:raw_iron":"minecraft:iron_ingot",count,
            kind.equals("ore")?423213:423214,"origins_forge:{realm:1,quality:"+grade+","+kind+":1b}",
            (kind.equals("ore")?"Frostiron Ore":"Frostiron Ingot")+" Q"+grade,"");
    }
    private record Native(Codec<Object> codec, DynamicOps<Object> ops, Method parse,Method same,Method cloneOne) {
        Object read(String s)throws Exception{return codec.parse(ops,parse.invoke(null,s)).getOrThrow();}
        boolean identical(Object a,Object b)throws Exception{return (Boolean)same.invoke(null,a,b);}
        Object unit(Object o)throws Exception{return cloneOne.invoke(o,1);}
        String encode(Object t){return codec.encodeStart(ops,t).getOrThrow().toString();}
    }
    private static void expect(boolean v,String why){if(!v)throw new AssertionError(why);}
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var reg=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<Object>)Class.forName("akp").getMethod("a",DynamicOps.class,Class.forName("jo$a"))
            .invoke(null,Class.forName("up").getField("a").get(null),reg);
        var owner=Class.forName("cuq");
        var n=new Native((Codec<Object>)owner.getField("b").get(null),ops,Class.forName("uz").getMethod("a",String.class),
            owner.getMethod("c",owner,owner),owner.getMethod("c",int.class));
        var p=n.read(pick(OWNER,SERIAL,18));
        var p15=n.read(pick(OWNER,SERIAL,15));
        expect(!n.identical(p,p15),"wear not distinguished");
        expect(!n.identical(p,n.read(pick("[I;1,2,3,9]",SERIAL,18))),"owner not distinguished");
        expect(!n.identical(p,n.read(pick(OWNER,"[I;5,6,7,9]",18))),"serial not distinguished");
        expect(!n.identical(p,n.read(pick(OWNER,SERIAL,18).replace("commercial:1b","commercial:1"))),"wrong typed commercial flag");
        expect(!n.identical(p,n.read(pick(OWNER,SERIAL,18).replace("423215","423214"))),"wrong native model accepted");
        expect(!n.identical(p,n.read(pick(OWNER,SERIAL,18).replace("uses:18","uses:18,extra:1b"))),"extra custom component accepted");
        expect(!n.identical(p,n.read(stack(PICK,1,423215,"origins_forge:{tier:2}",PICK_LABEL,",\"minecraft:unbreakable\":{}"))),"legacy pick accepted");
        expect(!n.identical(p,n.read(stack(PICK,1,423215,"origins_forge_training:{supervised:1b}",PICK_LABEL,",\"minecraft:unbreakable\":{}"))),"training pick accepted");
        expect(n.encode(p).contains("owner:[I;1,2,3,4]")&&n.encode(p).contains("serial:[I;5,6,7,8]"),"native UUID widths lost");
        for(String kind:List.of("ore","ingot"))for(int q=1;q<=3;q++){
            var a=n.read(material(kind,q,1));var b=n.unit(n.read(material(kind,q,64)));
            expect(n.identical(a,b)&&n.encode(a).equals(n.encode(b)),"same-grade native stack mismatch");
            expect(!n.identical(a,n.read(material(kind,q,1).replace("origins_forge:","origins_forge_training:"))),"training material accepted");
            expect(!n.identical(a,n.read(material(kind,q,1).replace(kind+":1b",kind+":1"))),"wrong marker width accepted");
            expect(!n.identical(a,n.read(material(kind,q%3+1,1))),"grade not distinguished");
            System.out.println(kind+" Q"+q+"\t"+n.encode(a));
        }
        System.out.println("Moraine Pick T2\t"+n.encode(p));
        System.out.println("PASS exact tool owner/serial/wear and 6 material components");
    }
}
