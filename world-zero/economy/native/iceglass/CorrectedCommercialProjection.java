package origins.iceglass;
import com.google.gson.Gson;
import java.util.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import net.minecraft.*;
/** Pure exact actual native ItemStack adapter for corrected commercial lanes.
 * Reuses canonical stock classifier only; no historical authority or geometry permit.
 */
public final class CorrectedCommercialProjection{
 public record Cell(String digest,int count,Integer material,UUID pickOwner,UUID serial,Integer uses,String hand){}
 public record Snapshot(UUID owner,UUID session,UUID world,long revision,int selected,List<Cell> cells){public Snapshot{cells=Collections.unmodifiableList(new ArrayList<>(cells));}}
 public record Order(String action,UUID serial,int wearBefore,int wearAfter,List<Integer> creditBefore,List<Integer> creditAfter){public Order{creditBefore=List.copyOf(creditBefore);creditAfter=List.copyOf(creditAfter);}}
 public static String materialText(int i){return IceglassNativeRead.materialText(i);}
 public static String pickText(UUID owner,UUID serial,int wear){return IceglassNativeRead.pickText(owner,serial,wear);}
 public static List<Cell> read(class_1799[] orig,int selected,class_7225.class_7874 reg){
  if(orig==null||orig.length!=41)return null;var raw=IceglassNativeRead.read(i->orig[i],selected,reg);if(raw==null)return null;var out=new ArrayList<Cell>();for(var c:raw){if(c==null){out.add(null);continue;}var t=c.pick();out.add(new Cell(c.unitDigest(),c.count(),c.material(),t==null?null:t.owner(),t==null?null:t.serial(),t==null?null:t.uses(),t==null?null:t.hand()));}return Collections.unmodifiableList(out);
 }
 private static String h(String text){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(text.getBytes(StandardCharsets.US_ASCII)));}catch(Exception e){throw new IllegalStateException(e);}}
 public static String digest(Snapshot s){
  var cells=new ArrayList<Object>();for(var c:s.cells)cells.add(c==null?null:Arrays.asList(c.digest,c.count,c.material));return h(new Gson().toJson(Arrays.asList(s.owner.toString(),s.session.toString(),s.world.toString(),s.revision,s.selected,cells)));
 }
 public static List<Integer> edited(Snapshot a,Snapshot b){var out=new ArrayList<Integer>();for(int i=0;i<41;i++)if(!Objects.equals(a.cells.get(i),b.cells.get(i)))out.add(i);return List.copyOf(out);}
 private static Cell material(int i,int n){return new Cell(IceglassNativeRead.digest(materialText(i)),n,i,null,null,null,null);}
 private static Cell pick(UUID owner,UUID serial,int uses,String hand){return new Cell(IceglassNativeRead.digest(pickText(owner,serial,uses)),1,null,owner,serial,uses,hand);}
 public static Snapshot project(Order q,Snapshot s){
  if(q==null||s==null||!IceglassNativeRead.uuid(s.owner)||!IceglassNativeRead.uuid(s.session)||!IceglassNativeRead.uuid(s.world)||!IceglassNativeRead.uuid(q.serial)||s.revision<0||s.revision==Long.MAX_VALUE||s.selected<0||s.selected>8||s.cells.size()!=41||q.creditBefore.size()!=6||q.creditAfter.size()!=6||q.wearBefore<0||q.wearAfter<0||q.wearAfter>18||q.wearBefore>18)return null;
  try{
   var cells=new ArrayList<>(s.cells);int[] stock=new int[6],delta=new int[6];int tool=-1,slot=-1;
   for(int j=0;j<41;j++){var c=cells.get(j);if(c==null){if(slot<0&&j<36)slot=j;continue;}if(!IceglassNativeRead.hash(c.digest)||c.count<1||c.count>64)return null;
    if(c.material!=null){if(c.material<0||c.material>5||!c.digest.equals(material(c.material,c.count).digest)||c.pickOwner!=null||c.serial!=null||c.uses!=null||c.hand!=null)return null;if(j<36)stock[c.material]+=c.count;}
    else if(c.pickOwner!=null){if(tool!=-1||!c.pickOwner.equals(s.owner)||!Objects.equals(c.serial,q.serial)||!Objects.equals(c.uses,q.wearBefore)||!c.equals(pick(s.owner,q.serial,q.wearBefore,j==s.selected?"mainhand":"inventory")))return null;tool=j;}
    else if(c.serial!=null||c.uses!=null||c.hand!=null)return null;
   }
   for(int k=0;k<6;k++){int a=q.creditBefore.get(k),b=q.creditAfter.get(k);if(a<0||b<0||a>stock[k])return null;delta[k]=b-a;}
   var gains=new ArrayList<Integer>();var spends=new ArrayList<Integer>();for(int k=0;k<6;k++){if(delta[k]>0)gains.add(k);if(delta[k]<0)spends.add(k);}
   if(q.action.equals("issue")){
    if(tool!=-1||slot<0||!gains.isEmpty()||!spends.isEmpty()||q.wearBefore!=0||q.wearAfter!=18||Arrays.stream(stock).sum()!=0)return null;cells.set(slot,pick(s.owner,q.serial,18,slot==s.selected?"mainhand":"inventory"));
   }else{
    if(tool!=s.selected)return null;
    switch(q.action){
     case "harvest"->{if(gains.size()!=1||gains.get(0)>2||delta[gains.get(0)]!=1||!spends.isEmpty()||q.wearBefore-q.wearAfter!=3)return null;}
     case "smelt"->{if(gains.size()!=1||spends.size()!=1||spends.get(0)>2||gains.get(0)!=spends.get(0)+3||delta[spends.get(0)]!=-2||delta[gains.get(0)]!=1||q.wearBefore!=q.wearAfter)return null;}
     case "repair"->{if(!gains.isEmpty()||spends.size()!=1||spends.get(0)<3||delta[spends.get(0)]!=-1||q.wearAfter!=Math.min(18,q.wearBefore+8+2*(spends.get(0)-3))||q.wearBefore>=q.wearAfter)return null;}
     case "recovery"->{if(gains.size()!=1||gains.get(0)!=3||delta[3]!=1||q.wearBefore!=q.wearAfter||q.wearBefore>=3)return null;int due=2;for(int i=0;i<3;i++){int take=Math.min(due,stock[i]);if(delta[i]!=-take)return null;due-=take;}if(due!=0||delta[4]!=0||delta[5]!=0)return null;}
     default->{return null;}
    }
    if(!gains.isEmpty()&&slot<0)return null;
    for(int k:spends){int amount=-delta[k];for(int i=0;i<36&&amount>0;i++){var c=cells.get(i);if(c==null||!Objects.equals(c.material,k))continue;int take=Math.min(amount,c.count);amount-=take;cells.set(i,take==c.count?null:material(k,c.count-take));}if(amount!=0)return null;}
    for(int k:gains)cells.set(slot,material(k,delta[k]));
    if(q.wearBefore!=q.wearAfter)cells.set(tool,pick(s.owner,q.serial,q.wearAfter,"mainhand"));
   }
   return new Snapshot(s.owner,s.session,s.world,s.revision+1,s.selected,cells);
  }catch(RuntimeException denied){return null;}
 }
 public static class_1799[] prepare(Order q,Snapshot before,class_1799[] orig,class_7225.class_7874 reg){
  if(before==null||!before.cells.equals(read(orig,before.selected,reg)))return null;var expected=project(q,before);if(expected==null)return null;
  try{var next=orig.clone();var ops=reg.method_57093(class_2509.field_11560);for(int i:edited(before,expected)){var b=before.cells.get(i);var a=expected.cells.get(i);if(a==null)next[i]=class_1799.field_8037;else if(b!=null&&b.digest.equals(a.digest))next[i]=next[i].method_46651(a.count);else{String text=a.material!=null?materialText(a.material):pickText(a.pickOwner,a.serial,a.uses);next[i]=class_1799.field_24671.parse(ops,class_2522.method_10718(text)).getOrThrow().method_46651(a.count);}}
   return expected.cells.equals(read(next,before.selected,reg))?next:null;}catch(Exception|LinkageError denied){return null;}
 }
 private CorrectedCommercialProjection(){}
}
