package origins.nativeproof;

import com.google.gson.*;
import com.cobblemon.mod.common.battles.BattleRegistry;
import java.io.*;
import java.nio.file.*;
import java.security.*;
import java.util.*;
import java.util.function.Function;
import net.minecraft.class_1937;
import net.minecraft.class_2338;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.class_7923;

/** Separately scoped read-only geometry/specimen candidate. Not a roster,
 * approval, canonical admission, battle starter or reward source. */
final class GuardianReedglassOptionalPairObservation {
    static final String MAP="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    static final String PIN="0e0cf510df76b1b21aaa8345e6b28f29e8e19e18c5493a15440c63149e1ad907";
    static final String LATE_PIN="a135fc16d306d50a358bfb48384215357d5d4148de05c6d592d3d7817fa2fb78";
    record Cell(int x,int y,int z) {}
    record Draft(Cell guardian,Cell support,Cell first,Cell second,Cell combine,Cell returnAnchor,Map<Cell,String> cells){}
    private final Draft draft;
    private GuardianReedglassOptionalPairObservation(Draft d){draft=d;}
    private static Cell at(JsonObject o,String k){
        var a=o.getAsJsonArray(k);return new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());
    }
    static Draft review(byte[] raw)throws NoSuchAlgorithmException,IOException{return reviewScope(raw,PIN,MAP);}
    /** Geometry only on separate current map; no optional pair dispatch. */
    static Draft reviewLate(byte[] raw)throws NoSuchAlgorithmException,IOException{
        return reviewScope(raw,LATE_PIN,GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL.scope.mapGeometry());
    }
    private static Draft reviewScope(byte[] raw,String pin,String map)throws NoSuchAlgorithmException,IOException{
        if(raw==null||raw.length>65_536||!HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)).equals(pin))
            throw new IOException("exact optional Reedglass draft only");
        var o=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();
        if(!o.get("schema").getAsString().equals("origins/reedglass-optional-pair-geometry-draft/1")||
           !o.get("mapSha256").getAsString().equals(map)||!o.get("canonicalSoloUnchanged").getAsBoolean()||
           o.get("canonicalPartyMinimum").getAsInt()!=1||o.get("draftPartyMinimum").getAsInt()!=2||
           o.get("activation").getAsBoolean()||o.get("approval").getAsBoolean())
            throw new IOException("noncanonical optional scope");
        var seen=new HashMap<Cell,String>();
        for(var entry:o.getAsJsonArray("witnesses")){
            var a=entry.getAsJsonArray();var c=new Cell(a.get(0).getAsInt(),a.get(1).getAsInt(),a.get(2).getAsInt());
            if(seen.put(c,a.get(3).getAsString())!=null)throw new IOException("duplicate witness");
        }
        if(seen.size()!=225)throw new IOException("incomplete witness set");
        return new Draft(at(o,"guardian"),at(o,"support"),at(o,"first"),at(o,"second"),at(o,"combine"),at(o,"returnAnchor"),Map.copyOf(seen));
    }
    static GuardianReedglassOptionalPairObservation read(Path manifest,Path archive)throws IOException,NoSuchAlgorithmException{
        if(!Files.isRegularFile(manifest,LinkOption.NOFOLLOW_LINKS)||Files.size(manifest)>65_536||
           !Files.isRegularFile(archive,LinkOption.NOFOLLOW_LINKS)||Files.size(archive)>64*1024*1024)
            throw new IOException("exact files required");
        var hash=MessageDigest.getInstance("SHA-256");
        try(var in=new DigestInputStream(Files.newInputStream(archive),hash)){in.transferTo(OutputStream.nullOutputStream());}
        if(!HexFormat.of().formatHex(hash.digest()).equals(MAP))throw new IOException("wrong full-map archive");
        return new GuardianReedglassOptionalPairObservation(review(Files.readAllBytes(manifest)));
    }
    static boolean cellsMatch(Draft d,Function<Cell,String> read){
        return d!=null&&read!=null&&d.cells().size()==225&&d.cells().entrySet().stream().allMatch(x->x.getValue().equals(read.apply(x.getKey())));
    }
    private static String block(class_3218 w,Cell c){
        var chunk=w.method_14178().method_21730(c.x()>>4,c.z()>>4);
        if(chunk==null)return null;
        var state=chunk.method_8320(new class_2338(c.x(),c.y(),c.z()));
        return state.method_26227().method_15769()?class_7923.field_41175.method_10221(state.method_26204()).toString():null;
    }
    private static boolean playerAt(class_3222 p,class_3218 w,Cell c){
        return p!=null&&p.method_5805()&&p.method_37908()==w&&p.method_24828()&&
            w.method_8503().method_3760().method_14602(p.method_5667())==p&&BattleRegistry.getBattleByParticipatingPlayer(p)==null&&
            Math.abs(p.method_23317()-c.x()-.5)<=.34&&Math.abs(p.method_23318()-c.y())<=.075&&Math.abs(p.method_23321()-c.z()-.5)<=.34;
    }
    private static boolean wildAt(GuardianMultiEvidence.Specimen s,class_3218 w,Cell c){
        if(s==null||!GuardianMultiEvidence.wild(s,w,"reedglass")||s.entity().isBattling()||
           !"waterabsorb".equals(s.pokemon().getAbility().getName()))return false;
        var e=s.entity();
        return Math.abs(e.method_23317()-c.x()-.5)<=.4&&Math.abs(e.method_23318()-c.y())<=.075&&Math.abs(e.method_23321()-c.z()-.5)<=.4;
    }
    /** At most a local observation. No installed-world trust or signed
     * approval is issued, nor does a true observation confer admission. */
    boolean observe(class_3218 w,class_3222 first,class_3222 second,GuardianMultiEvidence.Specimen g,GuardianMultiEvidence.Specimen s){
        try{
            if(w==null||first==second||g==s||!w.method_8503().method_18854()||
               !w.method_8503().method_3860()||!w.method_8503().method_3828()||
               w.method_8503().method_30002()!=w||!class_1937.field_25179.equals(w.method_27983())||
               !cellsMatch(draft,c->block(w,c))||!playerAt(first,w,draft.first())||!playerAt(second,w,draft.second())||
               !wildAt(g,w,draft.guardian())||!wildAt(s,w,draft.support())||g.entity()==s.entity()||g.pokemon()==s.pokemon())return false;
            return GuardianMultiRoster.unique(List.of(first.method_5667(),second.method_5667(),g.entity().method_5667(),s.entity().method_5667()))&&
                GuardianMultiRoster.unique(List.of(first.method_5667(),second.method_5667(),g.pokemon().getUuid(),s.pokemon().getUuid()));
        }catch(RuntimeException|LinkageError denied){return false;}
    }
}
