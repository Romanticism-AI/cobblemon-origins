package origins.nativeproof;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.MessageDigest;
import java.util.*;
final class Stage33NativeEventSpoolTest {
    static int n;
    static void need(boolean b,String why){n++;if(!b)throw new AssertionError(why);}
    static String id(int i){return String.format("%032x",i);}
    static String hex(byte[] raw)throws Exception{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw));}
    static byte[] packet(Map<String,String> scope,int event)throws Exception{
        String r="[\""+Stage33NativeEventSpool.DOMAIN+"\",{\"actor\":\""+id(1)+"\",\"event\":\""+id(event)+
            "\",\"kind\":\"admit\",\"nativeProofSha\":\""+hex(id(event).getBytes(StandardCharsets.US_ASCII))+
            "\",\"observed\":110,\"payload\":{\"dungeon\":\"reedglass\",\"expires\":200,\"roster\":[{\"actor\":\""+id(1)+
            "\",\"className\":\"Warrior\",\"lead\":\""+id(3)+"\",\"level\":6,\"profileProofSha\":\""+"5".repeat(64)+"\",\"realm\":\"zapdos\",\"root\":\"F003\",\"session\":\""+id(2)+
            "\",\"species\":\"cobblemon:magikarp\"}]},\"run\":\""+id(210)+"\",\"scope\":{\"archive\":\""+scope.get("archive")+"\",\"deployment\":\""+scope.get("deployment")+
            "\",\"packset\":\""+scope.get("packset")+"\",\"policy\":\""+scope.get("policy")+"\",\"stage\":\""+scope.get("stage")+
            "\",\"world\":\""+scope.get("world")+"\"},\"session\":\""+id(2)+"\"}]";
        return r.getBytes(StandardCharsets.US_ASCII);
    }
    public static void main(String[] args)throws Exception{
        var root=args.length==0?Files.createTempDirectory("origins-stage33-event-spool-").toRealPath():Files.createDirectory(Path.of(args[0])).toRealPath();
        Files.setPosixFilePermissions(root,PosixFilePermissions.fromString("rwx------"));
        var scope=Map.of("deployment",id(100),"world",id(101),"archive",Stage33NativeEventSpool.ARCHIVE,"stage",Stage33NativeEventSpool.STAGE,
            "packset",Stage33NativeEventSpool.PACKSET,"policy",Stage33NativeEventSpool.POLICY);
        byte[] key=new byte[32];Arrays.fill(key,(byte)10);String pin=hex(key);
        byte[] raw=packet(scope,1001);String mac=GuardianMultiReviewReceipt.mac(key,raw);
        need(Stage33NativeEventSpool.checkedEvent(raw,mac,key,scope,"admission").equals(id(1001)),"exact synthetic signed packet");
        need(Stage33NativeEventSpool.checkedEvent(raw,mac,key,scope,"guardian")==null,"wrong purpose");
        for(String clock:List.of("4294967296","9223372036854775807","9223372036854775808","-1","1.0","1e3")){
            var wire=new String(raw,StandardCharsets.US_ASCII).replace("\"observed\":110","\"observed\":"+clock).getBytes(StandardCharsets.US_ASCII);
            boolean valid=clock.equals("4294967296")||clock.equals("9223372036854775807");
            need((Stage33NativeEventSpool.checkedEvent(wire,GuardianMultiReviewReceipt.mac(key,wire),key,scope,"admission")!=null)==valid,"exact saved world clock "+clock);
        }
        need(Stage33NativeEventSpool.checkedEvent(raw,"0".repeat(64),key,scope,"admission")==null,"wrong MAC");
        var other=new HashMap<>(scope);other.put("stage","0".repeat(64));
        need(Stage33NativeEventSpool.checkedEvent(raw,mac,key,other,"admission")==null,"wrong stage");
        need(Stage33NativeEventSpool.openReviewed(false,root,scope,"admission",key,pin,"1".repeat(64)).isEmpty(),"inert by default");
        need(Stage33NativeEventSpool.openReviewed(true,root,scope,"admission",key,pin,pin).isEmpty(),"same deployment/event key");
        try(var spool=Stage33NativeEventSpool.openReviewed(true,root,scope,"admission",key,pin,"1".repeat(64)).orElseThrow()){
            need(spool.publish(raw,mac),"fresh exact durable file");need(!spool.publish(raw,mac),"no duplicate write");
            var changed=new String(raw,StandardCharsets.US_ASCII).replace("reedglass","moraine").getBytes(StandardCharsets.US_ASCII);
            try{spool.publish(changed,GuardianMultiReviewReceipt.mac(key,changed));throw new AssertionError("changed retained event");}
            catch(java.io.IOException expected){n++;}
        }
        need(Files.isRegularFile(root.resolve("native33-event-"+id(1001)+".review")),"private exact distinct file");
        if(args.length==0){try(var files=Files.list(root)){for(var p:files.toList())Files.delete(p);}Files.delete(root);}
        System.out.println("Stage33 exact signed event transport "+n+" pure native ABI/file cases PASS; no native event minted");
    }
}
