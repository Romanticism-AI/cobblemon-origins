package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import net.minecraft.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import origins.nativeproof.FiftyOriginMarker;
import origins.nativeproof.CorrectedOriginMarker;
import origins.nativeproof.CorrectedOriginScope;
import origins.nativeproof.Woodland43NativeRoster;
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
   // A distinct corrected scope cannot reuse ordinary first-service authority.
   var selected=new FiftyHuntXpPersistentProfile(u(1),u(23),u(22),u(3),earned.claim(),earned.terminal(),earned.slot(),1,"a".repeat(64),"b".repeat(64),FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,1,2,4,3,2,List.of(0,0,0,0),1,1,3,3,2,"DUNGEON_REWARD");
   // Exact same-stage selected save can never silently repin geometry archive.
   var sameArchive=new FiftyHuntXpPersistentProfile(u(1),u(23),u(22),u(3),"e".repeat(64),"d".repeat(64),"frostpine-hollow/bed-01",1,"a".repeat(64),"b".repeat(64),FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,1,2,5,3,2,List.of(0,0,0,0),1,2,4,3,2,"EARNED");
   var wrongArchive=new FiftyHuntXpPersistentProfile(u(1),u(23),u(22),u(3),"e".repeat(64),"d".repeat(64),"frostpine-hollow/bed-01",1,"c".repeat(64),"b".repeat(64),FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,1,2,5,3,2,List.of(0,0,0,0),1,2,4,3,2,"EARNED");
   assert sameArchive.valid()&&wrongArchive.valid()&&FiftyHuntXpNativeSave.next(selected,sameArchive)&&!FiftyHuntXpNativeSave.next(selected,wrongArchive);
   var target=DungeonRewardCommitWire.scope(selected);var v=new TreeMap<String,Object>();v.put("prior",DungeonRewardCommitWire.scope(earned));v.put("next",target);v.put("actor",DungeonRewardCommitWire.hex(u(1)));v.put("session",DungeonRewardCommitWire.hex(u(3)));v.put("nonce",DungeonRewardCommitWire.hex(u(24)));v.put("oldProfileSha",paid.digest());v.put("oldFileSha",firstFileSha);v.put("selectedMilestoneSha","c".repeat(64));v.put("milestones",1);v.put("issued",100);v.put("expires",180);
   var permitKey=new byte[32];Arrays.fill(permitKey,(byte)77);var bridge=DungeonRewardCommitWire.signed(SelectedScopeMigration.FIRST,v,permitKey);
   var permit=SelectedScopeMigration.verifyFirstService(bridge.raw(),bridge.mac(),permitKey,101);assert permit!=null&&SelectedScopeMigration.verify(bridge.raw(),bridge.mac(),permitKey,101)==null&&SelectedScopeMigration.verifyFirstService(bridge.raw(),bridge.mac(),permitKey,180)==null;
   var scoped=new FiftyHuntXpNativeSave.FirstService(u(1),u(23),u(22),u(3),1,2,2,List.of(0,0,0,0),paid.digest(),firstFileSha,5,origin,target,permit.permitSha(),100,180);
   assert scoped.exact(selected)&&!first.exact(selected)&&!scoped.exact(earned)&&scoped.validAt(101)&&!scoped.validAt(180);
   var selectedRoot=FiftyHuntXpNativeSave.fixtureRoot(root,selected,type,reg);assert origin.equals(selectedRoot.method_10562("fabric:attachments").method_10580(FiftyOriginMarker.ID));
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(selectedRoot,out);}
   var selectedSaved=FiftyHuntXpNativeSave.readback(directory,selected,root,type,reg,origin);assert selectedSaved!=null&&selectedSaved.exactOrigin(scoped);
   var selectedWire=DungeonRewardCommitWire.firstMarker(scoped,selected);assert selectedWire.get("originBridgeSha").equals(permit.permitSha());var selectedRaw=DungeonRewardCommitWire.canonical(selectedWire);
   var selectedReceipt=DungeonRewardCommitWire.savedFirstService(scoped,selectedSaved,selectedRaw,u(25),102,key);assert selectedReceipt!=null&&DungeonRewardCommitWire.savedFirstService(scoped,selectedSaved,selectedRaw,u(25),180,key)==null;
   assert DungeonRewardFirstServiceProof.currentSelected(null,null,null,null,null,null,null,null)==null;
   // Actual corrected fresh marker codec, distinct selected Woodland scope.
   // Detached fixture tests file retention and alias refusal, not authenticated live proof.
   var freshScope=new CorrectedOriginScope(u(22),u(23),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,FiftyHuntXpPersistentProfile.SELECTED_PACKSET,FiftyHuntXpPersistentProfile.POLICY,FiftyHuntXpPersistentProfile.GEOMETRY,FiftyHuntXpPersistentProfile.SELECTED_PAIR,FiftyHuntXpPersistentProfile.SELECTED_SOLO);
   assert freshScope.exact();
   var freshOrigin=new CorrectedOriginMarker(u(1),u(3),freshScope,"PAID",1,2,3,3,2,List.of(0,0,0,0),5,100,"a".repeat(64),"b".repeat(64));
   assert freshOrigin.valid();
   var freshWitness=(class_2487)CorrectedOriginMarker.CODEC.encodeStart(reg.method_57093(class_2509.field_11560),freshOrigin).getOrThrow();
   assert freshOrigin.equals(CorrectedOriginMarker.CODEC.parse(reg.method_57093(class_2509.field_11560),freshWitness).getOrThrow());
   var freshRoot=root.method_10553();freshRoot.method_10562("fabric:attachments").method_10551(FiftyOriginMarker.ID);freshRoot.method_10562("fabric:attachments").method_10566(FiftyHuntXpNativeSave.CORRECTED_ORIGIN,freshWitness);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(freshRoot,out);}
   var freshFileSha=DungeonRewardCommitWire.sha(Files.readAllBytes(file));
   var freshEarned=new FiftyHuntXpPersistentProfile(u(1),u(23),u(22),u(3),earned.claim(),earned.terminal(),earned.slot(),1,freshScope.archive(),freshScope.stage(),freshScope.packset(),freshScope.policy(),1,2,4,3,2,List.of(0,0,0,0),1,1,3,3,2,"DUNGEON_REWARD");
   var freshTarget=DungeonRewardCommitWire.scope(freshEarned);
   var fresh=new FiftyHuntXpNativeSave.FirstService(u(1),u(23),u(22),u(3),1,2,2,List.of(0,0,0,0),freshOrigin.digest(),freshFileSha,5,freshWitness,freshTarget,null,100,141,"f".repeat(64),FiftyHuntXpNativeSave.CORRECTED_ORIGIN);
   assert fresh.exact(freshEarned)&&!fresh.exact(selected)&&!fresh.exact(earned)&&fresh.validAt(101)&&!fresh.validAt(141);
   var finalFresh=FiftyHuntXpNativeSave.fixtureRoot(freshRoot,freshEarned,type,reg);try(var out=Files.newOutputStream(file)){class_2507.method_10634(finalFresh,out);}
   var readFresh=FiftyHuntXpNativeSave.readback(directory,freshEarned,freshRoot,type,reg,freshWitness,FiftyHuntXpNativeSave.CORRECTED_ORIGIN);assert readFresh!=null&&readFresh.exactOrigin(fresh)&&!readFresh.exactOrigin(scoped);
   var fm=DungeonRewardCommitWire.firstMarker(fresh,freshEarned);assert fm.get("originFreshSha").equals("f".repeat(64))&&!fm.containsKey("originBridgeSha");
   assert DungeonRewardCommitWire.savedFirstService(fresh,readFresh,DungeonRewardCommitWire.canonical(fm),u(25),102,key)!=null;
   var alias=finalFresh.method_10553();alias.method_10562("fabric:attachments").method_10566(FiftyOriginMarker.ID,origin);
   try(var out=Files.newOutputStream(file)){class_2507.method_10634(alias,out);}
   assert FiftyHuntXpNativeSave.readback(directory,freshEarned,freshRoot,type,reg,freshWitness,FiftyHuntXpNativeSave.CORRECTED_ORIGIN)==null;
   assert DungeonRewardFirstServiceProof.currentFresh(null,null,null,null)==null;
   assert DungeonRewardFirstServiceProof.freshProfile(null,null,null,null,null,null,null)==null;
   if(args.length==1){var d=Path.of(args[0]);Files.createDirectories(d);Files.write(d.resolve("marker.json"),raw);Files.write(d.resolve("receipt.json"),signed.raw());Files.writeString(d.resolve("receipt.hmac"),signed.mac());}
   System.out.println("Exact detached PAID origin codec preserved beside sole earned profile reward v1; distinct corrected first-service bridge, source-only migration, no login/save");
  }finally{Files.deleteIfExists(file);Files.deleteIfExists(directory);Files.deleteIfExists(folder);}
 }
}
