package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
final class Stage33NineTalentBudgetTest{
 static int cases;static void n(boolean ok){if(!ok)throw new AssertionError("nine-talent case "+cases);cases++;}
 static UUID u(int i){return new UUID(0,i);}
 static Stage33NineTalentBudget.Mark mark(FiftyHuntXpPersistentProfile p,int nonce,long revision,int node,int branch,List<Integer> before){
  var after=new ArrayList<>(before);if(node>=2&&node<=10)after.set(node-2,branch);
  return new Stage33NineTalentBudget.Mark(new Stage33NineTalentBudget.Scope(p.owner(),p.world(),p.deployment(),u(3),u(nonce),p.stage(),p.geometry(),Stage33NineTalentBudget.TREE),
   new Stage33NineTalentBudget.Choice(p.role(),p.xp(),p.level(),p.revision(),Stage33NineTalentBudget.profileSha(p),revision,100+revision,node,branch,before,after));
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var raw=Files.readAllBytes(Path.of(args[0]));var book=new Stage33NineTalentBudget.Book(raw);
  for(int role=1;role<=5;role++)for(int node=2;node<=10;node++)for(int branch=1;branch<=2;branch++)n(book.accepts(role,node,branch));
  n(!book.accepts(6,2,1));n(!book.accepts(1,1,1));
  for(int role=1;role<=5;role++)for(int node=2;node<=10;node++)for(int branch=1;branch<=2;branch++){
   var v=new ArrayList<>(Stage33NineTalentBudget.EMPTY);Integer pre=Stage33NineTalentBudget.PRE.get(node);while(pre!=null){v.set(pre-2,1);pre=Stage33NineTalentBudget.PRE.get(pre);}
   int available=Stage33NineTalentBudget.remaining(v,10),code=role*100+node*2+branch-1;
   var stamp=new Stage33NineTalentMenu.Stamp(code,2,available,2,role,10,1,7,7);
   n(Stage33NineTalentMenu.select(stamp,role,10,1,2,v,book)!=null);
   n(Stage33NineTalentMenu.select(new Stage33NineTalentMenu.Stamp(code,2,available,2,role,10,1,7,8),role,10,1,2,v,book)==null);
  }

  var base=FiftyHuntXpNativeTest.m(1,4,3,0,"EARNED");var first=mark(base,10,1,2,1,Stage33NineTalentBudget.EMPTY);
  n(Stage33NineTalentBudget.valid(first)&&Stage33NineTalentBudget.previous(null,first));n(Stage33NineTalentBudget.base(first,base,Stage33NineTalentBudget.profileSha(base),true,book));n(!Stage33NineTalentBudget.base(first,base,"a".repeat(64),true,book));n(!Stage33NineTalentBudget.base(first,base,Stage33NineTalentBudget.profileSha(base),false,book));
  n(!Stage33NineTalentBudget.valid(mark(base,11,1,3,2,Stage33NineTalentBudget.EMPTY)));n(!Stage33NineTalentBudget.valid(mark(base,11,1,4,2,Stage33NineTalentBudget.EMPTY)));
  var second=mark(base,11,2,3,2,first.choice().after());n(Stage33NineTalentBudget.previous(first,second));n(Stage33NineTalentBudget.remaining(second.choice().after(),3)==0);n(!Stage33NineTalentBudget.previous(second,second));n(!Stage33NineTalentBudget.valid(mark(base,12,3,2,2,second.choice().after())));
  var level4=FiftyHuntXpNativeTest.m(4,6,5,1,"EARNED");var third=mark(level4,12,3,4,2,second.choice().after());n(Stage33NineTalentBudget.previous(second,third));n(Stage33NineTalentBudget.base(third,level4,Stage33NineTalentBudget.profileSha(level4),true,book));
  var spent=new FiftyHuntXpPersistentProfile(base.owner(),base.world(),base.deployment(),base.session(),base.claim(),base.terminal(),base.slot(),base.generation(),base.geometry(),base.stage(),base.packset(),base.policy(),base.realm(),base.role(),base.xp(),base.level(),1,List.of(1,0,0,0),base.milestones(),base.revision(),base.previousXp(),base.previousLevel(),1,base.outcome());
  n(spent.valid()&&!Stage33NineTalentBudget.base(first,spent,Stage33NineTalentBudget.profileSha(spent),true,book));
  var talent=AttachmentRegistry.<Stage33NineTalentBudget.Mark>create(class_2960.method_60654(Stage33NineTalentBudget.ID),b->b.persistent(Stage33NineTalentBudget.CODEC).copyOnDeath());
  var profile=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(class_2960.method_60654(FiftyHuntXpNativeSave.ID),b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",base.owner());root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());
  var oldRoot=FiftyHuntXpNativeSave.fixtureRoot(root,base,profile,reg);var sealed=Stage33NineTalentSave.fixture(oldRoot,second,talent,reg);
  n(second.equals(Stage33NineTalentSave.extract(sealed,talent,reg)));n(base.equals(FiftyHuntXpNativeSave.extract(sealed,profile,reg)));
  var folder=Files.createTempDirectory("origins-nine-talent-");var dir=Files.createDirectory(folder.resolve("playerdata")).toRealPath();var file=dir.resolve(base.owner()+".dat");
  var host=new Stage33NineTalentSave.Host(){
   public boolean exactFrozenStarted(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m,FiftyHuntXpPersistentProfile b,String r){return false;}
   public boolean legacyTalentWriterOff(class_3218 w,class_3222 p){return false;}public boolean priorSettled(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark b){return false;}
   public boolean stillFrozen(Stage33NineTalentSave.Ticket t){return true;}public class_2487 witness(class_3218 w,class_3222 p){return null;}public Path playerdata(class_3218 w){return null;}public void quarantine(class_3218 w,class_3222 p,Stage33NineTalentBudget.Mark m){}
  };
  var ticket=new Stage33NineTalentSave.Ticket(second,base,root,dir,reg,Thread.currentThread(),105);var worker=Executors.newSingleThreadExecutor();
  try{try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
   n(Stage33NineTalentSave.readback(ticket,talent,profile,book,host)==null);
   var proof=worker.submit(()->Stage33NineTalentSave.readback(ticket,talent,profile,book,host)).get();n(proof!=null&&second.equals(proof.mark())&&proof.committedTick()==105);
   var key=new SecretKeySpec("t".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");n(Stage33NineTalentSave.seal(proof,key).length==32);
   var changed=sealed.method_10553();changed.method_10569("SelectedItemSlot",1);try(var out=Files.newOutputStream(file)){class_2507.method_10634(changed,out);}
   n(worker.submit(()->Stage33NineTalentSave.readback(ticket,talent,profile,book,host)).get()==null);
   n(Stage33NineTalentSave.candidate(false,null,null,null,null).begin(null,null,null)==null);
   try{Stage33NineTalentSave.candidate(true,host,talent,profile,book);throw new AssertionError("mount");}catch(IllegalStateException expected){cases++;}
  }finally{worker.shutdownNow();Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(folder);}
  raw[0]^=1;try{new Stage33NineTalentBudget.Book(raw);throw new AssertionError("changed tree");}catch(IllegalArgumentException expected){cases++;}
  System.out.println("Nine talent plan="+new String(Stage33NineTalentBudget.wire(second,null),java.nio.charset.StandardCharsets.US_ASCII));
  System.out.println("PASS "+cases+" native nine-talent exact choices, budget, legacy exclusivity, actual detached same-file codec and inventory conservation; no mount");
 }
}
