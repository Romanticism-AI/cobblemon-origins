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
        Path old=Path.of(args[0]),v1=Path.of(args[1]),v3=Path.of(args[2]);
        var a=GuardianMultiArena.FullMap.V1;var b=GuardianMultiArena.FullMap.V3;
        denied(()->GuardianMultiArena.read(v1));denied(()->GuardianMultiArena.read(v3));
        denied(()->GuardianMultiArena.reviewRows(old,a.scope));denied(()->GuardianMultiArena.reviewRows(old,b.scope));
        denied(()->GuardianMultiArena.reviewRows(v1,b.scope));denied(()->GuardianMultiArena.reviewRows(v3,a.scope));
        if(a.scope.equals(b.scope))throw new AssertionError("full maps must stay distinct");
        if(GuardianMultiSession.scopeMatches(a.scope,java.util.Optional.empty())
            ||GuardianMultiSession.scopeMatches(a.scope,java.util.Optional.of(b.scope))
            ||GuardianMultiSession.scopeMatches(a.scope,java.util.Optional.of(GuardianMultiArena.ROOM_ONLY))
            ||!GuardianMultiSession.scopeMatches(a.scope,java.util.Optional.of(a.scope)))
            throw new AssertionError("independent installed world scope must be exact");
        int cases=0;
        for(var pair:java.util.Map.of(a.scope,v1,b.scope,v3).entrySet()){
            var rows=GuardianMultiArena.reviewRows(pair.getValue(),pair.getKey());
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
        var cinder=GuardianMultiArena.reviewRows(v1,a.scope).get("cinderline");
        if(!cinder.witnesses().get(new GuardianMultiArena.Cell(-1694,94,1242)).equals("minecraft:tuff_bricks")
            ||!cinder.witnesses().get(new GuardianMultiArena.Cell(-1694,94,1243)).equals("minecraft:polished_tuff")
            ||!cinder.witnesses().get(new GuardianMultiArena.Cell(-1694,94,1244)).equals("minecraft:tuff_bricks"))
            throw new AssertionError("new exact material mismatch");
        if(args.length==5){
            Path map1=Path.of(args[3]),map3=Path.of(args[4]);
            if(!GuardianMultiArena.readFull(v1,map1,a).scope().equals(a.scope)
                ||!GuardianMultiArena.readFull(v3,map3,b).scope().equals(b.scope))throw new AssertionError("wrong full scope");
            denied(()->GuardianMultiArena.readFull(v1,map3,a));denied(()->GuardianMultiArena.readFull(v3,map1,b));
            denied(()->GuardianMultiArena.readFull(v3,map1,a));denied(()->GuardianMultiArena.readFull(v1,map3,b));
            System.out.println("PASS exact full source archives, crossed archive and manifest rejected");
        }
        System.out.println("PASS "+cases+" full-map native witness/refusal cases, six map-scope substitutions denied");
    }
}
