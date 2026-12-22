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
        var reedPath=path.resolveSibling("reedglass-optional-pair-31db-stage33.json");
        var reedRaw=Files.readAllBytes(reedPath);var reedRows=GuardianMultiArena.stage33ReedglassRows(reedRaw);
        var reed=reedRows.get("reedglass");var rs=GuardianMultiArena.STAGE33_REEDGLASS_PAIR;
        need(reedRows.size()==1&&reed!=null&&reed.witnesses().size()==225,"separate exact ninth arena");
        need(reed.first().equals(new GuardianMultiArena.Cell(1505,69,675))&&reed.second().equals(new GuardianMultiArena.Cell(1505,69,671)),"ordered original pair seats");
        for(var c:reed.witnesses().keySet())need(!GuardianMultiArena.witnesses(reed,x->c.equals(x)?null:reed.witnesses().get(x)),"each ninth missing native cell refused");
        try{GuardianMultiArena.stage33Rows(reedRaw);throw new AssertionError("ninth scope adopted historical eight");}catch(java.io.IOException expected){n++;}
        try{GuardianMultiArena.stage33ReedglassRows(raw);throw new AssertionError("eight scope adopted ninth");}catch(java.io.IOException expected){n++;}
        try{GuardianMultiArena.reviewRows(reedPath,rs);throw new AssertionError("legacy generic scope adopted ninth");}catch(java.io.IOException expected){n++;}
        var a=UUID.randomUUID();var b=UUID.randomUUID();
        var ticket=new GuardianMultiSeatAuthority.Ticket("1".repeat(32),"reedglass",a,b,3,3,1,100,200,now.plusSeconds(100));
        need(!GuardianMultiSeatAuthority.shape(ticket)&&GuardianMultiSeatAuthority.shape(ticket,rs),"separate earned L3 pair only");
        need(!GuardianMultiSeatAuthority.shape(ticket,GuardianMultiArena.STAGE33_PAIR),"old stage eight refuses ninth");
        var score=GuardianMultiSeatAuthority.exactScores(ticket,2,rs);
        need(score.get("ocs_site")==2&&score.get("ocs_role")==2&&score.get("owzp_lv")==3,"exact stage ninth score");
        need(GuardianMultiSeatAuthority.site("fulgar",rs)==null,"ninth scope refuses other pair");
        need(GuardianMultiEvidence.supportProfile("reedglass")==null&&"reedglass".equals(GuardianMultiEvidence.supportProfile("reedglass",rs)),"no older pair authority");
        need(GuardianMultiChoiceAI.choices("reedglass",false,1,16,16,Set.of("watergun"),rs).getFirst().move().equals("watergun"),"exact separate guardian current");
        need(GuardianMultiChoiceAI.choices("reedglass",true,1,16,16,Set.of("watergun"),rs).getFirst().move().equals("watergun"),"exact separate support current");
        need(GuardianMultiChoiceAI.choices("reedglass",true,1,16,16,Set.of("bubble"),rs).isEmpty(),"no old solo move reused in pair");
        need(GuardianMultiChoiceAI.choices("reedglass",true,1,16,16,Set.of("watergun")).isEmpty(),"legacy AI refuses ninth");
        if(args.length>1){
            need(GuardianMultiArena.readStage33Reedglass(reedPath,Path.of(args[1])).scope().equals(rs),"exact ninth raw archive factory");
            var arena=GuardianMultiArena.readStage33(path,Path.of(args[1]));need(arena.scope().equals(GuardianMultiArena.STAGE33_PAIR),"exact raw stage archive factory");
            need(GuardianMultiSignedDraft.verifyFull(k,old,GuardianMultiReviewReceipt.mac(k,old),now,100,arena).isEmpty(),"old draft domain refused");
        }
        need(Arrays.stream(GuardianMultiSession.Stage33Terminal.class.getDeclaredConstructors()).allMatch(x->java.lang.reflect.Modifier.isPrivate(x.getModifiers())),"terminal capability private constructor");
        System.out.println("Independent Stage33 pair geometry/native boundary "+n+" pure cases PASS; no registered host");
    }
}
