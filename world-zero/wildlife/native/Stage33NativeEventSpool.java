package origins.nativeproof;

import com.google.gson.*;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.util.*;

/** Signed native scheduler transport only. No event minting, runtime mount,
 * scheduler write, credentials or real deployment keys are supplied. */
final class Stage33NativeEventSpool implements AutoCloseable {
    static final String ARCHIVE="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
    static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
    static final String PACKSET="8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873";
    static final String POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296";
    static final String DOMAIN="ORIGINS-STAGE33-NATIVE-SCHEDULER-EVENT-V1";
    static final int MAX_GUARDIAN_EVIDENCE=262144;
    static final int MAX_GUARDIAN_FILE=MAX_GUARDIAN_EVIDENCE+256;
    static final String HEADER="ORIGINS-NATIVE-STAGE33-EVENT-SPOOL-1";
    static final Map<String,String> PURPOSE=Map.of("admit","admission","prepare","survey","test","survey","combine","survey","bind","binding",
        "guardian","guardian","egg","egg","return","return","leave","presence");
    private final Path root;
    private final Map<String,String> scope;
    private final String purpose;
    private final byte[] key;
    private boolean closed;
    private Stage33NativeEventSpool(Path root,Map<String,String> scope,String purpose,byte[] key){this.root=root;this.scope=Map.copyOf(scope);this.purpose=purpose;this.key=key.clone();}
    static boolean id(String s){return s!=null&&s.matches("[0-9a-f]{32}")&&!s.equals("0".repeat(32));}
    static boolean exactScope(Map<String,String> s){
        return s!=null&&s.keySet().equals(Set.of("deployment","world","archive","policy","stage","packset"))&&
            id(s.get("deployment"))&&id(s.get("world"))&&!s.get("deployment").equals(s.get("world"))&&ARCHIVE.equals(s.get("archive"))&&
            STAGE.equals(s.get("stage"))&&PACKSET.equals(s.get("packset"))&&POLICY.equals(s.get("policy"));
    }
    private static boolean privateRoot(Path p)throws IOException{
        return p!=null&&p.isAbsolute()&&p.equals(p.toRealPath())&&Files.isDirectory(p,LinkOption.NOFOLLOW_LINKS)&&
            Files.getPosixFilePermissions(p,LinkOption.NOFOLLOW_LINKS).equals(PosixFilePermissions.fromString("rwx------"));
    }
    static Optional<Stage33NativeEventSpool> openReviewed(boolean explicit,Path root,Map<String,String> scope,String purpose,byte[] key,String pin,String deploymentKeyPin){
        try{
            if(!explicit||!exactScope(scope)||!PURPOSE.containsValue(purpose)||key==null||key.length<32||pin==null||deploymentKeyPin==null||
                pin.equals(deploymentKeyPin)||!deploymentKeyPin.matches("[0-9a-f]{64}")||!privateRoot(root)||
                !HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(key)).equals(pin))return Optional.empty();
            return Optional.of(new Stage33NativeEventSpool(root,scope,purpose,key));
        }catch(IOException|NoSuchAlgorithmException|RuntimeException|LinkageError denied){return Optional.empty();}
    }
    private static JsonElement sorted(JsonElement raw){
        if(raw.isJsonObject()){
            var obj=new JsonObject();new TreeMap<>(raw.getAsJsonObject().asMap()).forEach((k,v)->obj.add(k,sorted(v)));return obj;
        }
        if(raw.isJsonArray()){var arr=new JsonArray();for(var x:raw.getAsJsonArray())arr.add(sorted(x));return arr;}
        return raw;
    }
    static String checkedEvent(byte[] raw,String mac,byte[] key,Map<String,String> scope,String purpose){
        try{
            if(!exactScope(scope)||key==null||key.length<32||raw==null||raw.length==0||raw.length>4096||mac==null||!mac.matches("[0-9a-f]{64}")||
                !MessageDigest.isEqual(mac.getBytes(StandardCharsets.US_ASCII),GuardianMultiReviewReceipt.mac(key,raw).getBytes(StandardCharsets.US_ASCII)))return null;
            for(byte b:raw)if(b<0)return null;
            var json=new String(raw,StandardCharsets.US_ASCII);var doc=JsonParser.parseString(json);
            if(!new GsonBuilder().disableHtmlEscaping().create().toJson(sorted(doc)).equals(json)||!doc.isJsonArray())return null;
            var arr=doc.getAsJsonArray();if(arr.size()!=2||!arr.get(0).getAsString().equals(DOMAIN)||!arr.get(1).isJsonObject())return null;
            var v=arr.get(1).getAsJsonObject();
            if(!v.keySet().equals(Set.of("scope","kind","run","event","actor","session","observed","payload","nativeProofSha"))||
                !v.get("scope").isJsonObject()||!v.get("scope").getAsJsonObject().keySet().equals(scope.keySet())||
                !purpose.equals(PURPOSE.get(v.get("kind").getAsString()))||!v.get("payload").isJsonObject()||
                !v.get("nativeProofSha").getAsString().matches("[0-9a-f]{64}"))return null;
            for(var e:scope.entrySet())if(!v.getAsJsonObject("scope").get(e.getKey()).getAsString().equals(e.getValue()))return null;
            var ids=List.of(v.get("run").getAsString(),v.get("event").getAsString(),v.get("actor").getAsString(),v.get("session").getAsString());
            if(ids.stream().anyMatch(x->!id(x))||new HashSet<>(ids).size()!=4||!v.get("observed").toString().matches("0|[1-9][0-9]{0,18}")||
                Long.parseLong(v.get("observed").toString())<0)return null;
            return ids.get(1);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
    /** Transport of a caller-supplied independently signed native receipt only. */
    synchronized boolean publish(byte[] raw,String mac)throws IOException{
        if(closed)return false;
        raw=raw==null?null:raw.clone();
        String event=checkedEvent(raw,mac,key,scope,purpose);if(event==null)throw new IOException("missing exact signed Stage33 native event");
        byte[] head=(HEADER+"\n"+purpose+"\n"+raw.length+"\n"+mac+"\n").getBytes(StandardCharsets.US_ASCII);
        byte[] envelope=Arrays.copyOf(head,head.length+raw.length);System.arraycopy(raw,0,envelope,head.length,raw.length);
        return GuardianMultiReviewSpool.publishNativeStage33Exact(root,event,envelope);
    }
    @Override public synchronized void close(){closed=true;Arrays.fill(key,(byte)0);}
}
