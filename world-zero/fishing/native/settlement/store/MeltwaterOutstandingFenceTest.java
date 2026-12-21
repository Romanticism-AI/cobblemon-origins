package origins.fishing;
import java.io.IOException;
import java.nio.file.*;
import java.nio.file.attribute.PosixFilePermissions;
import java.util.UUID;
final class MeltwaterOutstandingFenceTest{
 static void need(boolean b){if(!b)throw new AssertionError("outstanding fence");}
 public static void main(String[] a)throws Exception{
  Path root=Files.createTempDirectory("meltwater-outstanding-",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rwx------"))),p=root.resolve("fence");
  UUID dep=new UUID(0,1),first=new UUID(0,2),specimen=new UUID(0,3),second=new UUID(0,4),third=new UUID(0,5),zero=new UUID(0,0);
  UUID world=new UUID(0,9);String geometry="8946297f5d1d348ba708e866f9e6314e3ad6fc128cba5726bc8bdd486bbee994";
  try{
   MeltwaterOutstandingFence.provision(p,dep,world,geometry,true);
   try(var f=MeltwaterOutstandingFence.open(p,dep,second,geometry,true)){throw new AssertionError("cross-world admitted "+f.view());}catch(IOException expected){}
   try(var f=MeltwaterOutstandingFence.open(p,dep,world,"0".repeat(64),true)){throw new AssertionError("cross-map admitted "+f.view());}catch(IOException expected){}
   try(var f=MeltwaterOutstandingFence.open(p,dep,world,geometry,true)){need(f.reserve(first,100));need(f.view().permits(first,100)&&f.currentReservation(first));need(!f.reserve(second,900));need(f.spawned(first,specimen,102));need(!f.terminal(first,zero,900,true));}
   try(var f=MeltwaterOutstandingFence.open(p,dep,world,geometry,true)){need(f.view().phase()==MeltwaterOutstandingFence.Phase.SPAWNED);need(!f.reserve(second,2000));need(!f.terminal(first,specimen,2000,false));need(f.terminal(first,specimen,2000,true));need(f.reserve(second,2000));}
   try(var f=MeltwaterOutstandingFence.open(p,dep,world,geometry,true)){need(f.view().phase()==MeltwaterOutstandingFence.Phase.RESERVED&&!f.currentReservation(second));need(!f.reserve(third,3000));need(f.terminal(second,zero,2001,true));need(!f.reserve(third,2599));need(!f.reserve(first,2600));need(f.reserve(third,2600));}
   Path swapped=root.resolve("swapped");try(var f=MeltwaterOutstandingFence.open(p,dep,world,geometry,true)){Files.move(p,swapped);Files.copy(swapped,p);try{f.terminal(third,zero,2601,true);throw new AssertionError("replaced inode admitted");}catch(IOException expected){need(f.view()==null);}}finally{Files.deleteIfExists(p);Files.move(swapped,p);}
   Files.write(p,new byte[]{1},StandardOpenOption.APPEND);try(var f=MeltwaterOutstandingFence.open(p,dep,world,geometry,true)){throw new AssertionError("partial row admitted "+f.view());}catch(IOException expected){}
  }finally{Files.deleteIfExists(p);Files.deleteIfExists(root);}
  System.out.println("PASS: restart preserves outstanding exact entity/unknown attempt, terminal identity, cooldown, replay and partial journal refusal");
 }
}
