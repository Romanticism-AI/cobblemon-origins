package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
/** OFF exact ordinary unstacked Vanilla Slowness duration shortening; stock native setter/remove sync. */
final class NativeStage33ClassRinse{
 record Effect(class_6880<class_1291> type,class_1293 instance,class_2487 bytes,String id){}
 record Plan(class_3222 target,class_1293 original,class_1293 replacement,int before,int after,List<Effect> others,class_2487 originalBytes,class_2487 newBytes){}
 private static List<Effect> others(class_3222 target){
  var out=new ArrayList<Effect>();var map=target.method_6088();if(map==null||map.size()>64)return null;
  for(var e:map.entrySet()){var k=e.getKey();var v=e.getValue();if(k==class_1294.field_5909)continue;if(k==null||v==null||v.method_5579()!=k||k.method_40230().isEmpty())return null;var raw=v.method_5582();if(!(raw instanceof class_2487 n))return null;
   out.add(new Effect(k,v,n.method_10553(),k.method_40230().orElseThrow().method_29177().toString()));}
  out.sort(Comparator.comparing(Effect::id));return List.copyOf(out);}
 static class_1293 shorter(class_1293 original,int delta){
  if(original==null||original.method_5579()!=class_1294.field_5909||original.method_48559()||original.method_5584()<=0||!(delta==8||delta==12))return null;
  var raw=original.method_5582();if(!(raw instanceof class_2487 tag)||NativeNacliBrineDraw.hidden(tag)||!tag.method_10573("duration",3))return null;
  int remain=Math.max(0,original.method_5584()-delta);if(remain==0)return null;
  var expected=tag.method_10553();expected.method_10569("duration",remain);var copy=class_1293.method_5583(expected);
  return copy!=null&&copy!=original&&copy.method_5579()==original.method_5579()&&copy.method_5584()==remain&&expected.equals(copy.method_5582())?copy:null;}
 static Plan plan(class_3222 target,class_1293 original,int delta){
  if(target==null||original==null||target.method_6112(class_1294.field_5909)!=original||original.method_5579()!=class_1294.field_5909||original.method_48559()||original.method_5584()<=0||!(delta==8||delta==12))return null;
  var raw=original.method_5582();if(!(raw instanceof class_2487 tag)||NativeNacliBrineDraw.hidden(tag)||!tag.method_10573("duration",3))return null;
  var list=others(target);int before=original.method_5584(),after=Math.max(0,before-delta);var next=shorter(original,delta);
  if(list==null||after>0&&next==null)return null;return new Plan(target,original,next,before,after,list,tag.method_10553(),after==0?null:(class_2487)next.method_5582());}
 private static boolean sameOthers(List<Effect> a,List<Effect> b){if(a==null||b==null||a.size()!=b.size())return false;for(int i=0;i<a.size();i++){var x=a.get(i);var y=b.get(i);if(x.type!=y.type||x.instance!=y.instance||!x.bytes.equals(y.bytes)||!x.id.equals(y.id))return false;}return true;}
 static boolean current(Plan p){return p!=null&&p.target.method_6112(class_1294.field_5909)==p.original&&p.original.method_5584()==p.before&&p.originalBytes.equals(p.original.method_5582())&&sameOthers(p.others,others(p.target));}
 static boolean apply(Plan p,class_3222 caster){
  if(caster==null||!current(p))return false;
  if(p.after==0){if(!p.target.method_6016(class_1294.field_5909))return false;}
  else p.target.method_26082(p.replacement,caster);
  var actual=p.target.method_6112(class_1294.field_5909);
  return sameOthers(p.others,others(p.target))&&(p.after==0?actual==null:actual==p.replacement&&actual.method_5584()==p.after&&p.newBytes.equals(actual.method_5582()));
 }
 private NativeStage33ClassRinse(){}
}
