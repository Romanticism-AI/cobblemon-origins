import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import com.mojang.serialization.Lifecycle;
import java.io.DataInput;
import java.nio.file.Path;
import java.util.List;
import java.util.stream.Stream;

/** Official Mojang 1.21.1 ChunkSerializer biome codec; no world or spawn boot. */
public class VanillaRealmBiomePaletteAudit {
    static void need(boolean value,String detail) {
        if (!value) throw new IllegalStateException(detail);
    }
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var registryKey=Class.forName("akq");
        var registryType=Class.forName("jz");
        var biomeRegistryKey=Class.forName("lu").getField("aF").get(null);
        // Native vanilla BuiltinRegistries bootstrap creates actual Biome
        // instances and holder keys. Copy each native instance into a
        // MappedRegistry as expected by ChunkSerializer.makeBiomeCodec.
        var provider=Class.forName("pd").getMethod("a").invoke(null);
        var lookup=Class.forName("jo$a").getMethod("b",registryKey).invoke(provider,biomeRegistryKey);
        var registry=Class.forName("ju").getConstructor(registryKey,Lifecycle.class)
                         .newInstance(biomeRegistryKey,Lifecycle.stable());
        var holderType=Class.forName("jm$c");
        var holderKey=holderType.getMethod("h");
        var holderValue=holderType.getMethod("a");
        var register=registryType.getMethod("a",registryType,registryKey,Object.class);
        var entries=((Stream<?>)Class.forName("jo").getMethod("b").invoke(lookup)).toList();
        for(var holder:entries) register.invoke(null,registry,holderKey.invoke(holder),holderValue.invoke(holder));
        registryType.getMethod("m").invoke(registry);
        need(entries.size()>=60,"native vanilla biome registry unexpectedly small");
        var serializer=Class.forName("dwi");
        var method=serializer.getDeclaredMethod("a",registryType);
        method.setAccessible(true);
        var biomeCodec=(Codec<Object>)method.invoke(null,registry);
        var blockField=serializer.getDeclaredField("h");blockField.setAccessible(true);
        var blockCodec=(Codec<Object>)blockField.get(null);
        var ops=(DynamicOps<Object>)Class.forName("up").getField("a").get(null);
        var regionType=Class.forName("dwp");var chunkPos=Class.forName("dcd");var storageType=Class.forName("dws");
        var overworld=Class.forName("dcw").getField("h").get(null);
        var storage=storageType.getConstructor(String.class,registryKey,String.class).newInstance("biome-review",overworld,"chunk");
        var posConstructor=chunkPos.getConstructor(int.class,int.class);var input=regionType.getMethod("a",chunkPos);
        var read=Class.forName("uo").getMethod("a",DataInput.class);
        var compound=Class.forName("ub");var getInt=compound.getMethod("h",String.class);var getTag=compound.getMethod("p",String.class);
        var getList=compound.getMethod("c",String.class,int.class);
        var getBiome=Class.forName("dvr").getMethod("a",int.class,int.class,int.class);
        var getBlock=Class.forName("dvq").getMethod("a",int.class,int.class,int.class);
        String[] ids={"snowy_taiga","swamp","badlands"};
        int[][] chunks={{-78,-32},{80,29},{-52,47}};
        boolean mixed=args.length==3&&args[2].equals("mixed-quart");
        int sections=0,quartCells=0,nativeBlocks=0,wetQuart=0,dryQuart=0,waterCells=0;
        for(int i=0;i<chunks.length;i++){
            int x=chunks[i][0],z=chunks[i][1];
            Object[] states=new Object[2];
            var pos=posConstructor.newInstance(x,z);
            var fileName="r."+Math.floorDiv(x,32)+"."+Math.floorDiv(z,32)+".mca";
            for(int side=0;side<2;side++){
                Path region=Path.of(args[side]).resolve(fileName);
                try(var file=(AutoCloseable)regionType.getConstructor(storageType,Path.class,Path.class,boolean.class)
                    .newInstance(storage,region,region.getParent(),false);
                    var stream=(java.io.DataInputStream)input.invoke(file,pos)){
                    states[side]=read.invoke(null,stream);
                }
                need((int)getInt.invoke(states[side],"xPos")==x&&(int)getInt.invoke(states[side],"zPos")==z,"native chunk identity differs");
            }
            var sectionsOld=(List<?>)getList.invoke(states[0],"sections",10);
            var sectionsNew=(List<?>)getList.invoke(states[1],"sections",10);
            need(sectionsOld.size()==2&&sectionsNew.size()==2,"native section review scope differs");
            for(int sy=0;sy<sectionsOld.size();sy++){
                var old=sectionsOld.get(sy);var current=sectionsNew.get(sy);
                var oldBio=getTag.invoke(old,"biomes");var newBio=getTag.invoke(current,"biomes");
                Object left=biomeCodec.parse(ops,oldBio).getOrThrow();
                Object right=biomeCodec.parse(ops,newBio).getOrThrow();
                need(biomeCodec.encodeStart(ops,left).getOrThrow().equals(oldBio),"old exact biome codec round trip differs");
                need(biomeCodec.encodeStart(ops,right).getOrThrow().equals(newBio),"new exact biome codec round trip differs");
                for(int by=0;by<4;by++)for(int bz=0;bz<4;bz++)for(int bx=0;bx<4;bx++){
                    var a=getBiome.invoke(left,bx,by,bz);var b=getBiome.invoke(right,bx,by,bz);
                    need(holderKey.invoke(a).toString().endsWith(" / minecraft:plains]"),"old native biome holder is not plains");
                    String expected=" / minecraft:"+((mixed&&i==1&&!(bx<2&&bz<3))?"plains":ids[i])+"]";
                    if(mixed&&i==1){if(bx<2&&bz<3)wetQuart++;else dryQuart++;}
                    need(holderKey.invoke(b).toString().endsWith(expected),"unexpected actual native biome holder "+holderKey.invoke(b));
                    quartCells++;
                }
                var oldBlocks=blockCodec.parse(ops,getTag.invoke(old,"block_states")).getOrThrow();
                var newBlocks=blockCodec.parse(ops,getTag.invoke(current,"block_states")).getOrThrow();
                for(int by=0;by<16;by++)for(int bz=0;bz<16;bz++)for(int bx=0;bx<16;bx++){
                    need(getBlock.invoke(oldBlocks,bx,by,bz).equals(getBlock.invoke(newBlocks,bx,by,bz)),"native block cell differs");
                    if(mixed&&i==1&&getBlock.invoke(newBlocks,bx,by,bz).toString().equals("Block{minecraft:water}[level=0]")){need(bx<8&&bz<12,"native source outside wet quart partition");waterCells++;}
                    nativeBlocks++;
                }
                sections++;
            }
            need(getTag.invoke(states[0],"Heightmaps").equals(getTag.invoke(states[1],"Heightmaps")),"native heightmaps differed");
            System.out.println("PASS biome "+ids[i]+" chunk "+x+","+z+" sections="+sectionsNew.size());
        }
        need(sections==6&&quartCells==384&&nativeBlocks==24576,"native prototype scope census differs");
        if(mixed){need(wetQuart==48&&dryQuart==80&&waterCells==109,"native exact mixed source/biome scope differs");System.out.println("PASS native mixed quart: swamp="+wetQuart+" plains="+dryQuart+" exactWater="+waterCells);}
        System.out.println("PASS official native ChunkSerializer biome codec: registry="+entries.size()+" sections="+sections+" quartCells="+quartCells+" identicalBlockCells="+nativeBlocks+"; no level boot");
    }
}
