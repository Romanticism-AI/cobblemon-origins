package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.*;
final class SelectedScopeMigrationTest{
 static UUID u(int i){return new UUID(0,i);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(class_2960.method_60654(FiftyHuntXpNativeSave.ID),b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
  var old=FiftyHuntXpNativeTest.m(1,4,3,0,"EARNED");
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(1));root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());
  var folder=Files.createTempDirectory("origins-selected-migration-");var directory=Files.createDirectory(folder.resolve("playerdata")).toRealPath();var file=directory.resolve(u(1)+".dat");
  try{
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(FiftyHuntXpNativeSave.fixtureRoot(root,old,type,reg),out);}
   var previous=FiftyHuntXpNativeSave.readback(directory,old,root,type,reg);assert previous!=null;
   var prior=DungeonRewardCommitWire.scope(old);var next=new TreeMap<String,Object>(prior);next.put("deployment",DungeonRewardCommitWire.hex(u(22)));next.put("world",DungeonRewardCommitWire.hex(u(23)));next.put("archive","a".repeat(64));next.put("stage","b".repeat(64));next.put("packset",FiftyHuntXpPersistentProfile.SELECTED_PACKSET);next.put("geometryBasis",FiftyHuntXpPersistentProfile.GEOMETRY);next.put("pairSelection",FiftyHuntXpPersistentProfile.SELECTED_PAIR);next.put("soloSelection",FiftyHuntXpPersistentProfile.SELECTED_SOLO);
   var v=new TreeMap<String,Object>();v.put("prior",prior);v.put("next",next);v.put("actor",DungeonRewardCommitWire.hex(u(1)));v.put("session",DungeonRewardCommitWire.hex(u(3)));v.put("nonce",DungeonRewardCommitWire.hex(u(25)));v.put("oldProfileSha",DungeonRewardCommitWire.profileSha(old));v.put("oldFileSha",previous.playerFileSha());v.put("selectedMilestoneSha","c".repeat(64));v.put("milestones",0);v.put("issued",100);v.put("expires",180);
   byte[] key=new byte[32];Arrays.fill(key,(byte)77);
   var wire=DungeonRewardCommitWire.signed(SelectedScopeMigration.DOMAIN,v,key);var permit=SelectedScopeMigration.verify(wire.raw(),wire.mac(),key,100);assert permit!=null&&SelectedScopeMigration.verify(wire.raw(),wire.mac(),key,180)==null;
   var after=new FiftyHuntXpPersistentProfile(u(1),u(23),u(22),u(3),permit.permitSha(),DungeonRewardCommitWire.profileSha(old),"migration/selected-scope",1,"a".repeat(64),"b".repeat(64),FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,old.realm(),old.role(),old.xp(),old.level(),old.points(),old.talents(),0,old.revision()+1,old.xp(),old.level(),old.points(),"SCOPE_MIGRATION");
   assert after.valid()&&SelectedScopeMigration.exact(previous,after,permit,101)&&!FiftyHuntXpNativeSave.next(old,after);
   var savedRoot=FiftyHuntXpNativeSave.fixtureRoot(root,after,type,reg);assert savedRoot.method_10562("fabric:attachments").method_10541().size()==1;
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(savedRoot,out);}
   var saved=FiftyHuntXpNativeSave.readback(directory,after,root,type,reg);assert saved!=null&&FiftyHuntXpNativeSave.readback(directory,old,root,type,reg)==null;
   byte[] receiptKey=new byte[32];Arrays.fill(receiptKey,(byte)88);var receipt=SelectedScopeMigration.savedReceipt(previous,saved,permit,102,receiptKey);assert receipt!=null;
   assert SelectedScopeMigration.savedReceipt(previous,saved,permit,180,receiptKey)==null;
   if(args.length==1){var p=Path.of(args[0]);Files.createDirectories(p);Files.write(p.resolve("permit.json"),wire.raw());Files.writeString(p.resolve("permit.hmac"),wire.mac());Files.write(p.resolve("receipt.json"),receipt.raw());Files.writeString(p.resolve("receipt.hmac"),receipt.mac());}
   System.out.println("Exact detached historical→corrected scope migration same sole earned attachment, native readback and independent permit/receipt; no actual migration");
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(directory);Files.deleteIfExists(folder);}
 }
}
