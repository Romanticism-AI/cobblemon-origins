package origins.nativeproof;
import java.util.*;
import net.fabricmc.fabric.api.attachment.v1.AttachmentRegistry;
import net.fabricmc.fabric.impl.attachment.AttachmentSerializingImpl;
import net.minecraft.*;
public final class CorrectedOriginNoEffectFixtureTest{
 static int count;static void check(boolean b){if(!b)throw new AssertionError("no effect case "+count);count++;}
 static UUID u(int n){return new UUID(0,n);}static String d(char c){return String.valueOf(c).repeat(64);}
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var type=AttachmentRegistry.<CorrectedOriginMarker>create(class_2960.method_60654(CorrectedOriginMarker.ID),b->b.persistent(CorrectedOriginMarker.CODEC).copyOnDeath());
  var scope=new CorrectedOriginScope(u(1),u(2),Woodland43NativeRoster.PINS.get("geometry"),Woodland43NativeRoster.REVIEW_STAGE,Full43NativeRoster.PINS.get("providerPackset"),FiftyStage33Roster.POLICY,FiftyStage33Roster.ARCHIVE,CorrectedOriginScope.PAIR,CorrectedOriginScope.SOLO);
  var zero=List.of(0,0,0,0);var home=new CorrectedOriginMarker(u(3),u(4),scope,"HOME",1,0,0,1,0,zero,1,100,"none",d('1'));var role=new CorrectedOriginMarker(u(3),u(4),scope,"CLASS",1,3,0,1,0,zero,2,112,home.digest(),d('2'));
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",u(3));root.method_10566("Inventory",new class_2499());root.method_10569("SelectedItemSlot",0);var inv=new class_2487();inv.method_10566("Inventory",new class_2499());inv.method_10569("SelectedItemSlot",0);
  check(CorrectedOriginNativeSave.exactNoEffectSaved(root,home,null,inv,type,reg));check(!CorrectedOriginNativeSave.exactNoEffectSaved(root,role,home,inv,type,reg));
  var map=new IdentityHashMap<net.fabricmc.fabric.api.attachment.v1.AttachmentType<?>,Object>();map.put(type,home);var actual=root.method_10553();AttachmentSerializingImpl.serializeAttachmentData(actual,reg,map);
  check(CorrectedOriginNativeSave.exactNoEffectSaved(actual,role,home,inv,type,reg));check(!CorrectedOriginNativeSave.exactNoEffectSaved(actual,home,null,inv,type,reg));
  var forged=root.method_10553();map.put(type,role);AttachmentSerializingImpl.serializeAttachmentData(forged,reg,map);check(!CorrectedOriginNativeSave.exactNoEffectSaved(forged,role,home,inv,type,reg));
  actual.method_10562("fabric:attachments").method_10566("origins:fifty_origin_profile",new class_2487());check(!CorrectedOriginNativeSave.exactNoEffectSaved(actual,role,home,inv,type,reg));
  root.method_10569("SelectedItemSlot",1);check(!CorrectedOriginNativeSave.exactNoEffectSaved(root,home,null,inv,type,reg));
  System.out.println("PASS "+count+" actual Minecraft/Fabric NBT no-effect prior marker/absence, no profile advancement and foreign alias refused; no live native save");
 }
}
