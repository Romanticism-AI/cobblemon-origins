package origins.economy;

import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;

final class BlackglassStackCodecAudit {
    @SuppressWarnings("unchecked")
    public static void main(String[] args)throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var registry=Class.forName("pd").getMethod("a").invoke(null);
        var ops=(DynamicOps<Object>)Class.forName("akp").getMethod("a",DynamicOps.class,Class.forName("jo$a"))
            .invoke(null,Class.forName("up").getField("a").get(null),registry);
        var stack=Class.forName("cuq");
        var codec=(Codec<Object>)stack.getField("b").get(null);
        var parse=Class.forName("uz").getMethod("a",String.class);
        var same=stack.getMethod("c",stack,stack);
        var copy=stack.getMethod("c",int.class);
        var getCount=stack.getMethod("H");
        var modCodec=(Codec<Object>)Class.forName("eth").getField("c").get(null);
        var modifier=(java.util.function.BiFunction<Object,Object,Object>)modCodec.parse(
            ops,parse.invoke(null,args[0])).getOrThrow();
        var compound=Class.forName("ub");
        var get=compound.getMethod("c",String.class);
        var tag=Class.forName("uy");
        var path=Class.forName("fl$g");
        var of=path.getMethod("a",String.class);
        var set=path.getMethod("a",tag,tag);
        var getPath=path.getMethod("a",tag);
        var snapshot=of.invoke(null,"components");
        for(int q=1;q<=3;q++){
            var data="{id:\"minecraft:raw_copper\",count:63,components:{\"minecraft:custom_model_data\":423233,"
                +"\"minecraft:custom_data\":{origins_realm_harvest:{realm:3,gather:1b,quality:"+q+"}},"
                +"\"minecraft:custom_name\":'{\"text\":\"Blackglass Copper Q"+q+"\"}'}}";
            var source=codec.parse(ops,parse.invoke(null,data)).getOrThrow();
            var full=codec.parse(ops,parse.invoke(null,data.replace("count:63","count:64"))).getOrThrow();
            var renamed=codec.parse(ops,parse.invoke(null,data.replace("Copper","Ore"))).getOrThrow();
            var smallerLimit=codec.parse(ops,parse.invoke(null,data.replace("components:{","components:{\"minecraft:max_stack_size\":32,"))).getOrThrow();
            if(!(Boolean)same.invoke(null,source,full) || (Boolean)same.invoke(null,source,renamed)
                || (Boolean)same.invoke(null,source,smallerLimit))throw new AssertionError("component equality");
            var increment=modifier.apply(copy.invoke(source,63),null);
            if((int)getCount.invoke(increment)!=64 || !(Boolean)same.invoke(null,source,increment))
                throw new AssertionError("actual native loot modifier did not conserve stack metadata or count");
            // This function alone does not constrain stack size. Only the
            // generated occupancy guard may admit a 1..63 count.
            if((int)getCount.invoke(modifier.apply(copy.invoke(source,64),null))!=65)
                throw new AssertionError("unexpected native modifier full-stack behavior");
            var encoded=codec.encodeStart(ops,source).getOrThrow();
            var comps=get.invoke(encoded,"components");
            if(!compound.isInstance(comps))throw new AssertionError("missing native component map");
            var offhandProof=parse.invoke(null,"{Inventory:[{Slot:-106b,components:"+comps+"}]}");
            var inventory=of.invoke(null,"Inventory[{Slot:35b}].components");
            var actual=parse.invoke(null,"{Inventory:[{Slot:35b,components:"+comps+"}]}");
            var selected=(java.util.List<?>)getPath.invoke(inventory,actual);
            if(selected.size()!=1 || !selected.getFirst().equals(comps))throw new AssertionError("slot path");
            try{getPath.invoke(inventory,offhandProof);throw new AssertionError("offhand erroneously selected");}
            catch(java.lang.reflect.InvocationTargetException expected){
                if(!(expected.getCause() instanceof com.mojang.brigadier.exceptions.CommandSyntaxException))throw expected;
            }
            var holder=compound.getConstructor().newInstance();
            var fakeComps=get.invoke(codec.encodeStart(ops,renamed).getOrThrow(),"components");
            if((int)set.invoke(snapshot,holder,comps)!=1 || (int)set.invoke(snapshot,holder,comps)!=0
                || (int)set.invoke(snapshot,holder,fakeComps)!=1)throw new AssertionError("NBT set equality");
            System.out.println(q+"\t"+comps);
        }
    }
}
