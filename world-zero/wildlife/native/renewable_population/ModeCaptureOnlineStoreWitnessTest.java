package origins.nativeproof;
import java.io.ByteArrayOutputStream;
import java.nio.file.Files;
import java.util.UUID;
import java.util.Arrays;
import net.minecraft.class_2487;
import net.minecraft.class_2507;
/** Native-shaped detached NBT only, no world/actor/adapter instantiated. */
public final class ModeCaptureOnlineStoreWitnessTest {
 private static UUID u(int x){return new UUID(0,x);}
 private static String d(char x){return String.valueOf(x).repeat(64);}
 private static void check(boolean b){if(!b)throw new AssertionError();}
 public static void main(String[] a)throws Exception {
  var scope=new FiftyRegionalAdmission.Scope(u(1),u(2),FiftyStage33Roster.ARCHIVE,FiftyStage33Roster.POLICY,FiftyStage33Roster.STAGE,FiftyStage33Roster.PACKSET);
  var seat=new ModeCaptureNativeObserver.Seat(scope,"split-ice-wash/bed-01",1,u(3),u(4),u(5),u(6),u(7),d('a'),d('b'),"cobblemon:poke_ball",d('c'));
  var site=FiftyStage33Roster.exact(seat.slot());var party=new class_2487();party.method_10569("SlotCount",6);
  var mon=new class_2487();mon.method_25927("UUID",seat.pokemon());mon.method_10582("Species",site.species());mon.method_10582("FormId","normal");mon.method_10569("Level",site.level());mon.method_10582("CaughtBall","cobblemon:poke_ball");mon.method_10582("PokemonOriginalTrainerType","PLAYER");mon.method_10582("PokemonOriginalTrainer",seat.actor().toString());party.method_10566("Slot0",mon);
  check("PRESENT".equals(ModeCaptureOnlineStoreWitness.presence(party,"PARTY",seat,"PARTY")));
  check(ModeCaptureOnlineStoreWitness.presence(party,"PARTY",seat,"PC")==null);
  var pc=new class_2487();pc.method_10575("BoxCount",(short)1);pc.method_10566("BackupStore",new class_2487());pc.method_10566("Box0",new class_2487());
  check("ABSENT".equals(ModeCaptureOnlineStoreWitness.presence(pc,"PC",seat,"PARTY")));
  pc.method_10562("BackupStore").method_10566("Slot0",mon);check(ModeCaptureOnlineStoreWitness.presence(pc,"PC",seat,"PARTY")==null);
  var path=Files.createTempFile("origins-online-store-", ".dat");try{
   class_2507.method_30614(party,path);var out=new ByteArrayOutputStream();class_2507.method_10634(party,out);
   check(Arrays.equals(Files.readAllBytes(path),out.toByteArray()));
  }finally{Files.deleteIfExists(path);}
  System.out.println("PASS actual released vanilla file NBT bytes equal detached output; exact party presence/PC absence/backup rejection (offline only)");
 }
}
