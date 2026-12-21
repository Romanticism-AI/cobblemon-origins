package origins.nativeproof;

import java.nio.file.Path;
import java.util.List;

final class GuardianMultiArenaTest {
    public static void main(String[] args)throws Exception{
        var manifest=GuardianMultiArena.read(Path.of(args[0]));int cases=0;
        for(String site:List.of("moraine","iceglass","whiteout","fulgar","thunderhead","cinderline","blackglass","ashencrown")){
            var row=manifest.row(site);if(!GuardianMultiArena.witnesses(row,row.witnesses()::get))throw new AssertionError("exact "+site);
            cases++;
            for(var cell:row.witnesses().keySet()){
                if(GuardianMultiArena.witnesses(row,p->p.equals(cell)?null:row.witnesses().get(p))
                    ||GuardianMultiArena.witnesses(row,p->p.equals(cell)?"minecraft:bedrock":row.witnesses().get(p)))
                    throw new AssertionError("unloaded/changed exact witness "+cell);
                cases+=2;
            }
        }
        if(manifest.row("reedglass")!=null)throw new AssertionError("solo unchanged");
        System.out.println("PASS: "+cases+" exact native arena block witness shape/refusals across eight pair rooms");
    }
}
