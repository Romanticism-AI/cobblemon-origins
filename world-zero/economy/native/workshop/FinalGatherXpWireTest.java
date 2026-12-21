package origins.workshop;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
final class FinalGatherXpWireTest{
 static void need(boolean b){if(!b)throw new AssertionError("final XP wire");}
 public static void main(String[] args)throws Exception{
  need(args.length==2);byte[] raw=Files.readAllBytes(Path.of(args[0]));var m=FinalGatherXpWire.decode(raw);need(m!=null&&m.change().material().equals("stormfern_fiber")&&m.xpBefore().get(1)==719&&m.xpAfter().get(1)==720);String text=new String(raw,StandardCharsets.UTF_8);need(FinalGatherXpWire.decode((" "+text).getBytes(StandardCharsets.UTF_8))==null);need(FinalGatherXpWire.decode(text.replace("\"grade\":3","\"grade\":3,\"grade\":3").getBytes(StandardCharsets.UTF_8))==null);need(FinalGatherXpWire.decode(text.replace("\"xp_after\":[0,720,0]","\"xp_after\":[0,719,0]").getBytes(StandardCharsets.UTF_8))==null);Files.write(Path.of(args[1]),FinalGatherXpWire.encodeAck(new FinalGatherXpReceipt.DurableProof("f".repeat(64),m)),StandardOpenOption.CREATE_NEW);
  System.out.println("PASS exact Python final gather XP wire and detached native acknowledgement, duplicate/noncanonical and wrong XP refused");
 }
}
