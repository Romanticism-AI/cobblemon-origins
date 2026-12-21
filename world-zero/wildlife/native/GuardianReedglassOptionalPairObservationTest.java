package origins.nativeproof;

import java.nio.file.*;
import java.util.*;
final class GuardianReedglassOptionalPairObservationTest {
    static void need(boolean q,String label){if(!q)throw new AssertionError(label);}
    public static void main(String[] args)throws Exception{
        var raw=Files.readAllBytes(Path.of(args[0]));var d=GuardianReedglassOptionalPairObservation.review(raw);
        need(d.cells().size()==225,"exact 225 witnesses");
        need(GuardianReedglassOptionalPairObservation.cellsMatch(d,d.cells()::get),"exact witnesses");
        for(var c:d.cells().keySet()){
            var other=new HashMap<>(d.cells());other.remove(c);
            need(!GuardianReedglassOptionalPairObservation.cellsMatch(d,other::get),"missing must refuse");
        }
        need(!GuardianReedglassOptionalPairObservation.cellsMatch(d,c->"minecraft:water"),"wet/obstructed refused");
        var bad=raw.clone();bad[0]^=1;
        try{GuardianReedglassOptionalPairObservation.review(bad);throw new AssertionError("changed manifest accepted");}
        catch(java.io.IOException expected){}
        need(GuardianMultiEvidence.supportProfile("reedglass")==null,"preserve original eight symmetric lanes");
        if(args.length==2){
            var checked=GuardianReedglassOptionalPairObservation.read(Path.of(args[0]),Path.of(args[1]));
            need(!checked.observe(null,null,null,null,null),"no native actors means no observation");
            try{GuardianReedglassOptionalPairObservation.read(Path.of(args[0]),Path.of(args[0]));throw new AssertionError("other archive accepted");}
            catch(java.io.IOException expected){}
        }
        System.out.println("Reedglass optional exact native shape and all 225 missing-witness refusals PASS; no native observation executed");
    }
}
