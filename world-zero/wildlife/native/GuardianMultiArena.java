package origins.nativeproof;

import com.google.gson.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.io.IOException;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.function.Function;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;

/** Exact pre-existing four-seat arena proposal, read-only, not an installed provider. */
final class GuardianMultiArena {
    static final String PIN="12b625dd9a0316b0df6951e2370f6325fb9bc5baa864c563f80ad787b52c0b4a";
    static final Scope ROOM_ONLY=new Scope("room-only",PIN);
    static final Scope STAGE33_PAIR=new Scope(Stage33NativeEventSpool.ARCHIVE,"cd2d52ad92b1693426a4cf3f20204461dd5ab0f7e0d75ae4cde488f96b7ab12d");
    static final Scope STAGE33_REEDGLASS_PAIR=new Scope(Stage33NativeEventSpool.ARCHIVE,"bf9b66ed3b5122c2945f2461b8383ab8bec8a286db79e36c9864eaaafcbb868b");
    static Scope stage33PairScope(String site){return "reedglass".equals(site)?STAGE33_REEDGLASS_PAIR:STAGE33_PAIR;}
    enum FullMap {
        V1("860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06",
           "203e51274a980d9eb1eae04cf3972d30c0ff25159e654fe3e96513db7c492003",
           "13fa9494a17e18dd5a28a8b1302e3315ade67d71651890adb9e47d8a6ebc3f6f"),
        V3("f410ab4f2ab4b726e3e6a689b60481e3784541ac33e6ff3b9f28fdd5dbad6d8a",
           "e88efcc9d7b8e63fe713923da12ec0dc3054a2c49f94c703d2a4d8966ba5a416",
           "d83950c2d224d3643022bd1e0465e0add73a110573ee45fa85277256731a243b"),
        V3_PHYSICAL("9156a68b7133113ccc68bb548d53e836d6101477a2b811a6d490c987aca3c10b",
                    "4950f45981f431d01eb68b07bbb3905b0d9929f20ee1fc8d7bd7f2836cbe3b0e",
                    "fec5506fe1bfe269ebc4457173fe262e05c3c69cc2bf8e14fca91ac976edd2cf"),
        V3_PHYSICAL_STARTERS("02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7",
                             "c070697f70e0793bd11e4913ca43dcd6d65ec42a35f7ca583324a7af5c7e91be",
                             "b8c72c24ec14b3f2c4ee88271d45a59e98ce96d3849f0ddde14213d2ffb3d229"),
        V3_PHYSICAL_COMMERCIAL("31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9",
                               "b515211652299da31559c42dbac8a1289426c5bf21406cc421f54c683a13df1b",
                               "77177fdfaa328f435cf3805b90e2fa963db4b556864ccdd44cb6750a746b41e2");
        final Scope scope;final String regionInventory;
        FullMap(String map,String manifest,String regions){scope=new Scope(map,manifest);regionInventory=regions;}
    }
    record Scope(String mapGeometry,String manifest) {}
    record Cell(int x,int y,int z) {}
    record Row(String site,Cell guardian,Cell support,Cell first,Cell second,Cell combine,Map<Cell,String> witnesses) {}
    private final Map<String,Row> rows;
    private final Scope scope;
    private GuardianMultiArena(Map<String,Row> rows,Scope scope){this.rows=Map.copyOf(rows);this.scope=scope;}
    Scope scope(){return scope;}
    private static Cell cell(JsonObject o,String key){
        var a=o.getAsJsonArray(key);return new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());
    }
    static GuardianMultiArena read(Path path)throws IOException,NoSuchAlgorithmException{
        return new GuardianMultiArena(reviewRows(path,ROOM_ONLY),ROOM_ONLY);
    }
    /** No generic fallback or repin. Both full archive and full manifest must
     * match the explicitly chosen map, even V1/V3 with identical arena regions. */
    static GuardianMultiArena readFull(Path path,Path archive,FullMap exact)throws IOException,NoSuchAlgorithmException{
        if(exact==null||!Files.isRegularFile(archive,LinkOption.NOFOLLOW_LINKS)||Files.size(archive)>64*1024*1024)
            throw new IOException("exact full map archive required");
        var sha=MessageDigest.getInstance("SHA-256");
        try(var in=new DigestInputStream(Files.newInputStream(archive),sha)){in.transferTo(java.io.OutputStream.nullOutputStream());}
        if(!HexFormat.of().formatHex(sha.digest()).equals(exact.scope.mapGeometry()))throw new IOException("wrong explicit full map archive");
        return new GuardianMultiArena(reviewRows(path,exact.scope),exact.scope);
    }
    /** Independent Stage33 factory: old generic FullMap and approval paths
     * cannot authorize this stage archive/packset or its separate manifest. */
    static GuardianMultiArena readStage33(Path path,Path stagedArchive)throws IOException,NoSuchAlgorithmException{
        if(!Files.isRegularFile(stagedArchive,LinkOption.NOFOLLOW_LINKS)||Files.size(stagedArchive)>64*1024*1024||
            !Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||Files.size(path)>65536)throw new IOException("explicit Stage33 files required");
        var digest=MessageDigest.getInstance("SHA-256");
        try(var in=Files.newInputStream(stagedArchive,LinkOption.NOFOLLOW_LINKS)){var buffer=new byte[65536];for(int n;(n=in.read(buffer))!=-1;)digest.update(buffer,0,n);}
        if(!HexFormat.of().formatHex(digest.digest()).equals(Stage33NativeEventSpool.STAGE))throw new IOException("wrong exact Stage33 archive");
        return new GuardianMultiArena(stage33Rows(Files.readAllBytes(path)),STAGE33_PAIR);
    }
    static GuardianMultiArena readStage33Reedglass(Path path,Path stagedArchive)throws IOException,NoSuchAlgorithmException{
        if(!Files.isRegularFile(stagedArchive,LinkOption.NOFOLLOW_LINKS)||Files.size(stagedArchive)>64*1024*1024||
            !Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||Files.size(path)>65536)throw new IOException("explicit Stage33 Reedglass files required");
        var digest=MessageDigest.getInstance("SHA-256");
        try(var in=Files.newInputStream(stagedArchive,LinkOption.NOFOLLOW_LINKS)){var buffer=new byte[65536];for(int n;(n=in.read(buffer))!=-1;)digest.update(buffer,0,n);}
        if(!HexFormat.of().formatHex(digest.digest()).equals(Stage33NativeEventSpool.STAGE))throw new IOException("wrong exact Stage33 archive");
        return new GuardianMultiArena(stage33ReedglassRows(Files.readAllBytes(path)),STAGE33_REEDGLASS_PAIR);
    }
    static Map<String,Row> stage33ReedglassRows(byte[] raw)throws IOException,NoSuchAlgorithmException{
        if(raw==null||raw.length>65536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(STAGE33_REEDGLASS_PAIR.manifest()))
            throw new IOException("wrong separate Stage33 Reedglass pair geometry");
        var root=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();
        if(!root.get("schema").getAsString().equals("origins/stage33-separate-guardian-geometry-review/1")||
            !root.get("scope").getAsString().equals("reedglass-optional-pair-31db.json")||
            !root.get("mapGeometrySha256").getAsString().equals(STAGE33_REEDGLASS_PAIR.mapGeometry())||
            !root.get("stageArchiveSha256").getAsString().equals(Stage33NativeEventSpool.STAGE)||
            !root.get("stagePacksetSha256").getAsString().equals(Stage33NativeEventSpool.PACKSET)||
            root.get("approval").getAsBoolean()||root.get("activation").getAsBoolean()||root.get("nativeInstalled").getAsBoolean()||
            root.get("operatorAuthority").getAsBoolean())throw new IOException("nonexact Reedglass stage scope");
        var rows=root.getAsJsonArray("physicalRows");
        if(rows.size()!=1)throw new IOException("wrong Reedglass row count");
        var row=rows.get(0).getAsJsonObject();
        if(row.has("site")||row.get("draftPartyMinimum").getAsInt()!=2||!row.get("canonicalSoloUnchanged").getAsBoolean()
            ||row.getAsJsonArray("witnesses").size()!=225)throw new IOException("wrong independent Reedglass pair witness");
        row.addProperty("site","reedglass");
        return rows(rows,1);
    }
    static Map<String,Row> stage33Rows(byte[] raw)throws IOException,NoSuchAlgorithmException{
        if(raw==null||raw.length>65536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(STAGE33_PAIR.manifest()))
            throw new IOException("wrong separate Stage33 pair geometry");
        var root=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();
        if(!root.get("schema").getAsString().equals("origins/stage33-separate-guardian-geometry-review/1")||
            !root.get("priorManifestSha256").getAsString().equals(FullMap.V3_PHYSICAL_COMMERCIAL.scope.manifest())||
            !root.get("mapGeometrySha256").getAsString().equals(STAGE33_PAIR.mapGeometry())||
            !root.get("stageArchiveSha256").getAsString().equals(Stage33NativeEventSpool.STAGE)||
            !root.get("stagePacksetSha256").getAsString().equals(Stage33NativeEventSpool.PACKSET)||
            !root.get("stageRegionInventorySha256").getAsString().equals("62dbbc5d255c1c189db0247253c1babda0eed9568a5aaa3c8cc91222dfc8c0d9")||
            root.get("approval").getAsBoolean()||root.get("activation").getAsBoolean()||root.get("nativeInstalled").getAsBoolean()||
            root.get("operatorAuthority").getAsBoolean())throw new IOException("nonexact independent Stage33 geometry scope");
        return rows(root.getAsJsonArray("physicalRows"));
    }
    // Offline row review only; never creates the live-facing arena object.
    static Map<String,Row> reviewRows(Path path,Scope selected)throws IOException,NoSuchAlgorithmException{
        if(selected==null||(!selected.equals(ROOM_ONLY)&&Arrays.stream(FullMap.values()).noneMatch(m->m.scope.equals(selected)))
            ||!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||Files.size(path)>65536)
            throw new IOException("exact symmetric proposal geometry required");
        var raw=Files.readAllBytes(path);
        if(raw.length>65536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(selected.manifest()))
            throw new IOException("incorrect symmetric arena manifest");
        var root=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();
        if(selected.equals(ROOM_ONLY)){
            if(!root.get("schema").getAsString().equals("origins/symmetric-guardian-arena-proposal/1")||root.has("mapGeometrySha256"))
                throw new IOException("not historical room scope");
        }else if(!root.get("schema").getAsString().equals("origins/symmetric-guardian-full-map-arena-proposal/1")
                 ||!root.get("mapGeometrySha256").getAsString().equals(selected.mapGeometry())
                 ||!root.get("priorRoomManifestSha256").getAsString().equals(PIN)
                 ||!root.get("explicitMapScopeRequired").getAsBoolean())throw new IOException("incorrect full map scope");
        if(selected.equals(FullMap.V3_PHYSICAL_COMMERCIAL.scope)&&
            (!root.get("explicitSeparatePacksetApprovalRequired").getAsBoolean()||root.get("operatorPacksetAuthority").getAsBoolean()||
            !root.get("regionInventorySha256").getAsString().equals(FullMap.V3_PHYSICAL_COMMERCIAL.regionInventory)))
            throw new IOException("31db geometry alone cannot confer stage packset authority");
        return rows(root.getAsJsonArray("rows"));
    }
    private static Map<String,Row> rows(JsonArray source)throws IOException{return rows(source,8);}
    private static Map<String,Row> rows(JsonArray source,int expected)throws IOException{
        Map<String,Row> rows=new HashMap<>();
        for(var v:source){
            var o=v.getAsJsonObject();var site=o.get("site").getAsString();Map<Cell,String> exact=new HashMap<>();
            for(var w:o.getAsJsonArray("witnesses")){
                var a=w.getAsJsonArray();
                if(exact.put(new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt()),a.get(3).getAsString())!=null)
                    throw new IOException("duplicate native witness");
            }
            if(rows.put(site,new Row(site,cell(o,"guardian"),cell(o,"support"),cell(o,"first"),cell(o,"second"),
                    cell(o,"combine"),Map.copyOf(exact)))!=null)throw new IOException("duplicate site");
        }
        if(rows.size()!=expected)throw new IOException("missing native arena proposal");
        return Map.copyOf(rows);
    }
    Row row(String site){return rows.get(site);}
    static boolean witnesses(Row row,Function<Cell,String> nativeRead){
        return row!=null&&nativeRead!=null&&!row.witnesses().isEmpty()
            &&row.witnesses().entrySet().stream().allMatch(e->e.getValue().equals(nativeRead.apply(e.getKey())));
    }
    private static String block(class_3218 w,Cell c){
        var chunk=w.method_14178().method_21730(c.x()>>4,c.z()>>4);
        if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));
        return state.method_26227().method_15769()?class_7923.field_41175.method_10221(state.method_26204()).toString():null;
    }
    private static boolean playerAt(class_3222 p,class_3218 w,Cell c){
        return p!=null&&p.method_37908()==w&&p.method_24828()&&Math.abs(p.method_23317()-c.x()-.5)<=.34
            &&Math.abs(p.method_23318()-c.y())<=.075&&Math.abs(p.method_23321()-c.z()-.5)<=.34;
    }
    private static boolean wildAt(PokemonEntity e,class_3218 w,Cell c){
        return e!=null&&e.method_37908()==w&&w.method_14190(e.method_5667())==e
            &&Math.abs(e.method_23317()-c.x()-.5)<=.4
            // Floating support species can hover inside reserved three-block headroom.
            &&e.method_23318()>=c.y()-.075&&e.method_23318()<=c.y()+.75
            &&Math.abs(e.method_23321()-c.z()-.5)<=.4;
    }
    /** Initial contact requires both original players and both distinct wild
     * bodies at their exact existing seats. No teleport or chunk load. */
    boolean beforeBattle(GuardianMultiEvidence.Reservation r){
        try{
            var row=row(r.site());var w=r.world();var srv=w.method_8503();
            return row!=null&&srv.method_18854()&&srv.method_30002()==w
                &&class_1937.field_25179.equals(w.method_27983())
                &&witnesses(row,c->block(w,c))
                &&playerAt(r.first().player(),w,row.first())&&playerAt(r.second().player(),w,row.second())
                &&wildAt(r.guardian().entity(),w,row.guardian())&&wildAt(r.support().entity(),w,row.support());
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    /** After native start, existing static cells remain exact. Human movement
     * remains conservatively constrained to a local rectangle around those
     * certified stances; fainted specimens need not remain physically loaded.
     * Future host must call only for the same frozen reservation and exact battle. */
    boolean duringBattle(GuardianMultiEvidence.Reservation r){
        try{
            var row=row(r.site());var w=r.world();var srv=w.method_8503();
            return row!=null&&srv.method_18854()&&srv.method_30002()==w
                &&class_1937.field_25179.equals(w.method_27983())
                &&witnesses(row,c->block(w,c))&&local(r.first().player(),w,row)&&local(r.second().player(),w,row);
        }catch(RuntimeException|LinkageError denied){return false;}
    }
    private static boolean local(class_3222 p,class_3218 w,Row r){
        if(p==null||p.method_37908()!=w)return false;
        var seats=List.of(r.guardian(),r.support(),r.first(),r.second(),r.combine());
        int minX=seats.stream().mapToInt(Cell::x).min().orElseThrow()-2,maxX=seats.stream().mapToInt(Cell::x).max().orElseThrow()+3;
        int minZ=seats.stream().mapToInt(Cell::z).min().orElseThrow()-2,maxZ=seats.stream().mapToInt(Cell::z).max().orElseThrow()+3;
        double x=p.method_23317(),y=p.method_23318(),z=p.method_23321();
        return x>=minX&&x<maxX&&z>=minZ&&z<maxZ&&y>=r.guardian().y()-.1&&y<=r.guardian().y()+2;
    }
}
