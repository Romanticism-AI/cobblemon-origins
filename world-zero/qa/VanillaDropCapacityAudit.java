package origins.qa;

import com.google.gson.JsonParser;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.JsonOps;
import java.io.InputStreamReader;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.Optional;

/** Official 1.21.1 in-memory main-slot probe. No player load, insertion, reward or server. */
public final class VanillaDropCapacityAudit {
    record Placement(int incomingRow,int mainSlot,boolean merge,int resultingCount) {}
    private final Class<?> stack;
    private final Method empty,count,maxCount,sameComponents;
    private VanillaDropCapacityAudit() throws Exception {
        stack=Class.forName("cuq");
        empty=stack.getMethod("e"); // ItemStack.isEmpty
        count=stack.getMethod("H"); // ItemStack.getCount
        maxCount=stack.getMethod("j"); // ItemStack.getMaxCount
        sameComponents=stack.getMethod("c",stack,stack); // same item and all native components
    }
    private boolean empty(Object value)throws Exception {return (Boolean)empty.invoke(value);}
    private int count(Object value)throws Exception {return (Integer)count.invoke(value);}
    private int max(Object value)throws Exception {return (Integer)maxCount.invoke(value);}
    private boolean same(Object a,Object b)throws Exception {return (Boolean)sameComponents.invoke(null,a,b);}

    /** Read-only all-or-none plan on exactly 36 native plain main slots, never armor or offhand.
     * Return only witness indices; a future durable writer must authenticate and recheck exact slot
     * contents at commit. Simulated slot ordering is deterministic, not a claim about auto-insert.
     */
    Optional<List<Placement>> plan(List<?> main,List<?> candidateRows) throws Exception {
        if(main==null||main.size()!=36||candidateRows==null||candidateRows.isEmpty()||candidateRows.size()>2)
            return Optional.empty();
        Object[] contents=new Object[36];int[] counts=new int[36];
        for(int i=0;i<36;i++) {
            var v=main.get(i);
            if(!stack.isInstance(v))return Optional.empty();
            if(empty(v))continue;
            int n=count(v),hi=max(v);
            if(n<1||n>hi||hi>64)return Optional.empty();
            contents[i]=v;counts[i]=n;
        }
        var plan=new ArrayList<Placement>(2);
        Object prior=null;
        for(int row=0;row<candidateRows.size();row++) {
            var item=candidateRows.get(row);
            if(!stack.isInstance(item)||empty(item)||count(item)!=1||max(item)<1||max(item)>64
                ||(prior!=null&&same(prior,item)))return Optional.empty();
            int chosen=-1;
            boolean merge=false;
            for(int i=0;i<36;i++)if(contents[i]!=null&&counts[i]<Math.min(max(contents[i]),max(item))
                    &&same(contents[i],item)){chosen=i;merge=true;break;}
            if(chosen<0)for(int i=0;i<36;i++)if(contents[i]==null){chosen=i;break;}
            if(chosen<0)return Optional.empty();
            contents[chosen]=item;
            plan.add(new Placement(row,chosen,merge,++counts[chosen]));
            prior=item;
        }
        return Optional.of(List.copyOf(plan));
    }

    private static void need(boolean ok,String why){if(!ok)throw new AssertionError(why);}
    private static JsonObject count(JsonObject in,int n){var copy=in.deepCopy();copy.addProperty("count",n);return copy;}
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception {
        var original=System.out;
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var lookupClass=Class.forName("jo$a");
        var lookup=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<JsonElement>)Class.forName("akp").getMethod("a",DynamicOps.class,lookupClass)
            .invoke(null,JsonOps.INSTANCE,lookup);
        var v=new VanillaDropCapacityAudit();
        var codec=(Codec<Object>)v.stack.getField("b").get(null);
        var report=JsonParser.parseReader(new InputStreamReader(System.in,StandardCharsets.UTF_8)).getAsJsonObject();
        var rows=report.getAsJsonArray("descriptors");
        var canonical=new ArrayList<JsonObject>();
        for(var item:rows) {
            var r=item.getAsJsonObject();
            if(r.get("origin").getAsString().equals("canonical"))canonical.add(r.getAsJsonObject("nativeStackCandidate"));
        }
        need(canonical.size()==136,"unexpected canonical capacity-audit fixture");
        var descriptorA=canonical.get(0);var descriptorB=canonical.get(1);
        var a=codec.parse(ops,descriptorA).getOrThrow();var b=codec.parse(ops,descriptorB).getOrThrow();
        var a63=codec.parse(ops,count(descriptorA,63)).getOrThrow();
        var a64=codec.parse(ops,count(descriptorA,64)).getOrThrow();
        var air=v.stack.getField("l").get(null); // ItemStack.EMPTY
        need(v.empty(air),"actual empty stack ABI differed");
        var main=new ArrayList<>(Collections.nCopies(36,a64));
        need(v.plan(main,List.of(b)).isEmpty(),"full inventory accepted distinct stack");
        main.set(7,a63);
        need(v.plan(main,List.of(a,b)).isEmpty(),"partial two-row plan escaped");
        need(v.count(main.get(7))==63,"capacity check mutated partial stack");
        need(v.plan(main,List.of(a)).orElseThrow().equals(List.of(new Placement(0,7,true,64))),"native 63 to 64 merge failed");
        need(v.plan(main,List.of(a,a)).isEmpty(),"duplicate entitlement input accepted");
        var alias=descriptorA.deepCopy();
        alias.getAsJsonObject("components").getAsJsonObject("minecraft:custom_data")
              .getAsJsonObject("origins_drop").addProperty("id","origins:fake_same_carrier");
        main.set(7,codec.parse(ops,count(alias,63)).getOrThrow());
        need(v.plan(main,List.of(a)).isEmpty(),"same carrier/model but different components merged");
        main.set(7,a63);main.set(35,air);
        need(v.plan(main,List.of(a,b)).orElseThrow().equals(
            List.of(new Placement(0,7,true,64),new Placement(1,35,false,1))),"merge plus free main slot failed");
        need(v.count(main.get(7))==63&&v.empty(main.get(35)),"success preview mutated inventory");
        var surplus=new ArrayList<>(Collections.nCopies(36,a64));
        surplus.addAll(Collections.nCopies(5,air));
        need(v.plan(surplus,List.of(b)).isEmpty(),"armor or offhand accepted as main capacity");
        main.set(7,a64);
        need(v.plan(main,List.of(a,b)).isEmpty(),"one empty slot reserved for two distinct outputs");
        for(int i=0;i<canonical.size();i++) {
            var descriptor=canonical.get(i);
            var unit=codec.parse(ops,descriptor).getOrThrow();
            var merged=codec.parse(ops,count(descriptor,63)).getOrThrow();
            var full=codec.parse(ops,count(descriptor,64)).getOrThrow();
            var exact=new ArrayList<>(Collections.nCopies(36,full));
            exact.set(i%36,merged);
            need(v.plan(exact,List.of(unit)).orElseThrow().equals(List.of(new Placement(0,i%36,true,64))),
                "catalog stack failed exact native merge at index "+i);
            need(v.count(exact.get(i%36))==63,"catalog capacity preview touched input");
        }
        original.println("Official 1.21.1 capacity audit: 136 canonical stacks, 36 main slots, native component identity, all-or-none plans; no payouts");
    }
}
