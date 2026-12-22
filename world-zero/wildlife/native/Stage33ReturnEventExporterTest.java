package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;

final class Stage33ReturnEventExporterTest{
    static int checks;
    static void check(boolean yes,String why){checks++;if(!yes)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static String sha(byte[] v){return Stage33SoloGuardianEventExporter.sha(v);}
    static Stage33ReturnPathWitness.Position pos(Stage33ReturnPathWitness.Pad p){return new Stage33ReturnPathWitness.Position(p.x()+.5,p.y(),p.z()+.5);}
    static Stage33ReturnPathWitness.Tick tick(long t,Stage33ReturnPathWitness.Session s,Stage33ReturnPathWitness.Pad p){
        return new Stage33ReturnPathWitness.Tick(t,s,pos(p),true,true,true,p);
    }
    static Stage33ReturnPathWitness.Observation walk(Stage33ReturnPathWitness.Route route,Stage33ReturnPathWitness.Session s,long start){
        var w=new Stage33ReturnPathWitness(route,s,start,start+12000);
        long t=start;check(w.observe(tick(t,s,route.pads().getFirst())).isEmpty(),"only first checkpoint");
        Stage33ReturnPathWitness.Observation result=null;
        for(int i=1;i<route.pads().size();i++){
            var a=pos(route.pads().get(i-1));var b=pos(route.pads().get(i));
            int n=(int)Math.ceil(Math.max(Math.hypot(a.x()-b.x(),a.z()-b.z()),Math.abs(a.y()-b.y()))/.8);
            for(int j=1;j<=n;j++){
                var at=new Stage33ReturnPathWitness.Position(a.x()+(b.x()-a.x())*j/n,a.y()+(b.y()-a.y())*j/n,a.z()+(b.z()-a.z())*j/n);
                var out=w.observe(new Stage33ReturnPathWitness.Tick(++t,s,at,true,true,j==n,j==n?route.pads().get(i):null));
                if(out.isPresent()){check(j==n&&i==route.pads().size()-1,"only final proof");result=out.get();}
            }
        }
        check(result!=null&&result.marks().size()==route.pads().size()&&result.samples()==t-start+1&&result.traceSha().matches("[0-9a-f]{64}"),"continuous synthetic movement");
        check(w.observe(tick(t+1,s,route.pads().getLast())).isEmpty(),"one observation only");return result;
    }
    static byte[] syntheticGeometry(){
        // Pure shape fixture only. These route hashes are explicitly fake;
        // this method is never used by any production exporter.
        var rows=new ArrayList<Map<String,Object>>();
        for(var r:new TreeMap<>(Stage33ReturnPathWitness.ROUTES).values()){
            var row=new TreeMap<String,Object>();row.put("site",r.site());row.put("qualification",r.qualification());row.put("region",r.region());
            row.put("regionSha256",r.regionSha());row.put("witnessedPads",r.pads().stream().map(Stage33ReturnPathWitness.Pad::wire).toList());
            row.put("checkedNativeCells",3*r.pads().size());row.put("reciprocalDryEdges",r.edges());row.put("routeSha256","f".repeat(64));row.put("independentPrimaryCut",r.qualification().equals("egg"));rows.add(row);
        }
        var d=new TreeMap<String,Object>();d.put("schema","origins/stage33-nine-return-geometry-review/1");d.put("stageArchiveSha256",Stage33NativeEventSpool.STAGE);
        d.put("mapGeometrySha256",Stage33NativeEventSpool.ARCHIVE);d.put("stagePacksetSha256",Stage33NativeEventSpool.PACKSET);d.put("padCatalogSha256",Stage33ReturnPathWitness.CATALOG);
        d.put("comparisonSha256",Stage33ReturnPathWitness.COMPARISON);d.put("rows",rows);d.put("approval",false);d.put("activation",false);d.put("nativeInstalled",false);
        return (new String(Stage33ReturnEventExporter.canonical(d),StandardCharsets.US_ASCII)+"\n").getBytes(StandardCharsets.US_ASCII);
    }
    public static void main(String[] args)throws Exception{
        var s=new Stage33ReturnPathWitness.Session(new Object(),new Object(),new Object(),new Object(),0);
        check(Stage33ReturnPathWitness.CATALOG.equals(sha(Stage33ReturnPathWitness.catalogBytes())),"exact independent Java/Python catalog");
        check(Stage33ReturnPathWitness.ROUTES.size()==9&&Stage33ReturnPathWitness.ROUTES.values().stream().mapToInt(x->x.pads().size()).sum()==30,"all nine sites");
        for(var r:Stage33ReturnPathWitness.ROUTES.values())walk(r,s,1L<<32);
        var route=Stage33ReturnPathWitness.ROUTES.get("moraine");var a=route.pads().getFirst();var b=route.pads().getLast();
        var wrong=new Stage33ReturnPathWitness.Session(s.player(),s.listener(),new Object(),s.world(),0);
        var dead=new Stage33ReturnPathWitness.Session(s.player(),s.listener(),s.channel(),s.world(),1);
        for(var bad:List.of(
            new Stage33ReturnPathWitness.Tick(11,wrong,pos(b),true,true,true,b),
            new Stage33ReturnPathWitness.Tick(11,dead,pos(b),true,true,true,b),
            new Stage33ReturnPathWitness.Tick(11,s,pos(b),false,true,true,b),
            new Stage33ReturnPathWitness.Tick(11,s,pos(b),true,false,true,b),
            new Stage33ReturnPathWitness.Tick(11,s,pos(b),true,true,false,b),
            new Stage33ReturnPathWitness.Tick(11,s,pos(b),true,true,true,a),
            new Stage33ReturnPathWitness.Tick(12,s,pos(b),true,true,true,b),
            new Stage33ReturnPathWitness.Tick(11,s,new Stage33ReturnPathWitness.Position(Double.NaN,0,0),true,true,true,b))){
            var w=new Stage33ReturnPathWitness(route,s,10,100);check(w.observe(tick(10,s,a)).isEmpty(),"begin");
            check(w.observe(bad).isEmpty(),"rejected invalid sample");
        }
        var w=new Stage33ReturnPathWitness(Stage33ReturnPathWitness.ROUTES.get("whiteout"),s,10,1000);
        var far=Stage33ReturnPathWitness.ROUTES.get("whiteout").pads();
        w.observe(tick(10,s,far.getFirst()));check(w.observe(tick(11,s,far.get(1))).isEmpty(),"teleport not accepted");
        var independentA=new Stage33ReturnPathWitness(route,s,10,100);var independentB=new Stage33ReturnPathWitness(route,wrong,10,100);
        independentA.observe(tick(10,s,a));check(independentA.observe(tick(11,s,b)).isPresent(),"first independently earned");
        check(independentB.observe(tick(11,wrong,b)).isEmpty(),"cannot inherit first return");independentB.observe(tick(12,wrong,a));check(independentB.observe(tick(13,wrong,b)).isPresent(),"second independently earned");

        var scope=Map.of("deployment",id(100),"world",id(101),"archive",Stage33NativeEventSpool.ARCHIVE,"stage",Stage33NativeEventSpool.STAGE,
            "packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
        byte[] synthetic=syntheticGeometry();check(Stage33ReturnEventExporter.geometryShapeMatches(synthetic,sha(synthetic)),"synthetic manifest shape diagnostic only");
        check(!Stage33ReturnEventExporter.geometryMatches(synthetic,sha(synthetic)),"synthetic geometry cannot activate exact source");
        Path exactGeometry=args.length>=2?Path.of(args[1]):Path.of("world-zero/encounters/native_pair/stage33-native-return-geometry.json");
        byte[] geometry=Files.readAllBytes(exactGeometry);String geometryPin=sha(geometry);
        check(Stage33ReturnEventExporter.geometryMatches(geometry,geometryPin),"actual pinned Anvil geometry review");
        for(var bad:List.of(new String(geometry,StandardCharsets.US_ASCII).replace("\"activation\":false","\"activation\":true"),
                new String(geometry,StandardCharsets.US_ASCII).replace("\"checkedNativeCells\":6","\"checkedNativeCells\":7"),
                new String(geometry,StandardCharsets.US_ASCII).replace("smooth_basalt","basalt"))){
            byte[] bytes=bad.getBytes(StandardCharsets.US_ASCII);check(!Stage33ReturnEventExporter.geometryShapeMatches(bytes,sha(bytes))&&!Stage33ReturnEventExporter.geometryMatches(bytes,sha(bytes)),"changed exact geometry shape");
        }
        byte[] permitKey=new byte[32],eventKey=new byte[32];Arrays.fill(permitKey,(byte)54);Arrays.fill(eventKey,(byte)15);
        String qualification=Stage33SoloGuardianEventExporter.hex(UUID.nameUUIDFromBytes(("ORIGINS-STAGE33-PAIR-GUARDIAN-TERMINAL-V1\n"+id(220)+"\n"+id(405)).getBytes(StandardCharsets.US_ASCII)));
        String roster=id(11)+","+id(12)+","+id(13)+";"+id(17)+","+id(18)+","+id(19);
        String[] v={Stage33ReturnEventExporter.FORMAT,id(100),id(101),scope.get("archive"),scope.get("stage"),scope.get("packset"),scope.get("policy"),
            id(220),"cinderline",Stage33ReturnPathWitness.CATALOG,geometryPin,qualification,"115","1",roster,"115","200","explicit-native-original-seat-return-no-reward"};
        byte[] raw=String.join("\n",v).getBytes(StandardCharsets.US_ASCII);
        var permit=Stage33ReturnEventExporter.verify(permitKey,raw,GuardianMultiReviewReceipt.mac(permitKey,raw),scope,115);
        check(permit!=null,"synthetic exact independently signed permit");
        for(int i=0;i<v.length;i++){var m=v.clone();m[i]="invalid";byte[] braw=String.join("\n",m).getBytes(StandardCharsets.US_ASCII);check(Stage33ReturnEventExporter.verify(permitKey,braw,GuardianMultiReviewReceipt.mac(permitKey,braw),scope,115)==null,"wrong field "+i);}
        check(Stage33ReturnEventExporter.openReviewed(false,null,null,null,null,null,scope,permitKey,raw,null,null,eventKey,null,null,geometry).isEmpty(),"no mounted native host");
        // Synthetic cross-language fixture ONLY. No live observation or
        // authoritative private native session is constructed by this wire.
        var root=args.length==0?Files.createTempDirectory("origins-stage33-return-fixture-").toRealPath():Path.of(args[0]).toRealPath();
        Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
        try(var spool=Stage33NativeEventSpool.openReviewed(true,root,scope,"return",eventKey,sha(eventKey),"1".repeat(64)).orElseThrow()){
            for(int role=1;role<=2;role++){
                v[13]=Integer.toString(role);raw=String.join("\n",v).getBytes(StandardCharsets.US_ASCII);
                var p=Stage33ReturnEventExporter.verify(permitKey,raw,GuardianMultiReviewReceipt.mac(permitKey,raw),scope,115);
                long finish=116+role;var data=Stage33ReturnEventExporter.evidence(p,List.of(finish-1,finish),2,"e".repeat(64));
                var event=Stage33ReturnEventExporter.eventId(p);var packet=Stage33ReturnEventExporter.encode(p,finish,sha(data));
                check(event.equals(Stage33NativeEventSpool.checkedEvent(packet,GuardianMultiReviewReceipt.mac(eventKey,packet),eventKey,scope,"return")),"exact return-purpose event wire");
                check(GuardianMultiReviewSpool.publishNativeStage33ReturnEvidence(root,event,Stage33ReturnEventExporter.envelope(data,eventKey)),"exact retained return evidence");
                check(spool.publish(packet,GuardianMultiReviewReceipt.mac(eventKey,packet)),"exact return event");
            }
        }
        if(args.length==0){try(var files=Files.list(root)){for(var f:files.toList())Files.delete(f);}Files.delete(root);}
        System.out.println("Stage33 nine native return exporter "+checks+" pure path/session/geometry shape/transport cases PASS; no native player or activation");
    }
}
