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
    record Cell(int x,int y,int z) {}
    record Row(String site,Cell guardian,Cell support,Cell first,Cell second,Cell combine,Map<Cell,String> witnesses) {}
    private final Map<String,Row> rows;
    private GuardianMultiArena(Map<String,Row> rows){this.rows=Map.copyOf(rows);}
    private static Cell cell(JsonObject o,String key){
        var a=o.getAsJsonArray(key);return new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());
    }
    static GuardianMultiArena read(Path path)throws IOException,NoSuchAlgorithmException{
        if(!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS)||Files.size(path)>65536)
            throw new IOException("exact symmetric proposal geometry required");
        var raw=Files.readAllBytes(path);
        if(raw.length>65536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(PIN))
            throw new IOException("incorrect symmetric arena manifest");
        var root=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();
        Map<String,Row> rows=new HashMap<>();
        for(var v:root.getAsJsonArray("rows")){
            var o=v.getAsJsonObject();var site=o.get("site").getAsString();Map<Cell,String> exact=new HashMap<>();
            for(var w:o.getAsJsonArray("witnesses")){
                var a=w.getAsJsonArray();
                if(exact.put(new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt()),a.get(3).getAsString())!=null)
                    throw new IOException("duplicate native witness");
            }
            if(rows.put(site,new Row(site,cell(o,"guardian"),cell(o,"support"),cell(o,"first"),cell(o,"second"),
                    cell(o,"combine"),Map.copyOf(exact)))!=null)throw new IOException("duplicate site");
        }
        if(rows.size()!=8)throw new IOException("missing native arena proposal");
        return new GuardianMultiArena(rows);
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
        return state.method_26227().method_15771()?class_7923.field_41175.method_10221(state.method_26204()).toString():null;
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
