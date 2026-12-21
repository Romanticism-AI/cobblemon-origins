package origins.workshop;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
final class FieldUseWireTest{
 public static void main(String[] args)throws Exception{
  byte[] raw=Files.readAllBytes(Path.of(args[0]));var e=FieldUseWire.parse(raw);if(e==null)throw new AssertionError("field wire");
  String t=new String(raw,StandardCharsets.US_ASCII);if(FieldUseWire.parse(t.replace("cistern_fitting","frostiron_brace").getBytes(StandardCharsets.US_ASCII))!=null)throw new AssertionError("field altered request");
  var p=FieldUseWire.proof(e,new FieldUseFabricReceipt.Proof("e".repeat(64),e.intent().mark()));if(p==null)throw new AssertionError("field proof");
  Files.write(Path.of(args[1]),p);System.out.println("PASS: exact current field Python-native canonical plan and synthetic proof wire");
 }
}
