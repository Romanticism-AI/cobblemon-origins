package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.io.IOException;
import javax.crypto.spec.SecretKeySpec;
public final class RenewableNativeReceiptSpoolTest{
 static int n;static void need(boolean x){n++;if(!x)throw new AssertionError("case "+n);}
 public static void main(String[] a)throws Exception{
   Path dir=Files.createTempDirectory("renewable-receipt-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
   String first="a".repeat(64),second="b".repeat(64);byte[] raw={1,2,3},other={2,3,4};
   try{
      RenewableNativeReceiptSpool.publishExact(dir,first,raw);
      RenewableNativeReceiptSpool.publishExact(dir,first,raw);
      RenewableNativeReceiptSpool.publishExact(dir,second,other);
      need(java.util.Arrays.equals(Files.readAllBytes(dir.resolve(first+".receipt")),raw));
      need(java.util.Arrays.equals(Files.readAllBytes(dir.resolve(second+".receipt")),other));
      try{RenewableNativeReceiptSpool.publishExact(dir,first,other);throw new AssertionError("clobber");}catch(IOException expected){n++;}
      try{RenewableNativeReceiptSpool.publishExact(dir,"../escape",other);throw new AssertionError("bad serial");}catch(IOException expected){n++;}
      try{RenewableNativeReceiptSpool.publishStart(dir,null,new SecretKeySpec(new byte[32],"HmacSHA256"),true);throw new AssertionError("fabricated start");}catch(IllegalStateException expected){n++;}
      try{RenewableNativeReceiptSpool.publishTerminal(dir,null,new SecretKeySpec(new byte[32],"HmacSHA256"),true);throw new AssertionError("fabricated terminal");}catch(IllegalStateException expected){n++;}
      need(Files.readAttributes(dir.resolve(first+".receipt"),java.nio.file.attribute.PosixFileAttributes.class).permissions().equals(PosixFilePermissions.fromString("rw-------")));
      try(var stream=Files.list(dir)){need(stream.count()==2);}
   }finally{try(var stream=Files.list(dir)){for(Path f:stream.toList())Files.delete(f);}Files.delete(dir);}
   System.out.println(n+" exact immutable renewable spool fixture cases passed");
 }
}
