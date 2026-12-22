package origins.nativeproof;
import com.google.gson.GsonBuilder;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
final class Stage33SoloGuardianEventExporterTest {
    static int n;
    static void need(boolean x,String why){n++;if(!x)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static byte[] bytes(String[] x){return String.join("\n",x).getBytes(StandardCharsets.US_ASCII);}
    static byte[] canonical(Object x){return new GsonBuilder().disableHtmlEscaping().create().toJson(x).getBytes(StandardCharsets.US_ASCII);}
    public static void main(String[] args)throws Exception{
        var scope=Map.of("deployment",id(100),"world",id(101),"archive",Stage33NativeEventSpool.ARCHIVE,"stage",Stage33NativeEventSpool.STAGE,
            "packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
        byte[] permitKey=new byte[32];Arrays.fill(permitKey,(byte)51);
        byte[] eventKey=new byte[32];Arrays.fill(eventKey,(byte)13);
        String[] fields={Stage33SoloGuardianEventExporter.FORMAT,id(100),id(101),scope.get("archive"),scope.get("stage"),scope.get("packset"),scope.get("policy"),
            id(210),"reedglass",Stage33SoloGuardianEventExporter.REEDGLASS,id(1),id(2),id(3),id(301),id(302),"100","200","explicit-authenticated-solo-terminal-export-no-reward"};
        byte[] raw=bytes(fields);String mac=GuardianMultiReviewReceipt.mac(permitKey,raw);
        var p=Stage33SoloGuardianEventExporter.verify(permitKey,raw,mac,scope,115);need(p!=null,"exact synthetic independently signed solo export permit");
        for(int i=0;i<fields.length;i++){
            var v=fields.clone();v[i]="invalid";var r=bytes(v);
            need(Stage33SoloGuardianEventExporter.verify(permitKey,r,GuardianMultiReviewReceipt.mac(permitKey,r),scope,115)==null,"wrong signed field");
        }
        need(Stage33SoloGuardianEventExporter.verify(permitKey,raw,mac,scope,200)==null,"expired");
        var cap=fields.clone();cap[8]="thunderhead";cap[9]=Stage33SoloGuardianEventExporter.OTHERS;
        need(Stage33SoloGuardianEventExporter.verify(permitKey,bytes(cap),GuardianMultiReviewReceipt.mac(permitKey,bytes(cap)),scope,115)==null,"no solo capstone");
        need(Stage33SoloGuardianEventExporter.openReviewed(false,null,null,null,scope,permitKey,raw,mac,Stage33SoloGuardianEventExporter.sha(permitKey),
            eventKey,Stage33SoloGuardianEventExporter.sha(eventKey),"1".repeat(64)).isEmpty(),"no actual native source");
        for(String value:List.of("4294967296","9223372036854775808")){
            var clock=fields.clone();clock[15]=value;clock[16]=value.equals("4294967296")?"4294967396":"9223372036854775809";
            var clockRaw=bytes(clock);
            need((Stage33SoloGuardianEventExporter.verify(permitKey,clockRaw,GuardianMultiReviewReceipt.mac(permitKey,clockRaw),scope,4294967310L)!=null)==value.equals("4294967296"),"exact signed 64-bit saved clock");
        }
        // Explicit synthetic cross-language transport fixture only. It is
        // deliberately NOT constructed as a NativeVictoryObservation.
        UUID battle=Stage33SoloGuardianEventExporter.uuid(id(303));
        var direct=List.of("ORIGINS-STAGE33-NATIVE-SOLO-DIRECT-HP-V1",new TreeMap<>(scope),p.run(),p.site(),id(303),id(3),id(302),8,
            List.of(List.of(1,"tackle",15,10),List.of(2,"tackle",10,7)));
        var directSha=Stage33SoloGuardianEventExporter.sha(canonical(direct));
        var nativeProof=List.of("ORIGINS-STAGE33-NATIVE-SOLO-POST-CLOSE-V1",new TreeMap<>(scope),p.run(),p.site(),p.manifest(),p.approvalSha(),
            id(303),id(1),id(2),id(301),id(302),115L,directSha);
        var proofSha=Stage33SoloGuardianEventExporter.sha(canonical(nativeProof));
        var event=Stage33SoloGuardianEventExporter.eventId(p,battle);
        byte[] envelope=Stage33SoloGuardianEventExporter.evidenceEnvelope(canonical(List.of("ORIGINS-STAGE33-SOLO-GUARDIAN-EVIDENCE-V1",direct,nativeProof)),eventKey);
        byte[] packet=Stage33SoloGuardianEventExporter.encode(p,battle,115,proofSha,directSha);
        need(event.equals(Stage33NativeEventSpool.checkedEvent(packet,GuardianMultiReviewReceipt.mac(eventKey,packet),eventKey,scope,"guardian")),"canonical Python-compatible signed event payload");
        var root=args.length==0?Files.createTempDirectory("origins-stage33-solo-export-fixture-").toRealPath():Path.of(args[0]).toRealPath();
        Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
        try(var spool=Stage33NativeEventSpool.openReviewed(true,root,scope,"guardian",eventKey,Stage33SoloGuardianEventExporter.sha(eventKey),"1".repeat(64)).orElseThrow()){
            need(GuardianMultiReviewSpool.publishNativeStage33GuardianEvidence(root,event,envelope),"independent retained direct evidence");
            need(spool.publish(packet,GuardianMultiReviewReceipt.mac(eventKey,packet)),"independent native event transport");
        }
        if(args.length==0){try(var files=Files.list(root)){for(var file:files.toList())Files.delete(file);}Files.delete(root);}
        System.out.println("Stage33 solo terminal exporter "+n+" pure scope/canonical transport fixture cases PASS; no NativeVictoryObservation manufactured");
    }
}
