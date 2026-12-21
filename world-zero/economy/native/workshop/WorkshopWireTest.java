package origins.workshop;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
final class WorkshopWireTest{
 static void need(boolean b){if(!b)throw new AssertionError("Workshop wire");}
 public static void main(String[] args)throws Exception{
 byte[] raw=Files.readAllBytes(Path.of(args[0]));var e=WorkshopWire.parse(raw);need(e!=null&&e.plan().recipe().equals("reedlock_poultice")&&e.plan().grade()==2&&e.plan().debits().size()==2);
 String text=new String(raw,StandardCharsets.US_ASCII);need(WorkshopWire.parse(text.replace("PA\t","PX\t").getBytes(StandardCharsets.US_ASCII))==null);
 need(WorkshopWire.parse(text.replace("reedlock_poultice","stormfern_wrap").getBytes(StandardCharsets.US_ASCII))==null);
 need(WorkshopWire.parse(text.replace("\nB\t0\t","\nB\t1\t").getBytes(StandardCharsets.US_ASCII))==null);
 need(WorkshopWire.parse(text.replace("D\t0\t","D\t40\t").getBytes(StandardCharsets.US_ASCII))==null);
 var p=e.plan();need(e.tick()==30&&e.afterProgress().xp().get(2)==26);
 var synthetic=new WorkshopFabricReceipt.DurableProof("f".repeat(64),WorkshopFabricReceipt.mark(p,e.afterProgress()));var proof=WorkshopWire.encodeProof(e,synthetic);need(proof!=null);Files.write(Path.of(args[1]),proof);
 System.out.println("PASS: exact Python Workshop wire, native snapshot/XP/debit recomputation and malformed refusal");
 }
}
