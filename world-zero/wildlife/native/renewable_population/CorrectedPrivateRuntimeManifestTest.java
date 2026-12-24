package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
/** Detached operator data preflight. No real permit, client or world. */
public final class CorrectedPrivateRuntimeManifestTest{
 private interface Run{void run()throws Exception;}
 private static void denied(Run r)throws Exception{try{r.run();throw new AssertionError("unreviewed manifest accepted");}catch(AssertionError e){throw e;}catch(Exception expected){}}
 private static void write(Path p,byte[] x)throws Exception{Files.write(p,x);Files.setPosixFilePermissions(p,PosixFilePermissions.fromString("rw-------"));}
 private static byte[] signed(KeyPair k,byte[] x)throws Exception{var s=Signature.getInstance("Ed25519");s.initSign(k.getPrivate());s.update(x);return s.sign();}
 public static void main(String[] ignored)throws Exception{
  Path root=Files.createTempDirectory("origins-data-only-test");Path raw=root.resolve("manifest"),sig=root.resolve("signature"),pub=root.resolve("public");
  try{
   var kp=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();var der=kp.getPublic().getEncoded();write(pub,der);String pin=CorrectedWoodlandRuntimeComposition.sha(der);
   byte[] a="{\"schema\":\"origins/private-runtime-operator-data/1\"}".getBytes(StandardCharsets.UTF_8);
   write(raw,a);write(sig,signed(kp,a));denied(()->CorrectedPrivateRuntimeManifest.read(raw,sig,pub,"0".repeat(64)));
   denied(()->CorrectedPrivateRuntimeManifest.read(raw,sig,pub,pin)); // valid signature alone cannot manufacture expected records
   byte[] duplicate="{\"schema\":\"origins/private-runtime-operator-data/1\",\"schema\":\"origins/private-runtime-operator-data/1\"}".getBytes(StandardCharsets.UTF_8);
   write(raw,duplicate);write(sig,signed(kp,duplicate));denied(()->CorrectedPrivateRuntimeManifest.read(raw,sig,pub,pin));
   write(raw,a);write(sig,new byte[64]);denied(()->CorrectedPrivateRuntimeManifest.read(raw,sig,pub,pin));
   Files.setPosixFilePermissions(raw,PosixFilePermissions.fromString("rw-r--r--"));denied(()->CorrectedPrivateRuntimeManifest.read(raw,sig,pub,pin));
   Files.delete(raw);Files.createSymbolicLink(raw,pub);denied(()->CorrectedPrivateRuntimeManifest.read(raw,sig,pub,pin));
   String prop="origins.privateRuntime.manifest";String old=System.getProperty(prop);
   try{System.clearProperty(prop);denied(()->new CorrectedPrivateRuntimeEntrypoint().onInitializeServer());}
   finally{if(old!=null)System.setProperty(prop,old);else System.clearProperty(prop);}
   System.out.println("PASS six exact data-only manifest bounds and explicit missing-config entrypoint; no assumed permit, no activation");
  }finally{for(Path p:List.of(raw,sig,pub))Files.deleteIfExists(p);Files.deleteIfExists(root);}
 }
}
