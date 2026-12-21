package origins.iceglass;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
final class IceglassNativeWireTest {
    static void need(boolean b){if(!b)throw new AssertionError("exact native private IPC wire");}
    public static void main(String[] args)throws Exception{
        byte[] raw=Files.readAllBytes(Path.of(args[0]));
        var p=IceglassNativeWire.decodePlan(raw);
        need(p!=null&&p.before().size()==41&&p.after().get(0).pick().hand().equals("mainhand"));
        String s=new String(raw,StandardCharsets.US_ASCII);
        need(IceglassNativeWire.decodePlan((s+"\n").getBytes(StandardCharsets.US_ASCII))==null);
        need(IceglassNativeWire.decodePlan(s.replace("B\t0\t-","B\t1\t-").getBytes(StandardCharsets.US_ASCII))==null);
        need(IceglassNativeWire.decodePlan(s.replace(p.beforeSha(),"0".repeat(64)).getBytes(StandardCharsets.US_ASCII))==null);
        var seat=p.beforeSeat();
        var saved=new IceglassNativeRead.Saved(p.nonce(),seat.owner(),seat.session(),seat.world(),seat.revision()+1,p.beforeSha(),p.afterSha(),p.selected(),p.after(),seat.geometry());
        var proof=IceglassNativeWire.encodeProof(p,new IceglassNativeMutation.DurableProof("a".repeat(64),saved));
        need(proof!=null);Files.write(Path.of(args[1]),proof);
        System.out.println("Iceglass Python-native canonical private IPC roundtrip passed");
    }
}
