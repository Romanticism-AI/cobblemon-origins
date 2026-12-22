package origins.nativeproof;

import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;

final class Stage33EggEventExporterTest {
    static int n;
    static void check(boolean yes,String why){n++;if(!yes)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static byte[] bytes(String[] v){return String.join("\n",v).getBytes(StandardCharsets.US_ASCII);}
    static String sha(byte[] v){return Stage33SoloGuardianEventExporter.sha(v);}
    static Stage33EggContactWitness.Tick sample(Stage33EggContactWitness.Site site,int role,long t,Stage33ReturnPathWitness.Session s){
        return new Stage33EggContactWitness.Tick(role,t,s,site.pads().get(role-1),site.target(),"UP",true,true,true,true);
    }
    public static void main(String[] args)throws Exception{
        Object world=new Object();
        var a=new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),world,0);
        var b=new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),world,0);
        var seats=List.of(a,b);
        check(Stage33EggContactWitness.SITES.size()==3&&Stage33EggContactWitness.CATALOG.equals(sha(Stage33EggContactWitness.catalogBytes())),"exact independent three contact catalog");
        for(var site:Stage33EggContactWitness.SITES.values()){
            // Both independent original sessions, either action order.
            for(int role:List.of(1,2)){
                var w=new Stage33EggContactWitness(site,seats,10,1000);
                check(w.observe(sample(site,role,11,seats.get(role-1))).isEmpty(),"one contact cannot qualify");
                w.nativeTick(11,true);w.nativeTick(12,true);
                var o=w.observe(sample(site,3-role,13,seats.get(2-role))).orElseThrow();
                check(o.contacts().size()==2&&o.contacts().get(0).role()==1&&o.contacts().get(1).role()==2,"independent original ordered contacts");
                check(w.observe(sample(site,role,14,seats.get(role-1))).isEmpty(),"one immutable observation only");
            }
            var w=new Stage33EggContactWitness(site,seats,10,1000);
            w.observe(sample(site,1,11,a));check(w.observe(sample(site,2,13,b)).isEmpty(),"skipped native tick resets");
            w=new Stage33EggContactWitness(site,seats,10,1000);
            w.observe(sample(site,1,11,a));w.nativeTick(12,false);check(w.observe(sample(site,2,13,b)).isEmpty(),"departed original resets");
            w=new Stage33EggContactWitness(site,seats,10,1000);
            w.observe(sample(site,1,11,a));check(w.observe(sample(site,2,12,a)).isEmpty(),"first cannot pose as second");
            w=new Stage33EggContactWitness(site,seats,10,1000);
            w.observe(sample(site,1,11,a));check(w.observe(sample(site,1,12,a)).isEmpty(),"duplicate contact cannot advance");
            var changed=new Stage33ReturnPathWitness.Session(b.player(),b.listener(),new Object(),world,0);
            check(w.observe(sample(site,2,12,changed)).isEmpty(),"foreign native channel");
            for(var bad:List.of(
                new Stage33EggContactWitness.Tick(2,12,b,site.pads().getFirst(),site.target(),"UP",true,true,true,true),
                new Stage33EggContactWitness.Tick(2,12,b,site.pads().getLast(),site.adjacent().getFirst(),"UP",true,true,true,true),
                new Stage33EggContactWitness.Tick(2,12,b,site.pads().getLast(),site.target(),"UP",true,false,true,true),
                new Stage33EggContactWitness.Tick(2,12,b,site.pads().getLast(),site.target(),"UP",true,true,false,true),
                new Stage33EggContactWitness.Tick(2,12,b,site.pads().getLast(),site.target(),"UP",true,true,true,false))){
                w=new Stage33EggContactWitness(site,seats,10,1000);w.observe(sample(site,1,11,a));check(w.observe(bad).isEmpty(),"wrong pad/ray/hand/ground/face");
            }
            w=new Stage33EggContactWitness(site,seats,10,1000);w.observe(sample(site,1,11,a));
            for(long i=12;i<=112;i++)w.nativeTick(i,true);
            check(w.observe(sample(site,2,112,b)).isEmpty(),"expired cooperative contact cannot pair");
        }
        Path geom=args.length>=2?Path.of(args[1]):Path.of("world-zero/encounters/native_pair/stage33-capstone-contact-geometry.json");
        byte[] geometry=Files.readAllBytes(geom);check(Stage33EggEventExporter.geometryMatches(geometry),"actual exact native architecture contact proof");
        var changed=geometry.clone();changed[0]^=1;check(!Stage33EggEventExporter.geometryMatches(changed),"changed source proof refused");
        var scope=Map.of("deployment",id(100),"world",id(101),"archive",Stage33NativeEventSpool.ARCHIVE,"stage",Stage33NativeEventSpool.STAGE,
            "packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
        byte[] permitKey=new byte[32],eventKey=new byte[32];Arrays.fill(permitKey,(byte)57);Arrays.fill(eventKey,(byte)12);
        String roster=id(1)+","+id(2)+","+id(3)+";"+id(7)+","+id(8)+","+id(9);
        String[] v={Stage33EggEventExporter.FORMAT,id(100),id(101),scope.get("archive"),scope.get("stage"),scope.get("packset"),scope.get("policy"),
            id(242),"thunderhead",Stage33EggContactWitness.CATALOG,Stage33EggContactWitness.GEOMETRY,id(4242),"195",roster,"195","400","explicit-native-original-pair-architectural-egg-contact-no-reward"};
        byte[] raw=bytes(v);var permit=Stage33EggEventExporter.verify(permitKey,raw,GuardianMultiReviewReceipt.mac(permitKey,raw),scope,195);
        check(permit!=null,"exact synthetic independently signed permit");
        for(int i=0;i<v.length;i++){var m=v.clone();m[i]="invalid";var wire=bytes(m);check(Stage33EggEventExporter.verify(permitKey,wire,GuardianMultiReviewReceipt.mac(permitKey,wire),scope,195)==null,"changed field "+i);}
        check(Stage33EggEventExporter.openReviewed(false,null,null,null,null,scope,permitKey,raw,null,null,eventKey,null,null,geometry).isEmpty(),"no configured runtime");
        // Pure synthetic encoding only: no native player or actual contact
        // capability generated. Actual strict host remains unregistered.
        var evidence=Stage33EggEventExporter.evidence(permit,List.of(new Stage33EggContactWitness.Contact(1,205,"WEST"),new Stage33EggContactWitness.Contact(2,206,"WEST")));
        var packet=Stage33EggEventExporter.encode(permit,206,sha(evidence));var event=Stage33EggEventExporter.eventId(permit);
        check(event.equals(Stage33NativeEventSpool.checkedEvent(packet,GuardianMultiReviewReceipt.mac(eventKey,packet),eventKey,scope,"egg")),"exact native purpose wire");
        var root=args.length==0?Files.createTempDirectory("origins-stage33-egg-fixture-").toRealPath():Path.of(args[0]).toRealPath();
        Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
        try(var spool=Stage33NativeEventSpool.openReviewed(true,root,scope,"egg",eventKey,sha(eventKey),"1".repeat(64)).orElseThrow()){
            check(GuardianMultiReviewSpool.publishNativeStage33EggEvidence(root,event,Stage33EggEventExporter.envelope(evidence,eventKey)),"exact signed contact evidence");
            check(spool.publish(packet,GuardianMultiReviewReceipt.mac(eventKey,packet)),"exact signed egg event");
        }
        if(args.length==0){try(var files=Files.list(root)){for(var f:files.toList())Files.delete(f);}Files.delete(root);}
        System.out.println("Stage33 three capstone dual contact "+n+" pure session/continuity/shape/transport controls PASS; no actual egg/model/native interaction");
    }
}
