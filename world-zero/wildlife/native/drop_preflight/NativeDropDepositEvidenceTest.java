package origins.wilddrops;

import com.mojang.serialization.JsonOps;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.UUID;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.class_155;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_2499;
import net.minecraft.class_2509;
import net.minecraft.class_2966;
import net.minecraft.class_6903;
import net.minecraft.class_7225;
import net.minecraft.class_7887;
import net.minecraft.class_9280;
import net.minecraft.class_9334;

public final class NativeDropDepositEvidenceTest {
    static int n;
    static void need(boolean x){n++;if(!x)throw new AssertionError("check "+n);}
    static UUID id(int x){return new UUID(0,x);}
    static final String ITEM="origins:drop_shared_marsh_hide",OTHER="origins:drop_f039_venom_seal";
    static class_2487 item(class_7225.class_7874 reg,class_1799 unit,int slot,int count){
        var stack=unit.method_7972();stack.method_7939(count);
        var out=(class_2487)class_1799.field_24671.encodeStart(reg.method_57093(class_2509.field_11560),stack).getOrThrow();
        out.method_10567("Slot",(byte)slot);return out;
    }
    static class_2487 root(class_7225.class_7874 reg,class_1799 unit,class_1799 other,int count,int extra){
        var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",id(22));
        var slots=new class_2499();if(count>0)slots.add(item(reg,unit,5,count));
        slots.add(item(reg,other,35,extra));slots.add(item(reg,other,100,1));slots.add(item(reg,other,150,1));
        root.method_10566("Inventory",slots);return root;
    }
    static NativeDropDepositEvidence.ClosedPrimaryReader fixture(NativeDropDepositEvidence.Scope s,
            NativeDropDepositEvidence.Primary p,class_2487 before,class_2487 after){
        return new NativeDropDepositEvidence.ClosedPrimaryReader(){
            public NativeDropDepositEvidence.Scope sealedOrder(UUID w,UUID r){return s;}
            public NativeDropDepositEvidence.Primary durablePrimary(UUID w,UUID r){return p;}
            public class_2487 copySealedBefore(NativeDropDepositEvidence.Scope order){return before.method_10553();}
            public class_2487 copyPrimaryAfter(NativeDropDepositEvidence.Primary primary){return after.method_10553();}
        };
    }
    public static void main(String[] args)throws Exception{
        byte[] raw=Files.readAllBytes(Path.of(args[0]));var index=new NativeDropCapacityRead.Index(raw);
        class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
        var ops=class_6903.method_46632(JsonOps.INSTANCE,reg);
        var unit=index.decode(ops,ITEM);var other=index.decode(ops,OTHER);
        var s=new NativeDropDepositEvidence.Scope(id(21),id(22),id(23),id(24),ITEM,5,64,index.unitFingerprint(ITEM),100,"a".repeat(64));
        var p=new NativeDropDepositEvidence.Primary(s,101,"b".repeat(64));
        var before=root(reg,unit,other,64,2);var after=root(reg,unit,other,63,2);
        var host=fixture(s,p,before,after);
        need(NativeDropDepositEvidence.inspect(false,raw,host,id(21),id(24),reg)==null);
        need(NativeDropDepositEvidence.inspect(true,raw,null,id(21),id(24),reg)==null);
        var proof=NativeDropDepositEvidence.inspect(true,raw,host,id(21),id(24),reg);need(proof!=null);
        need(NativeDropDepositPreflight.reviewed(false,null,null)==null);
        need(NativeDropDepositPreflight.reviewed(true,raw,null)==null);
        var live=new class_1799[41];java.util.Arrays.fill(live,class_1799.field_8037);
        live[5]=unit.method_7972();live[5].method_7939(64);
        live[40]=other.method_7972();
        need(NativeDropDepositPreflight.matches(live,5,64,unit));
        need(!NativeDropDepositPreflight.matches(live,5,63,unit));
        need(!NativeDropDepositPreflight.matches(live,40,1,other));
        need(!NativeDropDepositPreflight.matches(live,5,64,other));
        var changed=live.clone();changed[40]=changed[40].method_7972();changed[40].method_7939(2);
        need(!NativeDropDepositPreflight.same(live,changed));
        need(NativeDropDepositPreflight.same(live,live.clone()));
        byte[] key=new byte[32];for(int i=0;i<32;i++)key[i]=(byte)i;
        var receipt=NativeDropDepositEvidence.seal(proof,new SecretKeySpec(key,"HmacSHA256"));
        if(args.length==2)Files.write(Path.of(args[1]),receipt);
        need(NativeDropDepositEvidence.inspect(true,raw,host,id(21),id(25),reg)==null);
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,p,before,root(reg,unit,other,62,2)),id(21),id(24),reg)==null);
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,p,before,root(reg,unit,other,63,3)),id(21),id(24),reg)==null);
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,p,before,root(reg,other,other,63,2)),id(21),id(24),reg)==null);
        var fake=unit.method_7972();fake.method_57379(class_9334.field_49637,new class_9280(641999));
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,p,root(reg,fake,other,64,2),root(reg,fake,other,63,2)),id(21),id(24),reg)==null);
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,new NativeDropDepositEvidence.Primary(s,102,"b".repeat(64)),before,after),id(21),id(24),reg)==null);
        var badOwner=after.method_10553();badOwner.method_25927("UUID",id(99));
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,p,before,badOwner),id(21),id(24),reg)==null);
        var changedArmor=after.method_10553();changedArmor.method_10554("Inventory",10).set(2,item(reg,other,100,2));
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(s,p,before,changedArmor),id(21),id(24),reg)==null);
        var one=new NativeDropDepositEvidence.Scope(id(21),id(22),id(23),id(24),ITEM,5,1,index.unitFingerprint(ITEM),100,"a".repeat(64));
        need(NativeDropDepositEvidence.inspect(true,raw,fixture(one,new NativeDropDepositEvidence.Primary(one,101,"b".repeat(64)),
            root(reg,unit,other,1,2),root(reg,unit,other,0,2)),id(21),id(24),reg)!=null);
        var rows=java.util.List.of(new NativeDropCapacityRead.Row(ITEM,1));
        var policy=NativeDropCapacityRead.depositPolicy(ITEM);
        need(policy.equals("98cc9b3f7b0642b8d33de9d22ee970642e0d5603b0b123107c50400e2103c6bc"));
        var claim="3".repeat(64);
        var digest=NativeDropCapacityRead.digest(claim,id(22),policy,rows);
        need(index.admits(new NativeDropCapacityRead.Claim(claim,digest,id(22),policy,rows)));
        var wrong=java.util.List.of(new NativeDropCapacityRead.Row(OTHER,1));
        need(!index.admits(new NativeDropCapacityRead.Claim(claim,NativeDropCapacityRead.digest(claim,id(22),policy,wrong),id(22),policy,wrong)));
        try{NativeDropDepositEvidence.seal(null,new SecretKeySpec(key,"HmacSHA256"));throw new AssertionError();}
        catch(IllegalStateException expected){n++;}
        System.out.println(n+" exact native deposit codec/debit/fingerprint/refusal cases passed");
    }
}
