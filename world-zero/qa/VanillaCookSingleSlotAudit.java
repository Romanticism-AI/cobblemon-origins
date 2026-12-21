import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.ByteArrayInputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.Base64;
import java.util.HashMap;
import java.util.Map;

/** Synthetic full-inventory native NBT path and ItemStack codec only, no server/player. */
public class VanillaCookSingleSlotAudit {
    private static void need(boolean ok,String why){if(!ok)throw new IllegalStateException(why);}
    private static Map<Integer,JsonObject> slots(JsonObject nbt){
        Map<Integer,JsonObject> m=new HashMap<>();
        for(var r:nbt.getAsJsonArray("Inventory")){var item=r.getAsJsonObject();need(m.put(item.get("Slot").getAsInt(),item)==null,"duplicate native slot");}
        return m;
    }
    private static int count(Object nbt,String expr)throws Exception {
        var path=Class.forName("fl$g").getMethod("a",String.class).invoke(null,expr);
        return (int)path.getClass().getMethod("b",Class.forName("uy")).invoke(path,nbt);
    }
    @SuppressWarnings("unchecked")
    private static void allStacks(Object root,DynamicOps<Object> nativeOps,DynamicOps<Object> rawOps,Codec<Object> codec)throws Exception {
        var comp=Class.forName("ub");var list=comp.getMethod("c",String.class,int.class).invoke(root,"Inventory",10);
        int n=(int)list.getClass().getMethod("size").invoke(list);need(n==36,"full native inventory not preserved");
        for(int i=0;i<n;i++){
            Object item=list.getClass().getMethod("a",int.class).invoke(list,i);Object parsed=codec.parse(nativeOps,item).getOrThrow();Object encoded=codec.encodeStart(nativeOps,parsed).getOrThrow();
            Object stable=codec.encodeStart(nativeOps,codec.parse(nativeOps,encoded).getOrThrow()).getOrThrow();need(encoded.equals(stable),"native ItemStack roundtrip unstable");
            var a=rawOps.convertTo(JsonOps.INSTANCE,item).getAsJsonObject();var b=rawOps.convertTo(JsonOps.INSTANCE,encoded).getAsJsonObject();
            need(a.get("id").equals(b.get("id"))&&a.get("count").equals(b.get("count")),"native ItemStack identity/count changed");
            if(a.has("components")&&a.getAsJsonObject("components").has("minecraft:custom_data")){
                Object rawComponents=comp.getMethod("p",String.class).invoke(item,"components");Object encComponents=comp.getMethod("p",String.class).invoke(encoded,"components");
                Object ac=comp.getMethod("p",String.class).invoke(rawComponents,"minecraft:custom_data");Object bc=comp.getMethod("p",String.class).invoke(encComponents,"minecraft:custom_data");
                need(ac.equals(bc),"native exact typed custom_data changed");
            }
        }
    }
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);Class.forName("akt").getMethod("a").invoke(null);
        var raw=(DynamicOps<Object>)Class.forName("up").getField("a").get(null);var lookupClass=Class.forName("jo$a");var lookup=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<Object>)Class.forName("akp").getMethod("a",DynamicOps.class,lookupClass).invoke(null,raw,lookup);var codec=(Codec<Object>)Class.forName("cuq").getField("b").get(null);
        var acc=Class.forName("uk");var account=acc.getMethod("a",long.class);var parse=Class.forName("uo").getMethod("a",java.io.InputStream.class,acc);
        var rows=JsonParser.parseReader(new InputStreamReader(System.in,StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("pairs");need(rows.size()==6,"exact six recipe fixture required");
        for(var r:rows){var row=r.getAsJsonObject();int cost=row.get("cost").getAsInt(), slot=row.get("slot").getAsInt();
            Object before=parse.invoke(null,new ByteArrayInputStream(Base64.getDecoder().decode(row.get("before").getAsString())),account.invoke(null,1_000_000L));
            Object after=parse.invoke(null,new ByteArrayInputStream(Base64.getDecoder().decode(row.get("after").getAsString())),account.invoke(null,1_000_000L));
            var a=raw.convertTo(JsonOps.INSTANCE,before).getAsJsonObject();var b=raw.convertTo(JsonOps.INSTANCE,after).getAsJsonObject();var x=slots(a);var y=slots(b);
            need(x.size()==36&&y.size()==36&&x.keySet().equals(y.keySet()),"inventory slot inventory changed");
            for(int k:x.keySet())if(k!=slot)need(x.get(k).equals(y.get(k)),"collateral synthetic inventory mutation");
            need(x.get(slot).get("count").getAsInt()==cost&&y.get(slot).get("count").getAsInt()==1,"wrong exact cost/output count");
            need(x.get(slot).get("id").getAsString().equals(row.get("inputId").getAsString())&&y.get(slot).get("id").getAsString().equals(row.get("outputId").getAsString()),"wrong exact item identity");
            String prefix="Inventory[{Slot:"+slot+"b,count:";need(count(before,prefix+cost+"}]")==1&&count(after,prefix+cost+"}]")==0,"native exact ingredient path mismatch");
            need(count(before,prefix+1+"}]")==0&&count(after,prefix+1+"}]")==1,"native exact completed path mismatch");
            need(count(before,prefix+(cost+1)+"}]")==0&&count(before,"Inventory[{Slot:"+(slot-1)+"b,count:"+cost+"}]")==0,"native wrong count/slot accepted");
            allStacks(before,ops,raw,codec);allStacks(after,ops,raw,codec);
            need(a.equals(raw.convertTo(JsonOps.INSTANCE,before))&&b.equals(raw.convertTo(JsonOps.INSTANCE,after)),"native path/codec audit mutated fixture");
        }
        System.out.println("Official 1.21.1 native NBT paths + ItemStack codec: six synthetic full 36-slot recipe exchanges, exact cost/count/slot, typed custom_data, 35 untouched slots per pair; no player or payout.");
    }
}
