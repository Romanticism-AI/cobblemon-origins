package origins.nativeproof;
import java.util.*;
import java.util.concurrent.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import javax.crypto.spec.SecretKeySpec;
public final class ModeOrdinaryV2ProofTest {
    private static int n;
    private static UUID u(int i){return new UUID(0,i);}
    private static String d(char c){return String.valueOf(c).repeat(64);}
    private static SecretKeySpec key(char c){return new SecretKeySpec(d(c).substring(0,32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");}
    private static void check(boolean b){n++;if(!b)throw new AssertionError("ordinary V2 case "+n);}
    private static void out(String name,byte[] b){System.out.println(name+"="+HexFormat.of().formatHex(b));}
    private static <T> T worker(Callable<T> work)throws Exception{
        try(var pool=Executors.newSingleThreadExecutor()){return pool.submit(work).get();}
    }
    public static void main(String[] args)throws Exception{
        var sc=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
        var s=FiftyStage33Roster.exact("needlewind-tarns-sneasel/bed-01");var other=FiftyStage33Roster.exact("split-ice-wash/bed-01");
        var id=new ModeOrdinarySpawnAck.Identity(sc,s.slot(),1,u(10),u(11),u(20),u(21));
        var cap=new Stage33PopulationModeFence.V2Seat(sc,Stage33PopulationModeFence.Role.CAPTURE_ONLY,other.slot(),1,u(30),u(31),u(40),u(41),u(42));
        var sameSlot=new Stage33PopulationModeFence.V2Seat(sc,Stage33PopulationModeFence.Role.CAPTURE_ONLY,s.slot(),1,u(30),u(31),u(40),u(41),u(42));
        var alias=new Stage33PopulationModeFence.V2Seat(sc,Stage33PopulationModeFence.Role.CAPTURE_ONLY,other.slot(),1,u(10),u(31),u(40),u(41),u(42));
        var r=new Object();var otherScope=new FiftyRegionalAdmission.Scope(u(3),u(4),sc.archive(),sc.policy(),sc.stage(),sc.packset());
        check(id.valid()&&cap.valid());
        check(Stage33PopulationModeFence.claimV2(r,sc,Stage33PopulationModeFence.Role.ORDINARY_PVW));
        check(!Stage33PopulationModeFence.claim(r,Stage33PopulationModeFence.Mode.ORDINARY_V1));
        check(!Stage33PopulationModeFence.claimV2(r,otherScope,Stage33PopulationModeFence.Role.CAPTURE_ONLY));
        check(Stage33PopulationModeFence.claimV2(r,sc,Stage33PopulationModeFence.Role.CAPTURE_ONLY));
        check(Stage33PopulationModeFence.reserveV2(r,id.shared()));
        check(!Stage33PopulationModeFence.reserveV2(r,sameSlot)&&!Stage33PopulationModeFence.reserveV2(r,alias));
        check(Stage33PopulationModeFence.reserveV2(r,cap));
        check(Stage33PopulationModeFence.exactV2(r,cap)&&Stage33PopulationModeFence.exactV2(r,id.shared()));
        check(!Stage33PopulationModeFence.releaseV2(r,Stage33PopulationModeFence.Role.CAPTURE_ONLY,false));
        check(Stage33PopulationModeFence.retireV2(r,id.shared()));
        check(Stage33PopulationModeFence.releaseV2(r,Stage33PopulationModeFence.Role.ORDINARY_PVW,false)&&Stage33PopulationModeFence.exactV2(r,cap));
        check(!Stage33PopulationModeFence.claim(r,Stage33PopulationModeFence.Mode.ORDINARY_V1));
        check(Stage33PopulationModeFence.releaseV2(r,Stage33PopulationModeFence.Role.CAPTURE_ONLY,true));
        check(Stage33PopulationModeFence.claim(r,Stage33PopulationModeFence.Mode.ORDINARY_V1));
        check(!Stage33PopulationModeFence.claimV2(r,sc,Stage33PopulationModeFence.Role.ORDINARY_PVW));
        Stage33PopulationModeFence.release(r,Stage33PopulationModeFence.Mode.ORDINARY_V1);
        var stageDigest=MessageDigest.getInstance("SHA-256").digest(key('s').getEncoded());
        var ledgerDigest=MessageDigest.getInstance("SHA-256").digest(key('d').getEncoded());
        var projection=new FiftyRegionalAdmission.Projection(sc,id.actor(),id.session(),s.realm(),s.level(),6,99,d('a'));
        var ctor=FiftyRegionalAdmission.Gate.class.getDeclaredConstructors()[0];ctor.setAccessible(true);
        var gate=(FiftyRegionalAdmission.Gate)ctor.newInstance(FiftyRegionalAdmission.gateFields(projection,s,"SAFE_NATIVE_SPAWN_PREPARE",1,100),key('s'),key('g'));
        check(!Arrays.equals(gate.payload(),gate.modeV2Payload()));
        var pc=ModeOrdinarySpawnHost.Prepared.class.getDeclaredConstructors()[0];pc.setAccessible(true);
        var p=(ModeOrdinarySpawnHost.Prepared)pc.newInstance(sc,s,1L,id.entity(),id.pokemon(),id.actor(),id.session(),100L,6000L,110L,gate,stageDigest,ledgerDigest);
        try{p.seal(key('n'),key('r'));throw new AssertionError("native-thread signer");}catch(java.security.GeneralSecurityException expected){n++;}
        var ps=worker(()->p.seal(key('n'),key('r')));
        check(ps.nativeTag().length==32&&ps.regionalTag().length==32);
        var bc=ModeOrdinarySpawnHost.Bound.class.getDeclaredConstructors()[0];bc.setAccessible(true);
        var b=(ModeOrdinarySpawnHost.Bound)bc.newInstance(p,110L);
        var bs=worker(()->b.seal(key('n')));
        check(bs.length==32);
        try{worker(()->b.seal(key('x')));throw new AssertionError("changed B signer");}catch(ExecutionException expected){check(expected.getCause() instanceof java.security.GeneralSecurityException);}
        var pending=new ModeOrdinarySpawnAck.Ack(id,"PENDING",p.serial(),null,100,110);
        var bound=new ModeOrdinarySpawnAck.Ack(id,"BOUND",p.serial(),b.serial(),110,120);
        var pa=new ModeOrdinarySpawnAck.Seal(pending,ModeCaptureSpawnProof.mac(key('d'),pending.payload()));
        var ba=new ModeOrdinarySpawnAck.Seal(bound,ModeCaptureSpawnProof.mac(key('d'),bound.payload()));
        check(pa.exact(id,"PENDING",p.serial(),null,110,key('d')));
        check(!pa.exact(id,"PENDING",p.serial(),null,111,key('d')));
        check(ba.exact(id,"BOUND",p.serial(),b.serial(),115,key('d')));
        check(!ba.exact(id,"BOUND",p.serial(),b.serial(),115,key('n')));
        var r0=new ModeOrdinarySpawnAck.Retirement(id,b.serial(),d('a'),d('b'),120,121,122,130);
        var rseal=new ModeOrdinarySpawnAck.RetirementSeal(r0,ModeCaptureSpawnProof.mac(key('d'),r0.payload()));
        check(rseal.exact(id,b.serial(),125,key('d'))&&!rseal.exact(id,p.serial(),125,key('d')));
        check(!rseal.exact(id,b.serial(),131,key('d'))&&!rseal.exact(id,b.serial(),125,key('n')));

        var seat=new ModeOrdinaryNativeBattleBridge.Seat(sc,s.slot(),1,id.entity(),id.pokemon(),id.actor(),id.session(),s.realm(),s.level(),new Object(),d('a'),null,null);
        var st=ModeOrdinaryNativeBattleBridge.Started.class.getDeclaredConstructors()[0];st.setAccessible(true);
        var start=(ModeOrdinaryNativeBattleBridge.Started)st.newInstance(seat,s,u(99),112L,stageDigest);
        var tc=ModeOrdinaryNativeBattleBridge.Terminal.class.getDeclaredConstructors()[0];tc.setAccessible(true);
        var term=(ModeOrdinaryNativeBattleBridge.Terminal)tc.newInstance(start,115L);
        var co=ModeOrdinaryNativeBattleBridge.Survived.class.getDeclaredConstructors()[0];co.setAccessible(true);
        var survived=(ModeOrdinaryNativeBattleBridge.Survived)co.newInstance(start,115L,116L,"NATIVE_BATTLE_ENDED_SURVIVED");
        check(start.seal(key('n')).length==32&&term.seal(key('o')).length==32&&survived.seal(key('n')).length==32);
        check("ORDINARY_PVW".equals(term.receiptFields().get("mode"))&&term.receiptFields().get("capture_actor")==null);
        var terminalSerial=ModeCaptureSpawnProof.serial(FiftyRegionalAdmission.canonical(List.of(
            "ORIGINS-STAGE33-MODE-CAPABLE-OUTCOME-V2","EXACT_NATIVE_TERMINAL",term.receiptScope(),term.receiptFields())));
        var saved=new ModeOrdinaryNativeSaveBoundary.Pending(s.slot(),1,id.entity(),id.pokemon(),terminalSerial,115,"NATIVE_PVW_DEFEAT");
        check(saved.exact());
        var a0=ModeOrdinaryNativeSaveBoundary.FlushToken.class.getDeclaredConstructors()[0];a0.setAccessible(true);
        var flush=(ModeOrdinaryNativeSaveBoundary.FlushToken)a0.newInstance(sc,u(3),saved,120L,stageDigest);
        check(ModeOrdinaryNativeSaveBoundary.seal(flush,key('f')).length>100);
        try{ModeOrdinaryNativeSaveBoundary.seal(flush,key('s'));throw new AssertionError();}catch(IllegalStateException expected){n++;}
        var w=new ModeOrdinaryNativeSaveBoundary.Frame(net.minecraft.class_3218.class,"method_14176","(Lnet/minecraft/class_3536;ZZ)V");
        var server=new ModeOrdinaryNativeSaveBoundary.Frame(net.minecraft.server.MinecraftServer.class,"method_3723","(ZZZ)Z");
        check(ModeOrdinaryNativeSaveBoundary.exactPath(List.of(w,server))&&!ModeOrdinaryNativeSaveBoundary.exactPath(List.of(w)));

        check(ModeOrdinarySpawnHost.arm(false,null,null,null,null,null,null)==null);
        check(ModeOrdinaryFirstEngagementHost.arm(false,null,null,null,null,null)==null);
        try{ModeOrdinaryNativeBattleBridge.openPrivate(false,null,null,null,null,null);throw new AssertionError();}catch(IllegalStateException expected){n++;}
        if(args.length!=0){
            out("region",ps.regionalPayload());out("p",p.payload());out("pTag",ps.nativeTag());out("regionTag",ps.regionalTag());
            out("b",b.payload());out("bTag",bs);out("pAck",pending.payload());out("pAckTag",pa.tag());out("bAck",bound.payload());out("bAckTag",ba.tag());
            out("start",ModeOrdinarySpawnAck.payload("ACTUAL_NATIVE_BATTLE_ACCEPTED",sc,start.receiptFields(),null));out("startTag",start.seal(key('n')));
            out("term",FiftyRegionalAdmission.canonical(List.of("ORIGINS-STAGE33-MODE-CAPABLE-OUTCOME-V2","EXACT_NATIVE_TERMINAL",term.receiptScope(),term.receiptFields())));out("termTag",term.seal(key('o')));
            out("survived",ModeOrdinarySpawnAck.payload("NATIVE_ORIGINAL_STILL_ALIVE_IDLE",sc,survived.receiptFields(),null));out("survivedTag",survived.seal(key('n')));
            out("flush",ModeOrdinaryNativeSaveBoundary.seal(flush,key('f')));
        }
        System.out.println("PASS "+n+" shared V2 ordinary/capture scope, slot, aliases, P/B/ACK, genuine-domain settlement wire and OFF gates; structural fixtures");
    }
}
