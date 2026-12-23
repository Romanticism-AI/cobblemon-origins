package origins.nativeproof;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.security.*;
import java.util.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedWoodlandBootSpoolTest{
 static int n;static void need(boolean b){n++;if(!b)throw new AssertionError("boot spool "+n);}
 static String h(int i){return String.format("%064x",i);}
 static CorrectedWoodlandBootCoordinator.Request request(int id){
  var p=Woodland43NativeScope.exact(new UUID(0,1),new UUID(0,2));var s=new CorrectedNativeOwnerFence.Scope(p.world(),p.deployment(),p.reviewStage(),p.geometry(),p.providerPackset(),h(1));
  var a=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,String>(CorrectedWoodlandRuntimeComposition.Kind.class);int n=2;for(var k:CorrectedWoodlandRuntimeComposition.Kind.values())a.put(k,h(n++));
  return new CorrectedWoodlandBootCoordinator.Request(s,new UUID(0,id),h(20),h(21),h(22),a);
 }
 static CorrectedWoodlandBootCoordinator.Signed wire()throws Exception{var k=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();var signer=Signature.getInstance("Ed25519");signer.initSign(k.getPrivate());byte[] b={1,2,3};signer.update(b);return new CorrectedWoodlandBootCoordinator.Signed(b,signer.sign(),k.getPublic().getEncoded(),100,200);}
 public static void main(String[] unused)throws Exception{
  var q=request(3);var r=new CorrectedWoodlandBootCoordinator.Response(q,wire(),wire(),wire());byte[] raw=CorrectedWoodlandBootSpool.responseBytes(r);
  need(CorrectedWoodlandBootCoordinator.responseMatches(q,CorrectedWoodlandBootSpool.parse(q,raw),101));
  need(!CorrectedWoodlandBootCoordinator.responseMatches(q,r,201));need(!CorrectedWoodlandBootCoordinator.responseMatches(request(4),r,101));
  var same=new CorrectedWoodlandBootCoordinator.Response(q,r.operatorBinding(),r.operatorBinding(),r.ownerFenceActivation());need(!CorrectedWoodlandBootCoordinator.responseMatches(q,same,101));
  try{CorrectedWoodlandBootSpool.parse(request(4),raw);throw new AssertionError();}catch(IllegalArgumentException expected){n++;}
  try{CorrectedWoodlandBootSpool.parse(q,(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)+" ").getBytes(java.nio.charset.StandardCharsets.US_ASCII));throw new AssertionError();}catch(IllegalArgumentException expected){n++;}
  Path root=Files.createTempDirectory("origins-private-boot-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));
  try(var spool=CorrectedWoodlandBootSpool.open(true,root)){
   need(spool.enqueue(q));need(!spool.enqueue(request(4)));
   String sha=CorrectedWoodlandRuntimeComposition.sha(CorrectedWoodlandBootSpool.requestBytes(q));Path req=root.resolve(sha+".request");
   long deadline=System.nanoTime()+5_000_000_000L;
   while(!Files.exists(req)&&System.nanoTime()<deadline)Thread.sleep(20);
   need(Arrays.equals(Files.readAllBytes(req),CorrectedWoodlandBootSpool.requestBytes(q)));need(Files.getPosixFilePermissions(req).equals(PosixFilePermissions.fromString("rw-------")));
   need(spool.cached(q)==null);
   Path tmp=root.resolve(".response.tmp");Files.createFile(tmp,PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));Files.write(tmp,raw);
   Files.move(tmp,root.resolve(sha+".response"));
   CorrectedWoodlandBootCoordinator.Response got=null;while(got==null&&System.nanoTime()<deadline){got=spool.cached(q);Thread.sleep(20);}
   need(got!=null&&CorrectedWoodlandBootCoordinator.responseMatches(q,got,101));
   need(Arrays.equals(CorrectedWoodlandBootSpool.responseBytes(got),raw));
  }finally{try(var files=Files.list(root)){for(Path f:files.toList())Files.delete(f);}Files.delete(root);}
  need(CorrectedWoodlandBootSpool.open(false,null)==null);
  System.out.println("PASS "+n+" exact private independently signed boot coordinator wire/no-clobber tests; no native activation");
 }
}
