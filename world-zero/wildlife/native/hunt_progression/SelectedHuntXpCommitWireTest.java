package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.minecraft.*;
final class SelectedHuntXpCommitWireTest{
 static UUID u(int i){return new UUID(0,i);}
 static FiftyHuntXpPersistentProfile m(int rev,int xp,int prev,int pts,int oldPts,long gen,String claim,String terminal,String archive){
  return new FiftyHuntXpPersistentProfile(u(1),u(2),u(9),u(3),claim,terminal,"frostpine-hollow/bed-01",gen,archive,SelectedHuntXpCommitWire.STAGE,FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,1,2,xp,HuntXpPersistentProfile.level(xp),pts,List.of(0,0,0,0),1,rev,prev,HuntXpPersistentProfile.level(prev),oldPts,"EARNED");
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(class_2960.method_60654(FiftyHuntXpNativeSave.ID),b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
  var before=m(2,5,4,2,2,1,"1".repeat(64),"2".repeat(64),SelectedHuntXpCommitWire.ARCHIVE);var terminal="3".repeat(64);
  var claim=DungeonRewardCommitWire.sha(DungeonRewardCommitWire.canonical(List.of(SelectedHuntXpCommitWire.POLICY,DungeonRewardCommitWire.scope(before),terminal)));
  var after=m(3,6,5,3,2,2,claim,terminal,SelectedHuntXpCommitWire.ARCHIVE);
  assert before.valid()&&after.valid()&&FiftyHuntXpNativeSave.next(before,after);
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(1));root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());
  var folder=Files.createTempDirectory("origins-selected-hunt-xp-");var directory=Files.createDirectory(folder.resolve("playerdata")).toRealPath();var file=directory.resolve(u(1)+".dat");
  try{
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(FiftyHuntXpNativeSave.fixtureRoot(root,before,type,reg),out);}
   var prev=FiftyHuntXpNativeSave.readback(directory,before,root,type,reg);assert prev!=null;
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(FiftyHuntXpNativeSave.fixtureRoot(root,after,type,reg),out);}
   var saved=FiftyHuntXpNativeSave.readback(directory,after,root,type,reg);assert saved!=null&&FiftyHuntXpNativeSave.readback(directory,before,root,type,reg)==null;
   var marker=SelectedHuntXpCommitWire.marker(before,after,prev.playerFileSha());assert marker!=null&&marker.get("xp").equals(6)&&marker.get("level").equals(4)&&marker.get("points").equals(3);
   var raw=DungeonRewardCommitWire.canonical(marker);var body=SelectedHuntXpCommitWire.savedBody(prev,saved,raw,u(21),102);assert body!=null;
   assert SelectedHuntXpCommitWire.savedBody(prev,saved,new byte[]{1},u(21),102)==null;
   assert SelectedHuntXpCommitWire.savedBody(prev,saved,raw,u(1),102)==null;
   assert SelectedHuntXpCommitWire.marker(before,m(3,6,5,3,2,2,"a".repeat(64),terminal,SelectedHuntXpCommitWire.ARCHIVE),prev.playerFileSha())==null;
   assert SelectedHuntXpCommitWire.marker(before,m(3,6,5,3,2,2,claim,terminal,"a".repeat(64)),prev.playerFileSha())==null;
   byte[] key=new byte[32];Arrays.fill(key,(byte)71);
   assert SelectedHuntXpCommitWire.saved(prev,saved,null,raw,u(21),102,key)==null;
   var wire=DungeonRewardCommitWire.signed(SelectedHuntXpCommitWire.SAVED,body,key);assert wire!=null; // detached test HMAC only, no actual mirror or success claim
   boolean rejected=false;try{FiftyHuntXpCommitWire.payload(after,"a".repeat(64));}catch(IllegalArgumentException denied){rejected=true;}assert rejected;
   if(args.length==1){var out=Path.of(args[0]);Files.createDirectories(out);Files.write(out.resolve("marker.json"),raw);Files.write(out.resolve("detached-receipt.json"),wire.raw());Files.writeString(out.resolve("detached-receipt.hmac"),wire.mac());}
   System.out.println("Selected Woodland native sole XP attachment exact L3→L4, archive and claim conservation, detached file+HMAC fixture; live mirror absent and signer denied");
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(directory);Files.deleteIfExists(folder);}
 }
}
