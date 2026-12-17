import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.io.DataInput;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.regex.Pattern;

/** Pinned Minecraft 1.21.1 reader/registry round-trip. Never boots a level. */
public class VanillaAnvilAudit {
    @SuppressWarnings("unchecked")
    public static void main(String[] args) throws Exception {
        Path folder = Path.of(args[0]);
        Class.forName("ab").getMethod("a").invoke(null);
        Class.forName("akt").getMethod("a").invoke(null);
        var regionType = Class.forName("dwp");
        var chunkPos = Class.forName("dcd");
        var storageType = Class.forName("dws");
        var keyType = Class.forName("akq");
        Object overworld = Class.forName("dcw").getField("h").get(null);
        Object storage = storageType.getConstructor(String.class,keyType,String.class)
            .newInstance("offline-copy",overworld,"chunk");
        var coordinates = chunkPos.getConstructor(int.class,int.class);
        var input = regionType.getMethod("a",chunkPos);
        var hasChunk = regionType.getMethod("e",chunkPos);
        var read = Class.forName("uo").getMethod("a",DataInput.class);
        var compound = Class.forName("ub");
        var tagInt = compound.getMethod("h",String.class);
        var tagString = compound.getMethod("l",String.class);
        var tagCompound = compound.getMethod("p",String.class);
        var tagList = compound.getMethod("c",String.class,int.class);
        var sectionCodec = Class.forName("dwi").getDeclaredField("h");
        sectionCodec.setAccessible(true);
        var codec = (Codec<Object>) sectionCodec.get(null);
        var ops = (DynamicOps<Object>) Class.forName("up").getField("a").get(null);
        var getBlock = Class.forName("dvq").getMethod("a",int.class,int.class,int.class);
        var isAir = Class.forName("dtc").getMethod("i");
        var m = Pattern.compile("r[.](-?\\d+)[.](-?\\d+)[.]mca");
        var receipt = JsonParser.parseString(Files.readString(folder.resolve("geometry-receipt.json"))).getAsJsonObject();
        int count = 0, sections = 0;
        long blocks = 0L;
        for (var e : receipt.getAsJsonObject("regions").entrySet()) {
            Path region = folder.resolve(e.getKey());
            var match = m.matcher(region.getFileName().toString());
            if (!match.matches()) throw new IllegalStateException("Malformed region name");
            int rx = Integer.parseInt(match.group(1)), rz = Integer.parseInt(match.group(2));
            int localCount = 0;
            long localBlocks = 0L;
            try (var file = (AutoCloseable)regionType.getConstructor(storageType,Path.class,Path.class,boolean.class)
                     .newInstance(storage,region,region.getParent(),false)) {
                for (int z=rz*32; z<rz*32+32; z++) for (int x=rx*32; x<rx*32+32; x++) {
                    Object pos = coordinates.newInstance(x,z);
                    if (!(boolean) hasChunk.invoke(file,pos)) continue;
                    try (var stream = (java.io.DataInputStream) input.invoke(file,pos)) {
                        Object chunk = read.invoke(null,stream);
                        if ((int) tagInt.invoke(chunk,"xPos")!=x || (int) tagInt.invoke(chunk,"zPos")!=z ||
                            (int) tagInt.invoke(chunk,"DataVersion")!=3955 ||
                            !tagString.invoke(chunk,"Status").equals("minecraft:full"))
                            throw new IllegalStateException("Chunk identity/version differs");
                        for (Object section : (List<?>) tagList.invoke(chunk,"sections",10)) {
                            Object box = codec.parse(ops,tagCompound.invoke(section,"block_states")).getOrThrow();
                            for (int by=0;by<16;by++) for (int bz=0;bz<16;bz++) for (int bx=0;bx<16;bx++)
                                if (!(boolean) isAir.invoke(getBlock.invoke(box,bx,by,bz))) localBlocks++;
                            sections++;
                        }
                        localCount++;
                    }
                }
            }
            var expected=e.getValue().getAsJsonObject();
            if (localCount!=expected.get("chunks").getAsInt() || localBlocks!=expected.get("dry_blocks").getAsLong())
                throw new IllegalStateException("Region count differs: "+region);
            count+=localCount;
            blocks+=localBlocks;
        }
        if (count!=receipt.get("terrain_chunks").getAsInt() || blocks!=receipt.get("dry_blocks").getAsLong())
            throw new IllegalStateException("Whole-preview count differs");
        System.out.printf("Mojang 1.21.1 RegionFile, NBT and block-state codec decoded %,d chunks, %,d sections and %,d dry blocks.%n",
                          count,sections,blocks);
    }
}
