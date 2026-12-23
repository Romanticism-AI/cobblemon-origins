package origins.wilddrops;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import com.google.gson.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Detached signed worker control frame test on the actual Java reader.
 * No fake native actor, no host bind, no native item grant. */
public final class CorrectedDropNativeMailboxWireFixture{
 public static void main(String[] args)throws Exception{
  if(args.length!=7)throw new IllegalArgumentException("root primary tick owner nonce state coordinator");
  Path root=Path.of(args[0]).toAbsolutePath(),primary=Path.of(args[1]).toAbsolutePath();long tick=Long.parseLong(args[2]);UUID owner=UUID.fromString(args[3]),nonce=UUID.fromString(args[4]);String state=args[5];
  var outer=JsonParser.parseString(Files.readString(root.resolve("current.drop-control"))).getAsJsonObject();var doc=JsonParser.parseString(new String(HexFormat.of().parseHex(outer.get("raw").getAsString()),java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();var sc=doc.getAsJsonObject("scope");
  var scope=new CorrectedNativeOwnerFence.Scope(UUID.fromString(sc.get("world").getAsString()),UUID.fromString(sc.get("deployment").getAsString()),sc.get("stage").getAsString(),sc.get("geometry").getAsString(),sc.get("packset").getAsString(),sc.get("runtime").getAsString());
  var boot=UUID.fromString(doc.get("boot").getAsString());byte[] a=new byte[32],b=new byte[32];Arrays.fill(a,(byte)186);Arrays.fill(b,(byte)187);var game=Thread.currentThread();
  try(var pool=Executors.newSingleThreadExecutor()){
   var mb=pool.submit(()->new CorrectedDropNativeMailbox(true,root,primary,game,scope,boot,new SecretKeySpec(a,"HmacSHA256"),new SecretKeySpec(b,"HmacSHA256"),new SecretKeySpec(HexFormat.of().parseHex(args[6]),"HmacSHA256"),CorrectedDropBook.hash(a),CorrectedDropBook.hash(b))).get();
   try{
    if(!mb.touch(tick))throw new AssertionError("native tick");
    for(int i=0;i<40&&mb.row(nonce)==null;i++)Thread.sleep(25);
    var r=mb.row(nonce);if(r==null||!r.owner().equals(owner)||!r.nonce().equals(nonce)||!r.state().equals(state)||!mb.demand().contains(owner)&&!state.equals("COMMITTED"))throw new AssertionError("actual worker control frame absent");
    if(Set.of("RESERVED","STARTED","COMMITTED").contains(state)&&r.authority()==null)throw new AssertionError("actual common permit absent");
    if(!mb.touch(tick+11)||mb.row(nonce)!=null||!mb.demand().isEmpty())throw new AssertionError("expired worker control still admitted");
   }finally{mb.close();}
  }
  System.out.println("PASS actual Java signed DROP worker control, owner/nonce/phase and expiry; detached only");
 }
}
