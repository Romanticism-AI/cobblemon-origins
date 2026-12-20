package origins.qa;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import java.io.ByteArrayInputStream;
import java.io.InputStreamReader;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;

/** Native NbtIo and ItemStack codec proof for two deliberately synthetic local fixtures, no server. */
public final class VanillaDropPersistenceAudit {
    private static final String ONLY="origins_drop_rehearsal_only",SEAL="origins_drop_rehearsal_commit";
    private static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    private static int integer(JsonObject o,String k){return o.get(k).getAsInt();}
    private static String str(JsonObject o,String k){return o.get(k).getAsString();}
    private static Object read(Method parser,Method accounter,byte[] bytes)throws Exception {
        need(bytes.length>0&&bytes.length<=1_000_000,"unsafe synthetic fixture length");
        return parser.invoke(null,new ByteArrayInputStream(bytes),accounter.invoke(null,1_000_000L));
    }
    private static Map<Integer,JsonObject> slots(JsonObject data){
        Map<Integer,JsonObject> out=new HashMap<>();
        for(var row:data.getAsJsonArray("Inventory")){
            var s=row.getAsJsonObject();
            int location=integer(s,"Slot");
            need(out.put(location,s)==null,"native parser exposed duplicate inventory slot");
        }
        return out;
    }
    @SuppressWarnings("unchecked")
    private static int decodeItems(Object root,Codec<Object> codec,DynamicOps<Object> nativeOps,Class<?> comp)throws Exception {
        var list=comp.getMethod("c",String.class,int.class).invoke(root,"Inventory",10);
        int n=(Integer)list.getClass().getMethod("size").invoke(list);
        for(int i=0;i<n;i++) {
            var item=list.getClass().getMethod("a",int.class).invoke(list,i);
            var stack=codec.parse(nativeOps,item).getOrThrow();
            var reconstructed=codec.encodeStart(nativeOps,stack).getOrThrow();
            codec.parse(nativeOps,reconstructed).getOrThrow();
        }
        return n;
    }
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception {
        var original=System.out;
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var lookupClass=Class.forName("jo$a");
        var lookup=Class.forName("pd").getMethod("a").invoke(null);
        var size=Class.forName("uk");var comp=Class.forName("ub");
        var parser=Class.forName("uo").getMethod("a",java.io.InputStream.class,size);
        var accounter=size.getMethod("a",long.class);
        var nbt=(DynamicOps<Object>)Class.forName("up").getField("a").get(null);
        var nativeOps=(DynamicOps<Object>)Class.forName("akp").getMethod("a",DynamicOps.class,lookupClass).invoke(null,nbt,lookup);
        var input=JsonParser.parseReader(new InputStreamReader(System.in,StandardCharsets.UTF_8)).getAsJsonObject();
        var pre=read(parser,accounter,Base64.getDecoder().decode(str(input,"before")));
        var post=read(parser,accounter,Base64.getDecoder().decode(str(input,"after")));
        var a=nbt.convertTo(JsonOps.INSTANCE,pre).getAsJsonObject();var b=nbt.convertTo(JsonOps.INSTANCE,post).getAsJsonObject();
        need(integer(a,"DataVersion")==3955&&integer(b,"DataVersion")==3955,"wrong native version");
        need(str(a.getAsJsonObject(ONLY),"purpose").equals("offline_candidate_only")&&a.get(ONLY).equals(b.get(ONLY)),
            "not matching synthetic fixtures");
        need(a.get("UUID").equals(b.get("UUID"))&&!a.has(SEAL)&&b.has(SEAL)
            &&str(b.getAsJsonObject(SEAL),"marker").equals("synthetic_only"),"wrong actor or commit marker");
        var af=a.deepCopy();var bf=b.deepCopy();af.remove("Inventory");bf.remove("Inventory");bf.remove(SEAL);
        need(af.equals(bf),"native NBT comparison found collateral profile mutation");
        var codec=(Codec<Object>)Class.forName("cuq").getField("b").get(null);
        var before=slots(a);var after=slots(b);
        need(decodeItems(pre,codec,nativeOps,comp)==before.size()&&decodeItems(post,codec,nativeOps,comp)==after.size(),
            "native item codecs did not match Inventory");
        need(before.containsKey(7)&&!before.containsKey(35)&&after.containsKey(35)&&integer(before.get(7),"count")==63
            &&integer(after.get(7),"count")==64&&integer(after.get(35),"count")==1,"wrong exact main-slot quantities");
        for(var k:before.keySet())if(k!=7)need(before.get(k).equals(after.get(k)),"untouched native slot changed");
        var old=before.get(7).deepCopy();var next=after.get(7).deepCopy();old.remove("count");next.remove("count");
        need(old.equals(next),"existing merged stack lost native components");
        need(after.size()==before.size()+1,"unexpected native slot additions");
        original.println("Official 1.21.1 NbtIo + ItemStack CODEC: synthetic native save pair verified, all untouched slots and fields persisted; no payout");
    }
}
