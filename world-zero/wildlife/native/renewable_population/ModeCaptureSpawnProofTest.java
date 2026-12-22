package origins.nativeproof;
import java.util.*;
import java.nio.charset.StandardCharsets;
import javax.crypto.spec.SecretKeySpec;
public final class ModeCaptureSpawnProofTest {
    private static int count;
    private static UUID u(int i){return new UUID(0,i);}
    private static String d(char c){return String.valueOf(c).repeat(64);}
    private static SecretKeySpec key(char c){return new SecretKeySpec(d(c).substring(0,32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
    private static void check(boolean ok){count++;if(!ok)throw new AssertionError("mode case "+count);}
    private static void out(String name,byte[] b){System.out.println(name+"="+HexFormat.of().formatHex(b));}
    public static void main(String[] args)throws Exception{
        var scope=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
        var site=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");
        var id=new ModeCaptureSpawnProof.Identity(scope,site.slot(),1,u(20),u(21),u(10),u(11),u(22));
        var alias=new ModeCaptureSpawnProof.Identity(scope,site.slot(),1,u(20),u(21),u(10),u(11),u(10));
        var paid=new ModeCaptureSpawnProof.Paid(scope,site.slot(),1,u(20),u(21),u(22),"cobblemon:poke_ball",d('b'),d('c'),99,130);
        var ps=new ModeCaptureSpawnProof.PaidSeal(paid,ModeCaptureSpawnProof.mac(key('k'),paid.payload()));
        check(id.valid()&&!alias.valid());check(ps.exact(id,100,key('k'))&&ps.exact(id,130,key('k'))&&!ps.exact(id,131,key('k')));
        check(!ps.exact(id,100,key('r'))&&!ps.exact(alias,100,key('k')));
        check(!ModeCaptureSpawnProof.distinct(key('k'),key('k'))&&ModeCaptureSpawnProof.distinct(key('k'),key('r'),key('n'),key('d')));
        var projection=new FiftyRegionalAdmission.Projection(scope,id.actor(),id.session(),site.realm(),site.level(),6,99,d('a'));
        var region=FiftyRegionalAdmission.canonical(ModeCaptureSpawnProof.regional(projection,site,1,100));
        var pf=new TreeMap<>(ModeCaptureSpawnProof.fields(id,100));pf.put("day",6000L);pf.put("planned",110L);
        byte[] p=ModeCaptureSpawnProof.nativePayload(ModeCaptureSpawnProof.PREPARE,id,pf,region,paid.payload());
        var bf=new TreeMap<>(ModeCaptureSpawnProof.fields(id,110));bf.put("family",site.family());bf.put("event_tick",110L);
        byte[] b=ModeCaptureSpawnProof.nativePayload(ModeCaptureSpawnProof.BOUND,id,bf,null,null);
        String pserial=ModeCaptureSpawnProof.serial(p),bserial=ModeCaptureSpawnProof.serial(b);
        var pending=new ModeCaptureSpawnProof.Ack(id,"PENDING",pserial,null,100,110);
        var bound=new ModeCaptureSpawnProof.Ack(id,"BOUND",pserial,bserial,110,120);
        var a=new ModeCaptureSpawnProof.AckSeal(pending,ModeCaptureSpawnProof.mac(key('d'),pending.payload()));
        var z=new ModeCaptureSpawnProof.AckSeal(bound,ModeCaptureSpawnProof.mac(key('d'),bound.payload()));
        check(a.exact(id,"PENDING",pserial,null,100,key('d'))&&a.exact(id,"PENDING",pserial,null,110,key('d')));
        check(!a.exact(id,"PENDING",pserial,null,111,key('d'))&&!a.exact(id,"PENDING",pserial,bserial,100,key('d')));
        check(!a.exact(id,"BOUND",pserial,bserial,110,key('d'))&&!a.exact(id,"PENDING",bserial,null,100,key('d')));
        check(z.exact(id,"BOUND",pserial,bserial,115,key('d'))&&!z.exact(id,"BOUND",pserial,bserial,115,key('n')));
        check(!z.exact(alias,"BOUND",pserial,bserial,115,key('d')));
        var wrong=new ModeCaptureSpawnProof.Ack(id,"BOUND",pserial,bserial,110,131);
        check(!wrong.exact(id,"BOUND",pserial,bserial,115));
        check(ModeCaptureSpawnProof.due(110,110,true)&&!ModeCaptureSpawnProof.due(109,110,true)
            &&!ModeCaptureSpawnProof.due(111,110,true)&&!ModeCaptureSpawnProof.due(110,110,false));
        check(ModeCaptureSpawnHost.arm(false,null,null,null,null,null,null,null,null,null)==null);
        check(!ModeCaptureSpawnHost.transformed());
        var runtime=new Object();
        check(Stage33PopulationModeFence.claim(runtime,Stage33PopulationModeFence.Mode.ORDINARY_V1));
        check(!Stage33PopulationModeFence.claim(runtime,Stage33PopulationModeFence.Mode.CAPTURE_V2));
        Stage33PopulationModeFence.release(runtime,Stage33PopulationModeFence.Mode.CAPTURE_V2);
        check(!Stage33PopulationModeFence.claim(runtime,Stage33PopulationModeFence.Mode.CAPTURE_V2));
        Stage33PopulationModeFence.release(runtime,Stage33PopulationModeFence.Mode.ORDINARY_V1);
        check(Stage33PopulationModeFence.claim(runtime,Stage33PopulationModeFence.Mode.CAPTURE_V2));
        Stage33PopulationModeFence.release(runtime,Stage33PopulationModeFence.Mode.CAPTURE_V2);
        if(args.length!=0){out("regional",region);out("paid",paid.payload());out("prepare",p);out("bound",b);out("pendingAck",pending.payload());out("boundAck",bound.payload());out("pendingTag",a.tag());out("boundTag",z.tag());}
        System.out.println("PASS "+count+" capture-only immutable mode wire, independent exact ACK, OFF native gates; detached only");
    }
}
