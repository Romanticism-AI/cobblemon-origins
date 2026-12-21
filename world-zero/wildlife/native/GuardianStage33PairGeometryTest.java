package origins.nativeproof;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.*;
final class GuardianStage33PairGeometryTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    public static void main(String[] args)throws Exception{
        var path=Path.of(args[0]);var raw=Files.readAllBytes(path);
        var rows=GuardianMultiArena.stage33Rows(raw);
        need(rows.size()==8&&rows.values().stream().mapToInt(r->r.witnesses().size()).sum()==1038,"exact independent Stage33 pair witnesses");
        for(var row:rows.values()){
            need(GuardianMultiArena.witnesses(row,row.witnesses()::get),"exact row");
            for(var c:row.witnesses().keySet()){
                need(!GuardianMultiArena.witnesses(row,x->c.equals(x)?null:row.witnesses().get(x)),"each missing exact witness refused");
            }
        }
        try{GuardianMultiArena.reviewRows(path,GuardianMultiArena.STAGE33_PAIR);throw new AssertionError("old generic factory adopted Stage33");}
        catch(java.io.IOException expected){n++;}
        var wrong=raw.clone();wrong[wrong.length-1]=' ';try{GuardianMultiArena.stage33Rows(wrong);throw new AssertionError("changed Stage33 raw manifest");}
        catch(java.io.IOException expected){n++;}
        byte[] k=new byte[32];Arrays.fill(k,(byte)90);var now=Instant.ofEpochSecond(1000);
        var old=("ORIGINS-GUARDIAN-OPERATOR-DEPLOYMENT-1\n00000000-0000-0000-0000-000000000001\nminecraft:overworld\n"+
            GuardianMultiArena.STAGE33_PAIR.mapGeometry()+"\n"+GuardianMultiArena.STAGE33_PAIR.manifest()+"\n1100\nexplicit-private-native-review").getBytes(StandardCharsets.US_ASCII);
        need(GuardianMultiApprovalProvider.verifyDeployment(k,old,GuardianMultiReviewReceipt.mac(k,old),GuardianMultiArena.STAGE33_PAIR,now).isEmpty(),"signed old generic operator cannot adopt Stage33");
        if(args.length>1){
            var arena=GuardianMultiArena.readStage33(path,Path.of(args[1]));need(arena.scope().equals(GuardianMultiArena.STAGE33_PAIR),"exact raw stage archive factory");
            need(GuardianMultiSignedDraft.verifyFull(k,old,GuardianMultiReviewReceipt.mac(k,old),now,100,arena).isEmpty(),"old draft domain refused");
        }
        need(Arrays.stream(GuardianMultiSession.Stage33Terminal.class.getDeclaredConstructors()).allMatch(x->java.lang.reflect.Modifier.isPrivate(x.getModifiers())),"terminal capability private constructor");
        System.out.println("Independent Stage33 pair geometry/native boundary "+n+" pure cases PASS; no registered host");
    }
}
