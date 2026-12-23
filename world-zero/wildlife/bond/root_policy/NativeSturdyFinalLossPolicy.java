package origins.partybond.root;
import java.io.IOException;
import java.nio.file.*;
/** Only final native HP-loss replacement, never a native health setter, revival or damage call. */
final class NativeSturdyFinalLossPolicy{
 static final String REVIEW_SHA="b6d32769b07df1147014d3c97cc7cf3429e4ece3c2fa075daad26ae6024a9c48";
 static final int CANDIDATE_COOLDOWN=1800;static final float RESULTING_HP=2f;
 static void requireReview(Path p)throws IOException{if(p==null||!Files.isRegularFile(p,LinkOption.NOFOLLOW_LINKS)||Files.size(p)>8192||!REVIEW_SHA.equals(RootBondPolicy.digest(p)))throw new IOException("unreviewed F001 V2 cooldown");}
 static float adjusted(float health,float max,float finalLoss,boolean totem,boolean ordinary){
  if(!ordinary||totem||!Float.isFinite(health)||!Float.isFinite(max)||!Float.isFinite(finalLoss)||health<RESULTING_HP||max<health||finalLoss<health)return finalLoss;
  float out=health-RESULTING_HP;return out>=0&&health-out==RESULTING_HP&&out<finalLoss?out:finalLoss;
 }
 private NativeSturdyFinalLossPolicy(){}
}
