package origins.workshop;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
/** Narrow native scoreboard projection of independently proved tool wear.
 * Attachment/player file and shared receipt remain authority; score alone
 * never establishes issuance, grade, stock or profession XP. */
final class CorrectedStarterWearProjection{
 static String key(int realm){return switch(realm){case 1->"owze_dur";case 2->"owrh_uses2";case 3->"owrh_uses3";default->null;};}
 static boolean current(class_3218 w,class_3222 p,int realm,int wear,boolean fresh){
  String k=key(realm);if(k==null||w==null||p==null||wear<0||wear>12||w.method_8428().method_1170(k)==null)return false;
  int n=NativeGatherCallback.score(w,p,k);return fresh?(n==Integer.MIN_VALUE||n==0):n==wear;
 }
 static boolean write(class_3218 w,class_3222 p,int realm,int before,int after,boolean fresh){
  if(after<0||after>12||!current(w,p,realm,before,fresh))return false;
  var board=w.method_8428();var obj=board.method_1170(key(realm));board.method_1180(p,obj).method_55410(after);return current(w,p,realm,after,false);
 }
 private CorrectedStarterWearProjection(){}
}
