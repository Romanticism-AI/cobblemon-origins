package origins.wilddrops;

import com.mojang.serialization.JsonOps;
import java.nio.charset.StandardCharsets;
import java.util.Arrays;
import java.util.HexFormat;
import java.util.UUID;
import java.util.regex.Pattern;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_6903;
import net.minecraft.class_7225;

/** OFF exact native debit-only primary readback; no inventory/save writer, mount or authority. */
final class NativeDropDepositEvidence {
    private static final String DOMAIN="ORIGINS-OWNER-VAULT-DEBIT-V1";
    private static final Pattern HASH=Pattern.compile("[0-9a-f]{64}");
    record Scope(UUID world,UUID owner,UUID session,UUID request,String item,int slot,int oldCount,
                 String unitFingerprint,long beforeGeneration,String beforeDigest){}
    record Primary(Scope scope,long generation,String primaryDigest){}
    interface ClosedPrimaryReader {
        /** Independently authenticated exact prior intent, original session and canonical slot selection. */
        Scope sealedOrder(UUID world,UUID request);
        /** Exact same independently verified atomic debit-only primary save, not fallback or current unrelated inventory. */
        Primary durablePrimary(UUID world,UUID request);
        class_2487 copySealedBefore(Scope order);
        class_2487 copyPrimaryAfter(Primary primary);
    }
    static final class Evidence {
        private final Primary primary;
        private Evidence(Primary primary){this.primary=primary;}
    }
    private NativeDropDepositEvidence(){}
    private static boolean id(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
    private static boolean h(String x){return x!=null&&HASH.matcher(x).matches();}
    private static boolean valid(Scope s,UUID world,UUID request,NativeDropCapacityRead.Index index){
        return s!=null&&id(world)&&id(request)&&world.equals(s.world())&&request.equals(s.request())
            &&id(s.owner())&&id(s.session())&&!s.owner().equals(s.world())&&!s.owner().equals(s.request())
            &&!s.owner().equals(s.session())&&!s.session().equals(s.world())&&!s.session().equals(s.request())
            &&!s.world().equals(s.request())&&s.item()!=null&&s.slot()>=0&&s.slot()<36
            &&s.oldCount()>=1&&s.oldCount()<=64&&s.beforeGeneration()>=0&&s.beforeGeneration()!=Long.MAX_VALUE
            &&h(s.beforeDigest())&&h(s.unitFingerprint())&&index.unitFingerprint(s.item()).equals(s.unitFingerprint());
    }
    private static class_1799[] inventory(class_2487 root,UUID owner,class_7225.class_7874 registry){
        if(root==null||!root.method_10573("DataVersion",3)||root.method_10550("DataVersion")!=3955
            ||!root.method_25928("UUID")||!owner.equals(root.method_25926("UUID"))||!root.method_10573("Inventory",9))return null;
        class_2499 inv=root.method_10554("Inventory",10);
        if(!root.method_10580("Inventory").equals(inv)||inv.size()>41)return null;
        var out=new class_1799[41];var seen=new boolean[41];Arrays.fill(out,class_1799.field_8037);
        var ops=registry.method_57093(class_2509.field_11560);
        for(var raw:inv){
            if(!(raw instanceof class_2487 slot)||!slot.method_10573("Slot",1))return null;
            int n=Byte.toUnsignedInt(slot.method_10571("Slot"));
            int i=n<36?n:n>=100&&n<=103?n-64:n==150?40:-1;
            if(i<0||seen[i])return null;
            seen[i]=true;
            var item=class_1799.field_24671.parse(ops,slot).getOrThrow();
            if(item.method_7960()||item.method_7947()<1||item.method_7947()>item.method_7914())return null;
            out[i]=item;
        }
        return out;
    }
    static boolean exactDebit(class_1799[] before,class_1799[] after,int slot,int oldCount,class_1799 canonical){
        if(before==null||after==null||before.length!=41||after.length!=41||slot<0||slot>=36
            ||canonical==null||canonical.method_7960()||canonical.method_7947()!=1||canonical.method_7914()!=64
            ||oldCount<1||oldCount>64)return false;
        for(int i=0;i<41;i++){
            var a=before[i];var b=after[i];
            if(a==null||b==null)return false;
            if(i!=slot){
                if(!class_1799.method_7973(a,b))return false;
            }else{
                if(a.method_7960()||a.method_7947()!=oldCount||!class_1799.method_31577(a,canonical))return false;
                if(oldCount==1){if(!b.method_7960())return false;}
                else if(b.method_7960()||b.method_7947()!=oldCount-1||!class_1799.method_31577(a,b))return false;
            }
        }
        return true;
    }
    static Evidence inspect(boolean requested,byte[] policy,ClosedPrimaryReader host,UUID world,UUID request,
            class_7225.class_7874 registry){
        if(!requested||host==null||registry==null||!id(world)||!id(request))return null;
        try{
            var index=new NativeDropCapacityRead.Index(policy);
            var s=host.sealedOrder(world,request);
            if(!valid(s,world,request,index))return null;
            var primary=host.durablePrimary(world,request);
            if(primary==null||!s.equals(primary.scope())||primary.generation()!=s.beforeGeneration()+1
                ||!h(primary.primaryDigest())||s.beforeDigest().equals(primary.primaryDigest()))return null;
            var rawBefore=host.copySealedBefore(s);var rawAfter=host.copyPrimaryAfter(primary);
            if(rawBefore==null||rawAfter==null)return null;
            var before=rawBefore.method_10553();var after=rawAfter.method_10553();
            var a=inventory(before,s.owner(),registry);var b=inventory(after,s.owner(),registry);
            var descriptor=index.decode(class_6903.method_46632(JsonOps.INSTANCE,registry),s.item());
            if(!exactDebit(a,b,s.slot(),s.oldCount(),descriptor)
                ||!s.equals(host.sealedOrder(world,request))||!primary.equals(host.durablePrimary(world,request)))return null;
            var beforeAgain=host.copySealedBefore(s);var afterAgain=host.copyPrimaryAfter(primary);
            if(!before.equals(beforeAgain)||!after.equals(afterAgain)
                ||!exactDebit(inventory(beforeAgain,s.owner(),registry),inventory(afterAgain,s.owner(),registry),
                               s.slot(),s.oldCount(),descriptor))return null;
            return new Evidence(primary);
        }catch(RuntimeException|LinkageError refused){return null;}
    }
    static byte[] seal(Evidence evidence,SecretKey privateKey)throws java.security.GeneralSecurityException{
        if(evidence==null||privateKey==null||!"HmacSHA256".equals(privateKey.getAlgorithm())
            ||privateKey.getEncoded()==null||privateKey.getEncoded().length!=32)
            throw new IllegalStateException("exact opaque deposit proof and separate key required");
        var p=evidence.primary;var s=p.scope();
        String body=String.join("\t",DOMAIN,s.world().toString(),s.owner().toString(),s.session().toString(),s.request().toString(),
            s.item(),Integer.toString(s.slot()),Integer.toString(s.oldCount()),Integer.toString(s.oldCount()-1),s.unitFingerprint(),
            Long.toString(s.beforeGeneration()),s.beforeDigest(),Long.toString(p.generation()),p.primaryDigest());
        var mac=Mac.getInstance("HmacSHA256");mac.init(privateKey);
        return (body+"\t"+HexFormat.of().formatHex(mac.doFinal(body.getBytes(StandardCharsets.US_ASCII)))+"\n").getBytes(StandardCharsets.US_ASCII);
    }
}
