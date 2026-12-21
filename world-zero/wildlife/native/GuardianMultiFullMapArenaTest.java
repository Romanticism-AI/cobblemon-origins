package origins.nativeproof;

import java.nio.file.Path;
import java.io.IOException;

final class GuardianMultiFullMapArenaTest {
    interface IO {void run()throws Exception;}
    static void denied(IO call)throws Exception{
        try{call.run();throw new AssertionError("map scope substitution accepted");}
        catch(IOException correct){}
    }
    public static void main(String[] args)throws Exception{
        Path old=Path.of(args[0]);
        var a=GuardianMultiArena.FullMap.V1;var b=GuardianMultiArena.FullMap.V3;var c=GuardianMultiArena.FullMap.V3_PHYSICAL;var d=GuardianMultiArena.FullMap.V3_PHYSICAL_STARTERS;var e=GuardianMultiArena.FullMap.V3_PHYSICAL_COMMERCIAL;
        var manifests=java.util.Map.of(a,Path.of(args[1]),b,Path.of(args[2]),c,Path.of(args[3]),d,Path.of(args[4]),e,Path.of(args[5]));
        int substitutions=0;
        for(var selected:manifests.keySet()){
            denied(()->GuardianMultiArena.read(manifests.get(selected)));substitutions++;
            denied(()->GuardianMultiArena.reviewRows(old,selected.scope));substitutions++;
            for(var other:manifests.keySet())if(other!=selected){
                denied(()->GuardianMultiArena.reviewRows(manifests.get(other),selected.scope));substitutions++;
                if(GuardianMultiSession.scopeMatches(selected.scope,java.util.Optional.of(other.scope)))
                    throw new AssertionError("crossed independent scope");
            }
            if(GuardianMultiSession.scopeMatches(selected.scope,java.util.Optional.empty())
                ||GuardianMultiSession.scopeMatches(selected.scope,java.util.Optional.of(GuardianMultiArena.ROOM_ONLY))
                ||!GuardianMultiSession.scopeMatches(selected.scope,java.util.Optional.of(selected.scope)))
                throw new AssertionError("independent installed world scope must be exact");
        }
        int cases=0;
        for(var pair:manifests.entrySet()){
            var rows=GuardianMultiArena.reviewRows(pair.getValue(),pair.getKey().scope);
            if(rows.size()!=8)throw new AssertionError("full map rows");
            for(var row:rows.values()){
                if(!GuardianMultiArena.witnesses(row,row.witnesses()::get))throw new AssertionError("exact full witness");
                cases++;
                for(var cell:row.witnesses().keySet()){
                    if(GuardianMultiArena.witnesses(row,p->p.equals(cell)?null:row.witnesses().get(p))
                        ||GuardianMultiArena.witnesses(row,p->p.equals(cell)?"minecraft:bedrock":row.witnesses().get(p)))
                        throw new AssertionError("changed full witness");
                    cases+=2;
                }
            }
        }
        var cinder=GuardianMultiArena.reviewRows(manifests.get(a),a.scope).get("cinderline");
        if(!cinder.witnesses().get(new GuardianMultiArena.Cell(-1694,94,1242)).equals("minecraft:tuff_bricks")
            ||!cinder.witnesses().get(new GuardianMultiArena.Cell(-1694,94,1243)).equals("minecraft:polished_tuff")
            ||!cinder.witnesses().get(new GuardianMultiArena.Cell(-1694,94,1244)).equals("minecraft:tuff_bricks"))
            throw new AssertionError("new exact material mismatch");
        if(args.length==11){
            var archives=java.util.Map.of(a,Path.of(args[6]),b,Path.of(args[7]),c,Path.of(args[8]),d,Path.of(args[9]),e,Path.of(args[10]));
            for(var selected:archives.keySet()){
                if(!GuardianMultiArena.readFull(manifests.get(selected),archives.get(selected),selected).scope().equals(selected.scope))
                    throw new AssertionError("wrong explicit full scope");
                for(var other:archives.keySet())if(other!=selected){
                    denied(()->GuardianMultiArena.readFull(manifests.get(selected),archives.get(other),selected));
                    denied(()->GuardianMultiArena.readFull(manifests.get(other),archives.get(selected),selected));
                }
            }
            System.out.println("PASS exact five full source archives, crossed archives/manifests rejected");
        }
        System.out.println("PASS "+cases+" full-map native witness/refusal cases, "+substitutions+" map-scope substitutions denied");
    }
}
