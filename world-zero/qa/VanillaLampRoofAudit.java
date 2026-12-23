import com.google.gson.JsonParser;
import com.mojang.serialization.Codec;
import com.mojang.serialization.DynamicOps;
import java.io.DataInput;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.regex.Pattern;

/** Pinned Minecraft 1.21.1 reader/registry round-trip. Never boots a level. */
public class VanillaLampRoofAudit {
    private static void addPool(java.util.Set<String> result,int[][] rows,int X,int Y,int Z,boolean deep){
        var columns=new java.util.HashSet<String>();
        for(int[] row:rows)for(int x=row[1];x<=row[2];x++)columns.add((X+x)+","+(Z+row[0]));
        for(int[] row:rows)for(int x=row[1];x<=row[2];x++){
            int xx=X+x,zz=Z+row[0];
            result.add(xx+","+Y+","+zz);
            for(int radius:new int[]{1,3}){
                if(radius==3&&!deep)continue;
                boolean inside=true;
                for(int a=-radius;a<=radius;a++)for(int b=-radius;b<=radius;b++)
                    if(!columns.contains((xx+a)+","+(zz+b)))inside=false;
                if(inside)result.add(xx+","+(Y-(radius==1?1:2))+","+zz);
            }
        }
    }
    @SuppressWarnings("unchecked")
    private static String pos(int i,int y,int j){return (-1480+i)+","+y+","+(-1939+j);}
private static String stair(String material,String face,String half){return "Block{minecraft:"+material+"_stairs}[facing="+face+",half="+half+",shape=straight,waterlogged=false]";}
private static String slab(String material,String kind){return "Block{minecraft:"+material+"_slab}[type="+kind+",waterlogged=false]";}
private static java.util.Map<String,String> lampShapes(){
 var m=new java.util.HashMap<String,String>();
 for(int i=-6;i<=6;i++)for(int j=-3;j<=4;j++){
  if((i<=-3&&j>=2)||(i>=4&&j<=-2))continue;
  m.put(pos(i,145-Math.abs(i),j),i==0?slab("spruce","bottom"):stair(Math.abs(i)==6?"spruce":"dark_oak",i<0?"east":"west","bottom"));
 }
 for(int i=6;i<10;i++)for(int j=-1;j<3;j++){
  if(i==9&&j==2)continue;
  if(i==6||i==9||j==-1||j==2)m.put(pos(i,147,j),stair("dark_oak",i==6?"east":i==9?"west":j==-1?"south":"north","bottom"));else m.put(pos(i,147,j),slab("spruce","bottom"));
 }
 for(int i=5;i<11;i++)for(int j=-2;j<4;j++)if(i==5||i==10||j==-2||j==3)m.put(pos(i,143,j),stair("stone_brick",i==5?"east":i==10?"west":j==-2?"south":"north","top"));
 for(int j=-3;j<2;j++)m.put(pos(-7,138,j),slab("dark_oak","top"));m.put(pos(7,138,4),slab("dark_oak","top"));if(m.size()!=127)throw new IllegalStateException("lamp shape census");return m;
}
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
        long blocks = 0L, waters = 0L;
        var expectedWater=new java.util.HashSet<String>();
        int[][] marsh={{553,921,925},{554,919,927},{555,918,929},{556,918,930},{557,919,931},
                       {558,921,931},{559,922,930},{560,922,929},{561,923,928},{562,923,926}};
        for(int[] row:marsh)for(int x=row[1];x<=row[2];x++)expectedWater.add(x+",67,"+row[0]);
        for(int z=555;z<=559;z++)for(int x=923;x<=927;x++)expectedWater.add(x+",66,"+z);
        if(expectedWater.size()!=115)throw new IllegalStateException("Wrong marsh source scope");
        boolean sedge=args.length==3&&args[1].equals("full")&&args[2].equals("reedlock-sedge");
        boolean full=(args.length==2&&args[1].equals("full"))||sedge;
        if(args.length>2&&!sedge)throw new IllegalStateException("unknown native water review scope");
        if(full){
            int[][] rimewood={{-1531,-1673,-1669},{-1530,-1675,-1667},{-1529,-1675,-1666},
                              {-1528,-1675,-1666},{-1527,-1675,-1666},{-1526,-1674,-1668},{-1525,-1672,-1670}};
            for(int[] row:rimewood)for(int x=row[1];x<=row[2];x++)for(int y=94;y<=95;y++)expectedWater.add(x+","+y+","+row[0]);
            expectedWater.addAll(java.util.Set.of("-1288,104,-442","-1287,104,-442","-1288,104,-441","-1287,104,-441","-1286,104,-441"));
        }
        int[][] pool0={{-6,-4,2},{-5,-7,6},{-4,-9,7},{-3,-9,9},{-2,-10,9},{-1,-11,9},{0,-11,8},{1,-10,8},{2,-9,7},{3,-8,6},{4,-7,5},{5,-4,3},{6,-2,1}};
        addPool(expectedWater,pool0,-2321,164,-1460,false);
        int[][] pool1={{-7,-3,2},{-6,-6,5},{-5,-8,7},{-4,-9,9},{-3,-10,10},{-2,-11,10},{-1,-11,11},{0,-11,11},{1,-11,11},{2,-10,10},{3,-9,10},{4,-8,8},{5,-6,7},{6,-4,4},{7,-1,2}};
        addPool(expectedWater,pool1,-1551,105,-2611,true);
        int[][] pool2={{-7,-7,-2},{-6,-9,0},{-5,-10,3},{-4,-11,6},{-3,-11,8},{-2,-10,10},{-1,-9,11},{0,-8,11},{1,-7,11},{2,-5,10},{3,-4,9},{4,-3,8},{5,-1,7},{6,1,5},{7,2,3}};
        addPool(expectedWater,pool2,880,72,438,false);
        int[][] pool3={{-7,-1,1},{-6,-1,1},{-5,-2,2},{-4,-3,3},{-3,-6,4},{-2,-8,6},{-1,-9,8},{0,-10,9},{1,-10,10},{2,-9,10},{3,-8,9},{4,-7,8},{5,-5,6},{6,-3,3},{7,-1,1}};
        addPool(expectedWater,pool3,-971,84,806,false);
        int[][] pool4={{-6,-2,2},{-5,-4,5},{-4,-6,7},{-3,-8,7},{-2,-9,8},{-1,-9,9},{0,-9,9},{1,-8,10},{2,-8,10},{3,-7,9},{4,-6,8},{5,-3,6},{6,-1,3}};
        addPool(expectedWater,pool4,-1306,114,496,false);
        int[][] late0={{-4,-1,1},{-3,-2,2},{-2,-3,2},{-1,-3,3},{0,-3,3},{1,-2,3},{2,-2,2},{3,-1,1}};addPool(expectedWater,late0,-1300,103,-465,false);
 int[][] late1={{-3,-1,1},{-2,-2,1},{-1,-3,2},{0,-2,3},{1,-1,2},{2,0,2},{3,1,1}};addPool(expectedWater,late1,-1791,94,-1130,false);
 int[][] late2={{-3,-1,1},{-2,-2,2},{-1,-3,3},{0,-3,3},{1,-3,2},{2,-2,2},{3,-1,1}};addPool(expectedWater,late2,-1457,129,-1927,false); expectedWater.add("-1457,127,-1927");if(expectedWater.size()!=2127)throw new IllegalStateException("wrong complete exact habitat source scope");
        if(sedge){
            int[][] reedlock={{-5,-1,2},{-4,-3,4},{-3,-4,5},{-2,-5,5},{-1,-5,6},{0,-6,6},{1,-6,5},{2,-5,5},{3,-4,4},{4,-3,3},{5,-1,1}};
            addPool(expectedWater,reedlock,1281,64,469,false);
            if(expectedWater.size()!=2283)throw new IllegalStateException("wrong exact Reedlock Sedge source scope");
        }
        var expectedLogs=new java.util.HashMap<String,String>();
        for(int x=914;x<=917;x++)expectedLogs.put(x+",69,553","Block{minecraft:spruce_log}[axis=x]");
        for(int x=-2350;x<=-2346;x++)expectedLogs.put(x+",168,-1490","Block{minecraft:spruce_log}[axis=x]");
        for(int x=919;x<=923;x++)expectedLogs.put(x+",74,479","Block{minecraft:oak_log}[axis=x]");
        for(int z=844;z<=848;z++)expectedLogs.put("-995,92,"+z,"Block{minecraft:acacia_log}[axis=z]");
        var foundLogs=new java.util.HashSet<String>();var expectedShapes=lampShapes();var foundShapes=new java.util.HashSet<String>();
        var foundWater=new java.util.HashSet<String>();
        for (var e : receipt.getAsJsonObject("regions").entrySet()) {
            Path region = folder.resolve(e.getKey());
            var match = m.matcher(region.getFileName().toString());
            if (!match.matches()) throw new IllegalStateException("Malformed region name");
            int rx = Integer.parseInt(match.group(1)), rz = Integer.parseInt(match.group(2));
            int localCount = 0;
            long localBlocks = 0L, localWater = 0L;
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
                            int sy=(int)tagInt.invoke(section,"Y");
                            for (int by=0;by<16;by++) for (int bz=0;bz<16;bz++) for (int bx=0;bx<16;bx++){
                                Object state=getBlock.invoke(box,bx,by,bz);
                                if (!(boolean)isAir.invoke(state)){
                                    String desc=state.toString();if(desc.contains("_stairs}")||desc.contains("_slab}")){String p=(x*16+bx)+","+(sy*16+by)+","+(z*16+bz);if(!desc.equals(expectedShapes.get(p))||!foundShapes.add(p))throw new IllegalStateException("Unexpected native lamp shape "+p+" "+desc);}
                                    if(desc.startsWith("Block{minecraft:water}")){
                                        String waterPos=(x*16+bx)+","+(sy*16+by)+","+(z*16+bz);
                                        if(!desc.equals("Block{minecraft:water}[level=0]")||!expectedWater.contains(waterPos)||!foundWater.add(waterPos))throw new IllegalStateException("Unexpected native source water: "+waterPos+" "+desc);
                                        localWater++;
                                    }else{
                                        if(desc.contains("waterlogged=true")||desc.startsWith("Block{minecraft:lava}"))throw new IllegalStateException("Unreviewed fluid state "+desc);
                                        if((desc.startsWith("Block{minecraft:spruce_log}")||desc.startsWith("Block{minecraft:oak_log}")||desc.startsWith("Block{minecraft:acacia_log}")||desc.startsWith("Block{minecraft:birch_log}"))&&!desc.endsWith("[axis=y]")){
                                            String posLog=(x*16+bx)+","+(sy*16+by)+","+(z*16+bz);
                                            if(!desc.equals(expectedLogs.get(posLog))||!foundLogs.add(posLog))throw new IllegalStateException("Unexpected fallen log "+posLog+" "+desc);
                                        }
                                        localBlocks++;
                                    }
                                }
                            }
                            sections++;
                        }
                        localCount++;
                    }
                }
            }
            var expected=e.getValue().getAsJsonObject();
            if (localCount!=expected.get("chunks").getAsInt() || localBlocks!=expected.get("dry_blocks").getAsLong() || localWater!=(expected.has("source_water")?expected.get("source_water").getAsLong():0))
                throw new IllegalStateException("Region count differs: "+region);
            count+=localCount;
            blocks+=localBlocks;waters+=localWater;
        }
        if (count!=receipt.get("terrain_chunks").getAsInt() || blocks!=receipt.get("dry_blocks").getAsLong()|| waters!=expectedWater.size()||!foundWater.equals(expectedWater)||!foundLogs.equals(expectedLogs.keySet()))
            throw new IllegalStateException("Whole-preview count differs");
        if(!foundShapes.equals(expectedShapes.keySet()))throw new IllegalStateException("missing exact lamp shapes");
        System.out.printf("Mojang 1.21.1 RegionFile NBT and block-state codec decoded %,d chunks, %,d sections, %,d dry blocks, %d exact source-level water cells %d exact horizontal logs and %d exact partial roof states.%n",count,sections,blocks,waters,foundLogs.size(),foundShapes.size());
    }
}
