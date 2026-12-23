package origins.equipment;

import java.util.*;
import java.io.ByteArrayInputStream;
import java.nio.file.*;
import java.nio.file.attribute.BasicFileAttributes;
import java.security.MessageDigest;
import java.nio.charset.StandardCharsets;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Read-only corrected title custody reconciliation from actual primary file. No recovery mint,
 * death disposition, writer or slot migration. Full native location and title genesis are verified. */
final class CorrectedGearReconnectProjection{
 static final String DOMAIN="origins/corrected-woodland-gear-reconnect/1";
 record Title(UUID serial,long epoch,String fingerprint,String receipt){
  Map<String,Object> fields(){return Map.of("serial",serial.toString(),"epoch",epoch,"fingerprint",fingerprint,"receipt",receipt);}
 }
 record Binding(String slot,int physical,UUID serial,long epoch,String fingerprint,String titleReceipt,String equipReceipt){
  Map<String,Object> fields(){return Map.of("slot",slot,"physical",physical,"serial",serial.toString(),"epoch",epoch,"fingerprint",fingerprint,"titleReceipt",titleReceipt,"equipReceipt",equipReceipt);}
 }
 record Envelope(UUID owner,UUID session,UUID world,UUID deployment,String stage,String geometry,String packset,String runtime,long revision,long observed,String nativeFileSha,String inventoryDigest,String lastGearPlanSha,List<Binding> bindings,List<Title> titles){
  Envelope{bindings=bindings==null?null:List.copyOf(bindings);titles=titles==null?null:List.copyOf(titles);}
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("schema",DOMAIN);m.put("owner",owner.toString());m.put("session",session.toString());m.put("world",world.toString());m.put("deployment",deployment.toString());m.put("stage",stage);m.put("geometry",geometry);m.put("packset",packset);m.put("runtime",runtime);m.put("revision",revision);m.put("observed",observed);m.put("nativeFileSha",nativeFileSha);m.put("inventoryDigest",inventoryDigest);m.put("lastGearPlanSha",lastGearPlanSha);m.put("bindings",bindings.stream().map(b->new TreeMap<>(b.fields())).toList());m.put("titles",titles.stream().map(t->new TreeMap<>(t.fields())).toList());return m;}
 }
 record Signed(Envelope envelope,byte[] tag){Signed{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 record Actual(UUID owner,String fileSha,String inventoryDigest,String lastGearPlanSha,Stage33GearSlotProjection.Snapshot snapshot,List<Title> observedTitles){Actual{observedTitles=List.copyOf(observedTitles);}}
 private CorrectedGearReconnectProjection(){}
 static boolean valid(Envelope e){
  if(e==null||e.bindings()==null||e.bindings().size()>10||e.titles()==null||e.titles().size()>45||!CorrectedGearScope.STAGE.equals(e.stage())||!CorrectedGearScope.GEOMETRY.equals(e.geometry())||!CorrectedGearScope.PACKSET.equals(e.packset())||!CorrectedGearReceipt.hash(e.runtime())||!CorrectedGearReceipt.hash(e.nativeFileSha())||!CorrectedGearReceipt.hash(e.inventoryDigest())||!CorrectedGearReceipt.hash(e.lastGearPlanSha())||e.revision()<0||e.observed()<0)return false;
  var ids=Arrays.asList(e.owner(),e.session(),e.world(),e.deployment());if(!ids.stream().allMatch(Stage33GearOperationReceipt::uuid)||new HashSet<>(ids).size()!=4)return false;
  var titles=new HashMap<UUID,Title>();String previous="";
  for(var t:e.titles()){if(t==null||!Stage33GearOperationReceipt.uuid(t.serial())||ids.contains(t.serial())||t.epoch()<1||!CorrectedGearReceipt.hash(t.fingerprint())||!CorrectedGearReceipt.hash(t.receipt())||previous.compareTo(t.serial().toString())>=0||titles.put(t.serial(),t)!=null)return false;previous=t.serial().toString();}
  var slots=new HashSet<String>();var serials=new HashSet<UUID>();previous="";
  for(var b:e.bindings()){
   if(b==null||b.slot()==null||previous.compareTo(b.slot())>=0||!slots.add(b.slot())||!Stage33GearOperationReceipt.uuid(b.serial())||!serials.add(b.serial())||ids.contains(b.serial())||b.epoch()<1||!CorrectedGearReceipt.hash(b.fingerprint())||!CorrectedGearReceipt.hash(b.titleReceipt())||!CorrectedGearReceipt.hash(b.equipReceipt())||b.titleReceipt().equals(b.equipReceipt()))return false;previous=b.slot();
   if(!new Title(b.serial(),b.epoch(),b.fingerprint(),b.titleReceipt()).equals(titles.get(b.serial())))return false;
   try{var slot=Stage33GearSlotProjection.Slot.valueOf(b.slot());if(slot.virtual()?b.physical()!=-1:slot==Stage33GearSlotProjection.Slot.WEAPON?b.physical()<0||b.physical()>8:b.physical()!=slot.index)return false;}catch(IllegalArgumentException denied){return false;}
  }return true;
 }
 static byte[] canonical(Envelope e){return new com.google.gson.Gson().toJson(e.fields()).getBytes(StandardCharsets.US_ASCII);}
 static boolean authentic(Signed proof,Envelope wanted,SecretKey key){try{if(proof==null||!valid(wanted)||!wanted.equals(proof.envelope())||proof.tag()==null||proof.tag().length!=32||!CorrectedGearAdmissionProof.key(key))return false;var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(proof.tag(),mac.doFinal(canonical(wanted)));}catch(Exception denied){return false;}}
 private static boolean matches(class_1799 stack,Binding b,UUID owner,class_7225.class_7874 lookup){var id=Stage33GearSlotProjection.identity(stack);return id!=null&&CorrectedGearTitle.correctedAny(stack)&&owner.equals(id.owner())&&b.serial().equals(id.instance())&&b.epoch()==id.epoch()&&b.fingerprint().equals(CorrectedGearSlotProjection.fingerprint(stack,lookup));}
 static List<Title> observed(Stage33GearSlotProjection.Snapshot s,class_7225.class_7874 lookup){
  if(s==null||lookup==null)return null;var rows=new TreeMap<String,Title>();var items=new ArrayList<class_1799>();for(int i=0;i<41;i++)items.add(s.stack(i));items.addAll(s.virtual().values());
  for(var item:items)if(Stage33GearSlotProjection.marked(item)){
   var id=Stage33GearSlotProjection.identity(item);if(id==null||!s.owner().equals(id.owner())||!CorrectedGearTitle.correctedAny(item))return null;
   String fp=CorrectedGearSlotProjection.fingerprint(item,lookup);if(!CorrectedGearReceipt.hash(fp)||rows.put(id.instance().toString(),new Title(id.instance(),id.epoch(),fp,"none"))!=null)return null;
  }
  return List.copyOf(rows.values());
 }
 static boolean reconcile(Stage33GearSlotProjection.Snapshot s,Envelope e,class_7225.class_7874 lookup){
  return s!=null&&lookup!=null&&valid(e)&&e.inventoryDigest().equals(CorrectedGearSavedProjection.digest(s,lookup))&&reconcileCustody(s,e,lookup);
 }
 /** Same exact complete titles and durable binding locations, independent of mundane inventory and legal unbound bag rearrangement. */
 static boolean reconcileCustody(Stage33GearSlotProjection.Snapshot s,Envelope e,class_7225.class_7874 lookup){
  if(s==null||lookup==null||!valid(e)||!s.owner().equals(e.owner()))return false;
  var actual=observed(s,lookup);if(actual==null||actual.size()!=e.titles().size())return false;
  for(int i=0;i<actual.size();i++){var a=actual.get(i);var t=e.titles().get(i);if(!a.serial().equals(t.serial())||a.epoch()!=t.epoch()||!a.fingerprint().equals(t.fingerprint()))return false;}
  var occupied=new HashMap<Integer,Binding>();var virtual=new EnumMap<Stage33GearSlotProjection.Slot,Binding>(Stage33GearSlotProjection.Slot.class);
  for(var b:e.bindings()){
   var slot=Stage33GearSlotProjection.Slot.valueOf(b.slot());if(slot.virtual()){if(virtual.put(slot,b)!=null||!matches(s.slot(slot),b,e.owner(),lookup))return false;}
   else if(occupied.put(b.physical(),b)!=null||!matches(s.stack(b.physical()),b,e.owner(),lookup))return false;
  }
  for(int i=36;i<41;i++)if(Stage33GearSlotProjection.marked(s.stack(i))&&!occupied.containsKey(i))return false;
  for(var v:s.virtual().entrySet())if(!virtual.containsKey(v.getKey()))return false;
  return true; // original weapon hotbar index retained, selected may differ
 }
 /** Both same-file corrected markers remain separate; malformed/duplicate revision refuses,
  * latest exact global gear revision decides reconnect and death prior. */
 static String latestPlan(CorrectedGearReceipt.Mark basic,CorrectedSignatureCraftReceipt.Mark signature,UUID owner){
  if(owner==null||basic==null&&signature==null)return null;
  if(basic!=null&&(!CorrectedGearReceipt.valid(basic)||!owner.equals(basic.scope().owner()))||signature!=null&&(!CorrectedSignatureCraftReceipt.valid(signature)||!owner.equals(signature.scope().owner())))return null;
  if(basic!=null&&signature!=null&&(!basic.scope().sameOwnerDeployment(signature.scope())||basic.scope().revision()==signature.scope().revision()))return null;
  return signature==null||basic!=null&&basic.scope().revision()>signature.scope().revision()?CorrectedGearReceipt.planSha(basic):CorrectedSignatureCraftReceipt.planSha(signature);
 }
 static String latestPlan(class_2487 root,UUID owner,class_7225.class_7874 lookup){
  if(root==null||lookup==null||!root.method_10573("fabric:attachments",10))return null;var att=root.method_10562("fabric:attachments");var basic=CorrectedGearReceipt.read(root,lookup);var sig=CorrectedSignatureCraftReceipt.read(root,lookup);
  if(att.method_10541().contains(CorrectedGearReceipt.ID)&&basic==null||att.method_10541().contains(CorrectedSignatureCraftReceipt.ID)&&sig==null)return null;
  return latestPlan(basic,sig,owner);
 }
 static Actual readPrimary(Path dir,UUID owner,class_7225.class_7874 lookup){
  try{if(dir==null||owner==null||lookup==null||!dir.isAbsolute()||!dir.equals(dir.normalize())||!"playerdata".equals(dir.getFileName().toString())||!dir.toRealPath().equals(dir)||!Files.isDirectory(dir,LinkOption.NOFOLLOW_LINKS))return null;
   Path file=dir.resolve(owner+".dat");if(!Files.isRegularFile(file,LinkOption.NOFOLLOW_LINKS)||!file.toRealPath().equals(file)||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))return null;
   var before=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);if(before.fileKey()==null||before.size()<1||before.size()>8*1024*1024)return null;byte[] raw=Files.readAllBytes(file);var after=Files.readAttributes(file,BasicFileAttributes.class,LinkOption.NOFOLLOW_LINKS);
   if(raw.length!=before.size()||!before.fileKey().equals(after.fileKey())||before.size()!=after.size()||!before.lastModifiedTime().equals(after.lastModifiedTime())||!Arrays.equals(raw,Files.readAllBytes(file)))return null;
   var root=class_2507.method_10629(new ByteArrayInputStream(raw),class_2505.method_53899(8*1024*1024));var snap=CorrectedGearSavedProjection.read(root,owner,lookup);if(snap==null)return null;String plan=latestPlan(root,owner,lookup);if(!CorrectedGearReceipt.hash(plan))return null;var obs=observed(snap,lookup);String digest=CorrectedGearSavedProjection.digest(snap,lookup);if(obs==null||!CorrectedGearReceipt.hash(digest))return null;
   return new Actual(owner,HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw)),digest,plan,snap,obs);
  }catch(Exception|LinkageError denied){return null;}
 }
 static Signed decodeSigned(byte[] raw,byte[] tag,SecretKey key){
  try{if(raw==null||raw.length<1||raw.length>24000)return null;var o=com.google.gson.JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonObject();if(!Arrays.equals(raw,CorrectedGearReadControl.canonical(o))||!DOMAIN.equals(o.get("schema").getAsString()))return null;
   var b=new ArrayList<Binding>();for(var x:o.getAsJsonArray("bindings")){var r=x.getAsJsonObject();b.add(new Binding(r.get("slot").getAsString(),r.get("physical").getAsInt(),UUID.fromString(r.get("serial").getAsString()),r.get("epoch").getAsLong(),r.get("fingerprint").getAsString(),r.get("titleReceipt").getAsString(),r.get("equipReceipt").getAsString()));}
   var t=new ArrayList<Title>();for(var x:o.getAsJsonArray("titles")){var r=x.getAsJsonObject();t.add(new Title(UUID.fromString(r.get("serial").getAsString()),r.get("epoch").getAsLong(),r.get("fingerprint").getAsString(),r.get("receipt").getAsString()));}
   var e=new Envelope(UUID.fromString(o.get("owner").getAsString()),UUID.fromString(o.get("session").getAsString()),UUID.fromString(o.get("world").getAsString()),UUID.fromString(o.get("deployment").getAsString()),o.get("stage").getAsString(),o.get("geometry").getAsString(),o.get("packset").getAsString(),o.get("runtime").getAsString(),o.get("revision").getAsLong(),o.get("observed").getAsLong(),o.get("nativeFileSha").getAsString(),o.get("inventoryDigest").getAsString(),o.get("lastGearPlanSha").getAsString(),b,t);var signed=new Signed(e,tag);return Arrays.equals(raw,canonical(e))&&authentic(signed,e,key)?signed:null;
  }catch(Exception|LinkageError refused){return null;}
 }
 static boolean verify(Actual actual,Signed signed,UUID owner,UUID session,CorrectedNativeOwnerFence.Scope scope,long revision,long tick,class_7225.class_7874 lookup,SecretKey key){
  if(actual==null||signed==null||signed.envelope()==null||scope==null||!scope.valid()||owner==null||session==null)return false;var e=signed.envelope();
  return owner.equals(actual.owner())&&owner.equals(e.owner())&&session.equals(e.session())&&scope.world().equals(e.world())&&scope.deployment().equals(e.deployment())&&scope.stage().equals(e.stage())&&scope.geometry().equals(e.geometry())&&scope.packset().equals(e.packset())&&scope.runtime().equals(e.runtime())&&revision==e.revision()&&tick==e.observed()&&actual.fileSha().equals(e.nativeFileSha())&&actual.inventoryDigest().equals(e.inventoryDigest())&&actual.lastGearPlanSha().equals(e.lastGearPlanSha())&&authentic(signed,e,key)&&reconcile(actual.snapshot(),e,lookup);
 }
}
