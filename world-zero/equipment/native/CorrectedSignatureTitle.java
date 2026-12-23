package origins.equipment;

import java.util.*;
import net.minecraft.class_1799;
import net.minecraft.class_2487;
import net.minecraft.class_9279;
import net.minecraft.class_9334;

/** Separate corrected signature title: never marks old paid/legacy title on its own.
 * Only an exact newly constructed reviewed pilot output is admissible. */
final class CorrectedSignatureTitle{
 static final String TAG="origins_corrected_signature_title",APPEARANCE="complete_signature_visual";
 private static final Set<String> FIELDS=Set.of("schema","stage","geometry","packset","catalog","recipeSource","appearance");
 private static class_2487 root(class_1799 item){if(item==null||item.method_7960())return null;var d=item.method_57824(class_9334.field_49628);return d==null?null:d.method_57461();}
 private static boolean visual(class_2487 root,CorrectedSignaturePilotPolicy.Rule r){
  if(root==null||root.method_10541().contains(CorrectedGearTitle.TAG)||!root.method_10573("origins_visual_review",10))return false;var m=root.method_10562("origins_visual_review");
  return m.method_10541().equals(Set.of("profile","resource_sha256","data_sha256","wear_surface"))&&Stage33CompleteSignatureVisualFactory.PROFILE.equals(m.method_10558("profile"))&&Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(m.method_10558("resource_sha256"))&&Stage33BasicVisualStackFactory.COMPLETE_DATA.equals(m.method_10558("data_sha256"))&&(CorrectedSignaturePilotPolicy.TRACK.equals(r.item())?"pilot_outer_trim":"stock_no_new_worn_pattern").equals(m.method_10558("wear_surface"));
 }
 private static CorrectedSignaturePilotPolicy.Rule rule(class_1799 item){var id=Stage33GearSlotProjection.identity(item);if(id==null||id.family()==null||id.epoch()!=1)return null;var r=CorrectedSignaturePilotPolicy.item(id.item(),id.grade());return r!=null&&r.family().equals(id.family())&&r.species().equals(id.species())?r:null;}
 static class_1799 markNew(class_1799 generated){
  var r=rule(generated);var n=root(generated);if(r==null||n==null||n.method_10541().contains(TAG)||!visual(n,r))return null;
  var m=new class_2487();m.method_10569("schema",1);m.method_10582("stage",CorrectedGearScope.STAGE);m.method_10582("geometry",CorrectedGearScope.GEOMETRY);m.method_10582("packset",CorrectedGearScope.PACKSET);m.method_10582("catalog",Stage33SignatureNativeFactory.INDEX);m.method_10582("recipeSource",Stage33SignatureNativeFactory.RECIPES);m.method_10582("appearance",APPEARANCE);n.method_10566(TAG,m);
  var copy=generated.method_7972();copy.method_57379(class_9334.field_49628,class_9279.method_57456(n));return valid(copy)?copy:null;
 }
 static boolean valid(class_1799 item){
  var r=rule(item);var n=root(item);if(r==null||!visual(n,r)||!n.method_10573(TAG,10))return false;var m=n.method_10562(TAG);
  return m.method_10541().equals(FIELDS)&&m.method_10573("schema",3)&&m.method_10550("schema")==1&&CorrectedGearScope.STAGE.equals(m.method_10558("stage"))&&CorrectedGearScope.GEOMETRY.equals(m.method_10558("geometry"))&&CorrectedGearScope.PACKSET.equals(m.method_10558("packset"))&&Stage33SignatureNativeFactory.INDEX.equals(m.method_10558("catalog"))&&Stage33SignatureNativeFactory.RECIPES.equals(m.method_10558("recipeSource"))&&APPEARANCE.equals(m.method_10558("appearance"));
 }
 static class_1799 expected(Stage33CompleteSignatureVisualFactory.Seat seat,String item,UUID owner,UUID serial,int grade,long epoch){return seat==null?null:markNew(seat.expected(item,owner,serial,grade,epoch));}
 static boolean exact(Stage33CompleteSignatureVisualFactory.Seat seat,class_1799 item){
  var id=Stage33GearSlotProjection.identity(item);if(id==null||!valid(item))return false;var expected=expected(seat,id.item(),id.owner(),id.instance(),id.grade(),id.epoch());return expected!=null&&class_1799.method_7973(expected,item);
 }
 private CorrectedSignatureTitle(){}
}
