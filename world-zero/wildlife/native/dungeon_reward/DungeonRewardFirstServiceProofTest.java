package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import origins.nativeproof.FiftyOriginMarker;
final class DungeonRewardFirstServiceProofTest{
 static UUID u(int i){return new UUID(0,i);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(class_2960.method_60654(FiftyHuntXpNativeSave.ID),b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
  var paid=new FiftyOriginMarker(u(1),u(9),u(2),u(3),FiftyHuntXpPersistentProfile.GEOMETRY,FiftyHuntXpPersistentProfile.POLICY,FiftyHuntXpPersistentProfile.STAGE,FiftyHuntXpPersistentProfile.PACKSET,"PAID",1,2,3,3,2,List.of(0,0,0,0),5,100,"a".repeat(64),"b".repeat(64));
  assert paid.valid();
  var origin=(class_2487)FiftyOriginMarker.CODEC.encodeStart(reg.method_57093(class_2509.field_11560),paid).getOrThrow();
  assert paid.equals(FiftyOriginMarker.CODEC.parse(reg.method_57093(class_2509.field_11560),origin).getOrThrow());
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(1));root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());var attachments=new class_2487();attachments.method_10566(FiftyOriginMarker.ID,origin);root.method_10566("fabric:attachments",attachments);
  var folder=Files.createTempDirectory("origins-reward-paid-");var directory=Files.createDirectory(folder.resolve("playerdata")).toRealPath();var file=directory.resolve(u(1)+".dat");
  try{
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(root,out);}
   var firstFileSha=DungeonRewardCommitWire.sha(Files.readAllBytes(file));
   var first=new FiftyHuntXpNativeSave.FirstService(u(1),u(2),u(9),u(3),1,2,2,List.of(0,0,0,0),paid.digest(),firstFileSha,5,origin);
   var earned=FiftyHuntXpNativeTest.mark(1,4,3,1,"DUNGEON_REWARD","dungeon/moraine",1,1,FiftyHuntXpPersistentProfile.STAGE);
   assert first.exact(earned);assert !FiftyHuntXpNativeSave.next(null,earned);
   var sealed=FiftyHuntXpNativeSave.fixtureRoot(root,earned,type,reg);assert origin.equals(sealed.method_10562("fabric:attachments").method_10580(FiftyOriginMarker.ID));
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
   var after=FiftyHuntXpNativeSave.readback(directory,earned,root,type,reg,origin);assert after!=null&&after.exactOrigin(first);
   var raw=DungeonRewardCommitWire.canonical(DungeonRewardCommitWire.firstMarker(first,earned));var key=new byte[32];Arrays.fill(key,(byte)88);
   var signed=DungeonRewardCommitWire.savedFirstService(first,after,raw,u(25),102,key);assert signed!=null;
   assert DungeonRewardCommitWire.savedFirstService(first,FiftyHuntXpNativeSave.readback(directory,earned,root,type,reg),raw,u(25),102,key)==null;
   var changed=sealed.method_10553();changed.method_10562("fabric:attachments").method_10562(FiftyOriginMarker.ID).method_10569("forged",1);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(changed,out);}
   assert FiftyHuntXpNativeSave.readback(directory,earned,root,type,reg,origin)==null;
   assert DungeonRewardFirstServiceProof.current(null,null,null,null)==null;
   if(args.length==1){var d=Path.of(args[0]);Files.createDirectories(d);Files.write(d.resolve("marker.json"),raw);Files.write(d.resolve("receipt.json"),signed.raw());Files.writeString(d.resolve("receipt.hmac"),signed.mac());}
   System.out.println("Exact detached PAID origin codec preserved beside sole earned profile reward v1; source-only migration, no login/save");
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(directory);Files.deleteIfExists(folder);}
 }
}
