package origins.nativeproof;
import java.util.*;
import javax.crypto.*;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
final class FactionHealthNativeLeaseTest {
    static UUID u(int i){return new UUID(0,i);}
    public static void main(String[] args)throws Exception{
        class_155.method_36208();class_2966.method_12851();
        var a=new class_1324(class_5134.field_23716,x->{});a.method_6192(20);
        var unrelated=new class_1322(class_2960.method_60654("origins_private:unrelated_health"),.10,class_1322.class_1323.field_6331);a.method_26837(unrelated);
        double before=a.method_6194();var nbt=a.method_26839();
        var applied=FactionHealthNativeLease.add(a);
        assert applied.result()==FactionHealthNativeLease.Result.APPLIED&&Math.abs(a.method_6194()-before*1.02)<1e-12;
        assert FactionHealthNativeLease.add(a).result()==FactionHealthNativeLease.Result.FOREIGN;
        assert FactionHealthNativeLease.remove(applied.modifier())==FactionHealthNativeLease.Result.REMOVED&&a.method_6194()==before&&nbt.equals(a.method_26839())&&a.method_6199(unrelated.comp_2447())==unrelated;
        var foreign=new class_1322(FactionHealthNativeLease.id(),.02,class_1322.class_1323.field_6331);a.method_26835(foreign);
        assert FactionHealthNativeLease.remove(applied.modifier())==FactionHealthNativeLease.Result.FOREIGN&&a.method_6199(FactionHealthNativeLease.id())==foreign;
        assert FactionHealthNativeLease.add(new class_1324(class_5134.field_23719,x->{})).result()==FactionHealthNativeLease.Result.REFUSED;
        var scope=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
        long now=1L<<34;
        var c=new FactionHealthNativeLease.Claim(scope,"zapdos",u(3),u(4),u(5),200,now,now+80,"a".repeat(64));
        byte[] key=new byte[32];Arrays.fill(key,(byte)91);
        var mac=Mac.getInstance("HmacSHA256");mac.init(new SecretKeySpec(key,"HmacSHA256"));
        var raw=FiftyRegionalAdmission.canonical(List.of(FactionHealthNativeLease.DOMAIN,c.fields()));var tag=mac.doFinal(raw);
        var signed=new FactionHealthNativeLease.Signed(c,tag);
        assert FactionHealthNativeLease.verified(signed,now,key)&&FactionHealthNativeLease.verified(signed,now+79,key)&&!FactionHealthNativeLease.verified(signed,now+80,key);
        assert !FactionHealthNativeLease.verified(new FactionHealthNativeLease.Signed(new FactionHealthNativeLease.Claim(scope,"zapdos",u(3),u(4),u(5),201,now,now+80,"a".repeat(64)),tag),now,key);
        assert !FactionHealthNativeLease.verified(signed,now,new byte[32]);
        assert FactionHealthNativeLease.candidate(false,null,null)==null;
        if(args.length==1){var d=java.nio.file.Path.of(args[0]);java.nio.file.Files.createDirectories(d);java.nio.file.Files.write(d.resolve("lease.json"),raw);java.nio.file.Files.writeString(d.resolve("lease.hmac"),HexFormat.of().formatHex(tag));}
        System.out.println("Exact detached native +2% max health nonstacking transient modifier; signed saved-clock lease and foreign-safe expiry passed; no live buff");
    }
}
