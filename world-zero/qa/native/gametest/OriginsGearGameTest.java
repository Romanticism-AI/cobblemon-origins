package origins.equipment;

import java.io.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.gametest.v1.FabricGameTest;
import net.minecraft.*;

/** Real running Fabric/Cobblemon world registry: plain detached equipment
 * carrier and corrected ten-slot saved codec tests. No online actor,
 * independent title authority, grant, equip packet or gameplay stat effect. */
public final class OriginsGearGameTest implements FabricGameTest{
 private static final UUID OWNER=new UUID(0,441);
 private static final SecretKeySpec KEY=new SecretKeySpec("q".repeat(32).getBytes(StandardCharsets.US_ASCII),"HmacSHA256");
 private static Stage33BasicNativeGear.Index book(){
  try(InputStream in=OriginsGearGameTest.class.getResourceAsStream("/origins-stage33-basic-native-index.json")){
   if(in==null)throw new IllegalStateException("exact gear fixture missing");return new Stage33BasicNativeGear.Index(in.readAllBytes());
  }catch(Exception failure){throw new IllegalStateException("exact ordinary gear fixture",failure);}
 }
 private static class_1799 title(Stage33BasicNativeGear.Index b,String id,int n){return CorrectedGearTitle.reconstructPlain(b,id,OWNER,new UUID(0,n),2,1,KEY);}
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeAllOrdinaryGearCarriers(class_4516 context){
  var reg=context.method_35943().method_30349();var ops=reg.method_57093(class_2509.field_11560);var b=book();context.method_46226(b.identities().size()==126,"Exact ordinary gear roster missing");int n=1000;
  for(String key:new TreeSet<>(b.identities())){
   var s=title(b,key,n);var id=Stage33GearSlotProjection.identity(s);
   context.method_46226(s!=null&&id!=null&&id.owner().equals(OWNER)&&id.instance().equals(new UUID(0,n++))&&key.equals(id.item())&&id.family()==null&&id.species()==null,"Exact ordinary detached title identity "+key);
   context.method_46226(s.method_7947()==1&&s.method_7914()==1&&s.method_57824(class_9334.field_49636).comp_2393().isEmpty()&&CorrectedGearTitle.PLAIN.equals(CorrectedGearTitle.appearance(s)),"Native nonstack/plain/no vanilla modifiers "+key);
   var carrier=class_7923.field_41178.method_10221(s.method_7909()).toString();var meta=s.method_57824(class_9334.field_49628).method_57461().method_10562("origins_basic_equipment");
   context.method_46226(b.exactCarrier(key,carrier,id.kind(),meta.method_10550("tier")),"Exact stock registry carrier "+key);
   var r=class_1799.field_24671.parse(ops,class_1799.field_24671.encodeStart(ops,s).getOrThrow()).getOrThrow();context.method_46226(class_1799.method_7973(s,r)&&id.equals(Stage33GearSlotProjection.identity(r))&&CorrectedGearTitle.correctedOrdinary(r),"Loaded native registry corrected stack roundtrip "+key);
   var older=Stage33BasicNativeGear.detached(b,key,OWNER,id.instance(),2,1,KEY);context.method_46226(!CorrectedGearTitle.correctedOrdinary(older)&&!class_1799.method_31577(older,r),"Historical uncorrected title aliased "+key);
  }
  context.method_36036();
 }
 private static class_2487 save(Stage33GearSlotProjection.Snapshot s,class_7225.class_7874 reg){
  var ops=reg.method_57093(class_2509.field_11560);var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",s.owner());root.method_10569("SelectedItemSlot",s.selected());var list=new class_2499();
  for(int i=0;i<41;i++)if(!s.stack(i).method_7960()){
   var tag=(class_2487)class_1799.field_24671.encodeStart(ops,s.stack(i)).getOrThrow();tag.method_10567("Slot",(byte)(i<36?i:i<40?i+64:150));list.add(tag);
  }
  root.method_10566("Inventory",list);var a=new class_2487();var virtual=new TreeMap<String,class_1799>();s.virtual().forEach((k,v)->virtual.put(k.name(),v));a.method_10566(CorrectedGearSavedProjection.VIRTUAL,Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,virtual).getOrThrow());root.method_10566("fabric:attachments",a);return root;
 }
 @class_6302(method_35936=FabricGameTest.EMPTY_STRUCTURE,method_35932=100)
 public void nativeTenSlotSavedCodec(class_4516 context)throws IOException{
  var reg=context.method_35943().method_30349();var b=book();var candidates=new TreeMap<String,List<String>>();int serial=6000;
  for(var id:new TreeSet<>(b.identities())){
   var t=title(b,id,serial++);var m=Stage33GearSlotProjection.identity(t);candidates.computeIfAbsent(m.kind(),k->new ArrayList<>()).add(id);
  }
  var cells=new class_1799[41];Arrays.fill(cells,class_1799.field_8037);int selected=3;var virtual=new EnumMap<Stage33GearSlotProjection.Slot,class_1799>(Stage33GearSlotProjection.Slot.class);int ring=0;
  for(var slot:Stage33GearSlotProjection.Slot.values()){
   var name=candidates.get(slot.kind).get(slot.kind.equals("ring")?ring++:0);var t=title(b,name,serial++);if(slot.virtual())virtual.put(slot,t);else cells[slot.physical(selected)]=t;
  }
  // Populate every remaining physical inventory cell with independent stock.
  // Actual full 41-cell fixture, no fake actor or native equipment mutation.
  var stock=class_7923.field_41178.method_10223(class_2960.method_60654("minecraft:stick"));
  for(int i=0;i<36;i++)if(cells[i].method_7960())cells[i]=new class_1799(stock,1+(i*7)%64);cells[15]=new class_1799(stock,7);
  var before=new Stage33GearSlotProjection.Snapshot(OWNER,selected,cells,virtual);var root=save(before,reg);
  // Actual stock compressed NBT codec, on a detached in-memory save only.
  var packed=new ByteArrayOutputStream();class_2507.method_10634(root,packed);var reopened=class_2507.method_10629(new ByteArrayInputStream(packed.toByteArray()),class_2505.method_53899(8*1024*1024));var after=CorrectedGearSavedProjection.read(reopened,OWNER,reg);
  context.method_46226(after!=null&&CorrectedGearSavedProjection.same(before,after)&&CorrectedGearSavedProjection.digest(before,reg)!=null&&CorrectedGearSavedProjection.digest(before,reg).equals(CorrectedGearSavedProjection.digest(after,reg)),"Actual loaded native all41 and four virtual stable save digest");
  for(int i=0;i<41;i++)context.method_46226(!after.stack(i).method_7960()&&class_1799.method_7973(cells[i],after.stack(i)),"Actual full physical cell differs "+i);
  var ids=new HashSet<UUID>();for(var slot:Stage33GearSlotProjection.Slot.values()){
   var t=after.slot(slot);var id=Stage33GearSlotProjection.identity(t);context.method_46226(id!=null&&slot.kind.equals(id.kind())&&ids.add(id.instance())&&CorrectedGearTitle.correctedOrdinary(t),"Actual native ten slot identity "+slot);
  }
  context.method_46226(ids.size()==10&&after.stack(15).method_7947()==7&&CorrectedGearSavedProjection.read(root,new UUID(0,442),reg)==null,"Unrelated bag stock preserved and owner mismatch refused");
  var legacy=root.method_10553();legacy.method_10562("fabric:attachments").method_10566(Stage33GearSlotProjection.ATTACHMENT,new class_2487());context.method_46226(CorrectedGearSavedProjection.read(legacy,OWNER,reg)==null,"Legacy virtual attachment alias accepted");
  var dup=root.method_10553();var inv=(class_2499)dup.method_10580("Inventory");inv.remove(inv.size()-1);inv.add(inv.get(0));context.method_46226(CorrectedGearSavedProjection.read(dup,OWNER,reg)==null,"Duplicate saved slot accepted");
  var ops=reg.method_57093(class_2509.field_11560);context.method_46226(Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,Map.of("HEAD",after.slot(Stage33GearSlotProjection.Slot.HEAD))).error().isPresent(),"Physical HEAD accepted as virtual");
  context.method_46226(Stage33GearSlotProjection.VIRTUAL_CODEC.encodeStart(ops,Map.of("RING_1",after.slot(Stage33GearSlotProjection.Slot.RING_1),"RING_2",after.slot(Stage33GearSlotProjection.Slot.RING_1))).error().isPresent(),"Duplicate virtual title alias accepted");context.method_36036();
 }
}
