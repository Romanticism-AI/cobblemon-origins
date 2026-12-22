package origins.equipment;

import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.class_1799;
import net.minecraft.class_7225;

/** Distinct native companion to an exact corrected GEAR_CRAFT same-file receipt.
 * Material grades are counted on the actual preflight and projected inventory, not inferred
 * from output quality. The writer signs only after exact primary saved-inventory readback. */
final class CorrectedGearFrameDebit{
 static final String SCHEMA="origins/corrected-woodland-gear-frame-debit/1";
 static final class Detail{
  private final String frame,common,planSha;private final int frameCount,q1,q2,q3,commonCount;
  private Detail(String frame,int frameCount,int q1,int q2,int q3,String common,int commonCount,String planSha){this.frame=frame;this.frameCount=frameCount;this.q1=q1;this.q2=q2;this.q3=q3;this.common=common;this.commonCount=commonCount;this.planSha=planSha;}
  String frame(){return frame;}int frameCount(){return frameCount;}int q1(){return q1;}int q2(){return q2;}int q3(){return q3;}String common(){return common;}int commonCount(){return commonCount;}
  @Override public boolean equals(Object o){return o instanceof Detail d&&frame.equals(d.frame)&&common.equals(d.common)&&planSha.equals(d.planSha)&&frameCount==d.frameCount&&q1==d.q1&&q2==d.q2&&q3==d.q3&&commonCount==d.commonCount;}
  @Override public int hashCode(){return Objects.hash(frame,common,planSha,frameCount,q1,q2,q3,commonCount);}
 }
 record Signed(byte[] payload,byte[] tag){
  Signed{payload=payload.clone();tag=tag.clone();}
  @Override public byte[] payload(){return payload.clone();}
  @Override public byte[] tag(){return tag.clone();}
 }
 private static int count(Stage33GearSlotProjection.Snapshot s,class_1799 template){
  int n=0;for(int i=0;i<36;i++){var a=s.stack(i);if(a.method_7960())continue;
   var one=a.method_7972();one.method_7939(1);
   if(class_1799.method_31577(one,template)){if(a.method_7947()<1||a.method_7947()>a.method_7914())throw new IllegalArgumentException("invalid stack count");n+=a.method_7947();}
  }return n;
 }
 static Detail project(CorrectedGearReceipt.Mark m,Stage33BasicCraftProjection.Index index,Stage33GearSlotProjection.Snapshot before,Stage33GearSlotProjection.Snapshot after,class_7225.class_7874 registry){
  if(!CorrectedGearReceipt.valid(m)||!CorrectedGearReceipt.CRAFT.equals(m.lane())||index==null||before==null||after==null||!m.scope().owner().equals(before.owner())||!before.owner().equals(after.owner())||registry==null||!CorrectedGearReceipt.before(m).equals(CorrectedGearSavedProjection.digest(before,registry))||!CorrectedGearReceipt.after(m).equals(CorrectedGearSavedProjection.digest(after,registry)))return null;
  try{var d=m.craft().get();var r=index.recipe(d.item());if(r==null||!r.realm().equals(d.realm())||!r.profession().equals(d.profession()))return null;
   int[] spent=new int[3];int sum=0,minimum=4;
   for(int q=1;q<=3;q++){var template=index.template(r.frame(),q);int n=count(before,template)-count(after,template);
    if(n<0||n>r.frameCount()||q<d.requestedGrade()&&n!=0)return null;spent[q-1]=n;sum+=n;if(n>0)minimum=Math.min(minimum,q);}
   if(sum!=r.frameCount()||Math.min(minimum,d.rank())!=d.actualGrade()||count(before,index.common(r.common()))-count(after,index.common(r.common()))!=r.commonCount())return null;
   String planSha=CorrectedGearReceipt.planSha(m);return planSha==null?null:new Detail(r.frame(),r.frameCount(),spent[0],spent[1],spent[2],r.common(),r.commonCount(),planSha);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 static Signed sign(Detail d,CorrectedGearReceipt.Mark m,String file,long tick,byte[] primary,SecretKey key)throws Exception{
  if(d==null||!CorrectedGearReceipt.valid(m)||!CorrectedGearReceipt.CRAFT.equals(m.lane())||!d.planSha.equals(CorrectedGearReceipt.planSha(m))||!Arrays.equals(primary,CorrectedGearReceipt.canonical(m,file,tick)))throw new IllegalArgumentException("wrong native gear debit receipt");
  var craft=m.craft().get();var fields=new TreeMap<String,Object>();fields.put("schema",SCHEMA);fields.put("planSha",CorrectedGearReceipt.planSha(m));fields.put("gearReceiptSha",HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(primary)));fields.put("nativeFileSha",file);fields.put("committedTick",tick);fields.put("recipeIndex",craft.recipeIndex());fields.put("item",craft.item());fields.put("realm",craft.realm());fields.put("frame",d.frame());fields.put("frameCount",d.frameCount());fields.put("q1",d.q1());fields.put("q2",d.q2());fields.put("q3",d.q3());fields.put("common",d.common());fields.put("commonCount",d.commonCount());
  byte[] raw=new Gson().toJson(fields).getBytes(StandardCharsets.US_ASCII);var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII));return new Signed(raw,mac.doFinal(raw));
 }
 private CorrectedGearFrameDebit(){}
}
