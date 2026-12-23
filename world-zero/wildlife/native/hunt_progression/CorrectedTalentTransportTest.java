package origins.huntxp;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import java.util.concurrent.*;
import com.google.gson.Gson;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Detached cross-language mailbox/signature test. No authenticated native actor. */
public final class CorrectedTalentTransportTest{
 static void need(boolean v){if(!v)throw new AssertionError("talent signed transport");}
 static SecretKeySpec key(char c){byte[] a=new byte[32];Arrays.fill(a,(byte)c);return new SecretKeySpec(a,"HmacSHA256");}
 public static void main(String[] args)throws Exception{
  need(CorrectedNineTalentCombatProof.fresh(1L<<34,(1L<<34)+20));need(!CorrectedNineTalentCombatProof.fresh(1L<<34,(1L<<34)+21));need(!CorrectedNineTalentCombatProof.fresh(100,99));
  need(CorrectedTalentCommandInput.match("originstalents choose 10 2 9")&&!CorrectedTalentCommandInput.match("execute as @a run originstalents choose 2 1 0")&&!CorrectedTalentCommandInput.match("originstalents choose 11 2 0")&&!CorrectedTalentCommandInput.match("originstalents choose 2 0 0"));
  if(args.length==1){
   Path path=Path.of(args[0]);var sc=new Gson().fromJson(Files.readString(path.resolve("scope.json")),CorrectedNativeOwnerFence.Scope.class);
   Path folder=Files.createTempDirectory(path,"mailbox-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------")));Path world=Files.createDirectory(path.resolve("world-"+UUID.randomUUID()));Path file=Files.copy(path.resolve("frame"),folder.resolve("latest.talent-frame"));Files.setPosixFilePermissions(file,PosixFilePermissions.fromString("rw-------"));
   Thread nativeThread=Thread.currentThread();var exe=Executors.newSingleThreadExecutor();CorrectedTalentTransport t=null;
   try{
    t=exe.submit(()->new CorrectedTalentTransport(folder,world,sc,new UUID(0,10),nativeThread,key('I'),key('F'),key('Z'),key('V'))).get(2,TimeUnit.SECONDS);
    for(int i=0;i<20&&!t.ready();i++)Thread.sleep(25);
    need(t.ready()&&t.prepared(sc)&&t.permits().isEmpty());var c=t.current(new UUID(0,3));need(c!=null&&c.claim().talentRevision()==0&&c.claim().observed()==(1L<<34)&&"none".equals(c.claim().markerSha()));
    need(t.current(new UUID(0,99))==null&&t.earned(new UUID(0,99))==null&&Arrays.equals(t.earned(new UUID(0,3)),Files.readAllBytes(path.resolve("earned.json"))));need(t.profile(new byte[]{'{' , '}'},new byte[32],"none"));
    Path written=null;for(int i=0;i<60&&written==null;i++){try(var ls=Files.list(folder)){written=ls.filter(p->p.getFileName().toString().endsWith(".talent-in")).findFirst().orElse(null);}if(written==null)Thread.sleep(20);}
    need(written!=null);Files.copy(written,path.resolve("java-event"),StandardCopyOption.REPLACE_EXISTING);
   }finally{if(t!=null)t.close();exe.shutdownNow();}
  }
  System.out.println("PASS corrected talent V2 freshness, direct exact commands and "+(args.length==1?"Python-to-Java verified frame + Java signed file":"detached predicates")+"; no native client");
 }
}
