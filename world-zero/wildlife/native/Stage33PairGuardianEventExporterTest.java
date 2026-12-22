package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
final class Stage33PairGuardianEventExporterTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static byte[] bytes(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    public static void main(String[] args)throws Exception{
        var scope=Map.of("deployment",id(100),"world",id(101),"archive",Stage33NativeEventSpool.ARCHIVE,"stage",Stage33NativeEventSpool.STAGE,
            "packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
        byte[] permitKey=new byte[32];Arrays.fill(permitKey,(byte)52);byte[] eventKey=new byte[32];Arrays.fill(eventKey,(byte)13);
        String[] v={Stage33PairGuardianEventExporter.FORMAT,id(100),id(101),scope.get("archive"),scope.get("stage"),scope.get("packset"),scope.get("policy"),
            id(220),"cinderline",GuardianMultiArena.STAGE33_PAIR.manifest(),id(11),id(12),id(13),id(17),id(18),id(19),id(401),id(402),id(403),id(404),
            "100","200","explicit-authenticated-original-pair-terminal-export-no-reward"};
        byte[] raw=bytes(v);
        var p=Stage33PairGuardianEventExporter.verify(permitKey,raw,GuardianMultiReviewReceipt.mac(permitKey,raw),scope,115);
        need(p!=null,"exact separately signed pair fixture permit");
        for(int i=0;i<v.length;i++){var m=v.clone();m[i]="invalid";var b=bytes(m);need(Stage33PairGuardianEventExporter.verify(permitKey,b,GuardianMultiReviewReceipt.mac(permitKey,b),scope,115)==null,"changed permit field");}
        var reed=v.clone();reed[8]="reedglass";reed[9]=GuardianMultiArena.STAGE33_REEDGLASS_PAIR.manifest();
        var rr=bytes(reed);need(Stage33PairGuardianEventExporter.verify(permitKey,rr,GuardianMultiReviewReceipt.mac(permitKey,rr),scope,115)!=null,"exact independent ninth permit");
        reed[9]=GuardianMultiArena.STAGE33_PAIR.manifest();rr=bytes(reed);
        need(Stage33PairGuardianEventExporter.verify(permitKey,rr,GuardianMultiReviewReceipt.mac(permitKey,rr),scope,115)==null,"legacy eight manifest refused ninth");
        reed[8]="cinderline";reed[9]=GuardianMultiArena.STAGE33_REEDGLASS_PAIR.manifest();rr=bytes(reed);
        need(Stage33PairGuardianEventExporter.verify(permitKey,rr,GuardianMultiReviewReceipt.mac(permitKey,rr),scope,115)==null,"ninth manifest refused other site");
        var changes=List.of(new GuardianMultiEvidence.DirectChange("attack","first","guardian","tackle",1,15,8),
            new GuardianMultiEvidence.DirectChange("attack","second","support","scratch",1,16,10),
            new GuardianMultiEvidence.DirectChange("attack","first","guardian","tackle",2,8,0),
            new GuardianMultiEvidence.DirectChange("attack","second","support","scratch",2,10,0));
        need(Stage33PairGuardianEventExporter.modes(changes,"attack","attack"),"both exact positive attack contribution");
        need(!Stage33PairGuardianEventExporter.modes(changes,"attack","heal"),"different modes");
        need(!Stage33PairGuardianEventExporter.modes(List.of(changes.getFirst()),"attack","none"),"one actor insufficient");
        need(Stage33PairGuardianEventExporter.modes(List.of(changes.getFirst(),new GuardianMultiEvidence.DirectChange("heal","second","first","lifedew",1,10,14)),"attack","heal"),"positive direct ally heal plus attack");
        need(!Stage33PairGuardianEventExporter.modes(List.of(changes.getFirst(),new GuardianMultiEvidence.DirectChange("heal","second","second","lifedew",1,10,14)),"attack","heal"),"self heal invalid");
        need(Stage33PairGuardianEventExporter.openReviewed(false,null,null,null,scope,permitKey,raw,null,null,eventKey,null,null).isEmpty(),"no native mounted host");
        for(String value:List.of("4294967296","9223372036854775808")){
            var clock=v.clone();clock[20]=value;clock[21]=value.equals("4294967296")?"4294967396":"9223372036854775809";
            var clockRaw=bytes(clock);
            need((Stage33PairGuardianEventExporter.verify(permitKey,clockRaw,GuardianMultiReviewReceipt.mac(permitKey,clockRaw),scope,4294967310L)!=null)==value.equals("4294967296"),"exact signed 64-bit saved clock");
        }
        // Synthetic cross-language transport fixture; no private Stage33Terminal fabricated.
        UUID battle=Stage33SoloGuardianEventExporter.uuid(id(405));
        var direct=List.of("ORIGINS-STAGE33-NATIVE-PAIR-DIRECT-HP-V1",new TreeMap<>(scope),p.run(),p.site(),id(405),id(13),id(19),id(402),id(404),
            "attack","attack",changes.stream().map(c->List.of(c.kind(),c.actor(),c.target(),c.move(),c.turn(),c.before(),c.after())).toList());
        var directSha=Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(direct));
        var nativeProof=List.of("ORIGINS-STAGE33-NATIVE-PAIR-POST-CLOSE-V1",new TreeMap<>(scope),p.run(),p.site(),GuardianMultiArena.STAGE33_PAIR.manifest(),p.approvalSha(),
            id(405),id(11),id(12),id(17),id(18),id(401),id(402),id(403),id(404),115L,2,2,directSha);
        var proofSha=Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(nativeProof));
        var event=Stage33PairGuardianEventExporter.eventId(p,battle);
        byte[] evidence=Stage33PairGuardianEventExporter.evidenceEnvelope(Stage33PairGuardianEventExporter.canonical(List.of("ORIGINS-STAGE33-PAIR-GUARDIAN-EVIDENCE-V1",direct,nativeProof)),eventKey);
        byte[] packet=Stage33PairGuardianEventExporter.encode(p,battle,115,proofSha,directSha);
        need(event.equals(Stage33NativeEventSpool.checkedEvent(packet,GuardianMultiReviewReceipt.mac(eventKey,packet),eventKey,scope,"guardian")),"exact canonical pair event");
        var root=args.length==0?Files.createTempDirectory("origins-stage33-pair-export-fixture-").toRealPath():Path.of(args[0]).toRealPath();
        Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
        try(var spool=Stage33NativeEventSpool.openReviewed(true,root,scope,"guardian",eventKey,Stage33SoloGuardianEventExporter.sha(eventKey),"1".repeat(64)).orElseThrow()){
            need(GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(root,event,evidence),"exact retained synthetic pair proof");
            need(spool.publish(packet,GuardianMultiReviewReceipt.mac(eventKey,packet)),"exact pair event transport");
        }
        if(args.length==0){try(var files=Files.list(root)){for(var f:files.toList())Files.delete(f);}Files.delete(root);}
        System.out.println("Stage33 pair terminal exporter "+n+" pure mode/scope/canonical fixture cases PASS; no actual Stage33Terminal manufactured");
    }
}
