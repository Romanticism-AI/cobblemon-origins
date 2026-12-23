package origins.fishing;

import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import java.nio.ByteBuffer;
import java.nio.channels.FileChannel;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.*;
import net.minecraft.*;

/** Actual terminal + explicit native entity flush + immutable same-file
 * absence readback. Exact single lower-meltwater chunk only. An entity
 * moving outside this reviewed chunk is held, never inferred retired.
 */
final class CorrectedFishingTerminalProof{
 static final String TERMINAL="origins/corrected-woodland-fishing-terminal-absence/1";
 private static final int CX=-81,CZ=-28;
 interface Host{
  boolean exactPaidOccupiedGeneration(class_3218 w,CorrectedFishingNativeProof.SpawnToken spawn,CorrectedFishingNativeProof.SavedToken saved,long generation);
  boolean exactActualNativeTerminal(class_3218 w,PokemonEntity e,long generation,String reason);
  Path exactEntityDirectory(class_3218 w);
  boolean stillFrozen(Ticket t);
 }
 static final class Observation{
  private final CorrectedFishingNativeProof.SpawnToken spawn;
  private final CorrectedFishingNativeProof.SavedToken saved;private final long generation,observed;private final String reason;
  private Observation(CorrectedFishingNativeProof.SpawnToken s,CorrectedFishingNativeProof.SavedToken v,long g,long t,String reason){spawn=s;saved=v;generation=g;observed=t;this.reason=reason;}
 }
 private static String reason(PokemonEntity e){
  var removal=e.method_35049();
  if(removal==class_1297.class_5529.field_26998)return "KILLED";
  if(removal==class_1297.class_5529.field_26999)return "DISCARDED";
  return null;
 }
 private static boolean actual(Host host,Observation o){
  var e=o.spawn.entity();var w=o.spawn.ready().world();var p=e.getPokemon();
  return w.method_8503().method_18854()&&w.method_8503().method_30002()==w&&e.method_37908()==w&&e.method_31481()&&o.reason.equals(reason(e))&&w.method_14190(o.spawn.entityId())==null&&o.spawn.entityId().equals(e.method_5667())&&p!=null&&o.spawn.pokemonId().equals(p.getUuid())&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getSpecies()!=null&&"cobblemon:psyduck".equals(p.getSpecies().getResourceIdentifier().toString())&&e.getForm()==p.getSpecies().getStandardForm()&&p.getLevel()==3&&e.isUncatchable()&&Math.floorDiv((int)Math.floor(e.method_23317()),16)==CX&&Math.floorDiv((int)Math.floor(e.method_23321()),16)==CZ&&w.method_14178().method_21730(CX,CZ)!=null&&host.exactPaidOccupiedGeneration(w,o.spawn,o.saved,o.generation)&&host.exactActualNativeTerminal(w,e,o.generation,o.reason);
 }
 static Observation observe(Host host,CorrectedFishingNativeProof.SpawnToken spawn,CorrectedFishingNativeProof.SavedToken saved,long generation){
  if(host==null||spawn==null||saved==null||saved.spawn()!=spawn||generation<1)return null;
  try{
   var w=spawn.ready().world();var e=spawn.entity();var reason=reason(e);long tick=w.method_8510();
   if(reason==null||tick<saved.flushTick()||tick>Long.MAX_VALUE-680)return null;
   var o=new Observation(spawn,saved,generation,tick,reason);return actual(host,o)?o:null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 static final class Ticket{
  private final Observation observation;private final Path directory;private final long tick;private final Thread nativeThread;
  private Ticket(Observation o,Path dir,long t){observation=o;directory=dir;tick=t;nativeThread=Thread.currentThread();}
 }
 static Ticket flushExact(Host host,Observation o){
  if(host==null||o==null)return null;var w=o.spawn.ready().world();
  try{
   long tick=w.method_8510();if(tick<o.observed||tick>o.observed+80||!actual(host,o))return null;var d=host.exactEntityDirectory(w);
   if(d==null||!d.isAbsolute()||!d.equals(d.normalize())||!"entities".equals(d.getFileName().toString()))return null;
   var t=new Ticket(o,d,tick);if(!host.stillFrozen(t))return null;
   w.method_14176(null,true,false);
   return w.method_8510()==tick&&actual(host,o)&&host.stillFrozen(t)?t:null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 static final class Receipt{
  private final Ticket t;private final String file;
  private Receipt(Ticket t,String f){this.t=t;file=f;}
  byte[] canonical(){
   var o=t.observation;return CorrectedFishingPhysicalWire.terminal(o.spawn.ready().seat(),o.generation,o.spawn.entityId(),o.spawn.pokemonId(),o.spawn.proofSha(),o.saved.proofSha(),o.observed,t.tick,file,o.reason);
  }
  byte[] seal(byte[] key)throws Exception{return CorrectedFishingNativeProof.sign(TERMINAL,canonical(),key);}
 }
 static Receipt readback(Ticket t,Host host)throws Exception{
  if(t==null||host==null||Thread.currentThread()==t.nativeThread||!host.stillFrozen(t))return null;
  Path dir=t.directory;if(!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
  Path f=dir.resolve("r.-3.-1.mca");if(!Files.isRegularFile(f,LinkOption.NOFOLLOW_LINKS)||!f.toRealPath().equals(f)||!Integer.valueOf(1).equals(Files.getAttribute(f,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
  var a=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(a.fileKey()==null||a.size()<8192||a.size()>64L*1024*1024)return null;byte[] bytes;
  try(var c=FileChannel.open(f,StandardOpenOption.READ,StandardOpenOption.WRITE,LinkOption.NOFOLLOW_LINKS)){c.force(true);var b=ByteBuffer.allocate((int)a.size());while(b.hasRemaining())if(c.read(b)<0)return null;if(c.size()!=a.size())return null;bytes=b.array();}
  try(var d=FileChannel.open(dir,StandardOpenOption.READ)){d.force(true);}var b=Files.readAttributes(f,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
  if(!a.fileKey().equals(b.fileKey())||a.size()!=b.size()||!a.lastModifiedTime().equals(b.lastModifiedTime())||!Arrays.equals(bytes,Files.readAllBytes(f))||!host.stillFrozen(t))return null;
  var s=t.observation.spawn;
  return readImmutableAbsent(bytes,f.getFileName(),s.entityId(),s.pokemonId())&&host.stillFrozen(t)?new Receipt(t,CorrectedFishingNativeProof.sha(bytes)):null;
 }
 /** Strict actual copy readback. Unlike nullable presence parser, a malformed
  * native record does not count as absence. A zero chunk location is accepted
  * only after the caller's actual explicit native flush and retained freeze.
  */
 static boolean readImmutableAbsent(byte[] bytes,Path name,UUID entity,UUID pokemon)throws Exception{
  if(bytes==null||bytes.length<8192||bytes.length%4096!=0||name==null||!"r.-3.-1.mca".equals(name.toString())||!CorrectedFishingNativeProof.uuid(entity)||!CorrectedFishingNativeProof.uuid(pokemon)||entity.equals(pokemon))return false;
  int index=Math.floorMod(CX,32)+32*Math.floorMod(CZ,32),loc=ByteBuffer.wrap(bytes).getInt(index*4);long offset=4096L*(loc>>>8);
  if(loc!=0&&(offset<8192||offset+5>bytes.length||(bytes[(int)offset+4]&128)!=0))return false;
  var temp=Files.createTempDirectory("origins-corrected-fishing-terminal-copy-");Path copy=temp.resolve(name);
  try{
   Files.write(copy,bytes,StandardOpenOption.CREATE_NEW,StandardOpenOption.WRITE);
   try(var region=new class_2861(new class_9240("origins-corrected-fishing-terminal-copy",class_1937.field_25179,"entities"),copy,temp,false)){
    var pos=new class_1923(CX,CZ);if(!region.method_21879(pos))return loc==0;if(loc==0)return false;
    try(var in=region.method_21873(pos)){
     if(in==null)return false;var root=class_2507.method_10625(in,class_2505.method_53899(8*1024*1024));
     if(root.method_10550("DataVersion")!=3955||!root.method_10573("Position",11)||!Arrays.equals(root.method_10561("Position"),new int[]{CX,CZ})||!(root.method_10580("Entities") instanceof class_2499 list)||list.size()>4096)return false;
     var seen=new HashSet<UUID>();
     for(var n:list){if(!(n instanceof class_2487 e)||!e.method_25928("UUID")||!seen.add(e.method_25926("UUID"))||entity.equals(e.method_25926("UUID"))||pokemon.equals(e.method_25926("UUID")))return false;
      if("cobblemon:pokemon".equals(e.method_10558("id"))){if(!e.method_10573("Pokemon",10))return false;var p=e.method_10562("Pokemon");if(!p.method_25928("UUID")||!seen.add(p.method_25926("UUID"))||pokemon.equals(p.method_25926("UUID"))||entity.equals(p.method_25926("UUID")))return false;}
     }
     return true;
    }
   }
  }catch(RuntimeException|LinkageError refused){return false;}
  finally{Files.deleteIfExists(copy);Files.deleteIfExists(temp);}
 }
}
