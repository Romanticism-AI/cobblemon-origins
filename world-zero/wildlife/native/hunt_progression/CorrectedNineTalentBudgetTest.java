package origins.huntxp;
import java.nio.file.*;
import java.util.*;
import java.util.concurrent.*;
import javax.crypto.spec.SecretKeySpec;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.minecraft.*;
final class CorrectedNineTalentBudgetTest{
 static int cases;static void n(boolean ok){if(!ok)throw new AssertionError("nine-talent case "+cases);cases++;}
 static UUID u(int i){return new UUID(0,i);}
 static CorrectedNineTalentBudget.Mark mark(FiftyHuntXpPersistentProfile p,int nonce,long revision,int node,int branch,List<Integer> before){
  var after=new ArrayList<>(before);if(node>=2&&node<=10)after.set(node-2,branch);
  return new CorrectedNineTalentBudget.Mark(new CorrectedNineTalentBudget.Scope(p.owner(),p.world(),p.deployment(),u(3),u(nonce),p.stage(),p.geometry(),p.packset(),CorrectedNineTalentBudget.TREE),
   new CorrectedNineTalentBudget.Choice(p.role(),p.xp(),p.level(),p.revision(),CorrectedNineTalentBudget.profileSha(p),revision,100+revision,node,branch,before,after));
 }
 public static void main(String[] args)throws Exception{
  class_155.method_36208();class_2966.method_12851();var reg=class_7887.method_46817();
  var raw=Files.readAllBytes(Path.of(args[0]));var book=new CorrectedNineTalentBudget.Book(raw);
  for(int role=1;role<=6;role++)for(int node=2;node<=10;node++)for(int branch=1;branch<=2;branch++)n(book.accepts(role,node,branch));
  n(book.accepts(6,2,1));n(!book.accepts(1,1,1));
  for(int role=1;role<=6;role++)for(int node=2;node<=10;node++)for(int branch=1;branch<=2;branch++){
   var choices=new ArrayList<>(CorrectedNineTalentBudget.EMPTY);var pre=CorrectedNineTalentBudget.PRE.get(node);
   while(pre!=null){choices.set(pre-2,1);pre=CorrectedNineTalentBudget.PRE.get(pre);}
   var view=new CorrectedNineTalentMenu.View(role,10,2,choices);int code=role*100+node*2+branch-1;
   n(CorrectedNineTalentMenu.select(view,code,2,book)!=null);n(CorrectedNineTalentMenu.select(view,code,1,book)==null);
  }
  n(CorrectedNineTalentMenu.candidate(false,null,null,null,null).request(null,null,604,0)==null);
  var base=new FiftyHuntXpPersistentProfile(u(1),u(2),u(4),u(3),"a".repeat(64),"b".repeat(64),"migration/selected-scope",1,CorrectedNineTalentBudget.GEOMETRY,CorrectedNineTalentBudget.STAGE,CorrectedNineTalentBudget.PACKSET,FiftyHuntXpPersistentProfile.POLICY,3,6,3,3,2,List.of(0,0,0,0),0,1,3,3,2,"SCOPE_MIGRATION");n(CorrectedNineTalentBudget.profileSha(base).equals(DungeonRewardCommitWire.profileSha(base)));var first=mark(base,10,1,2,1,CorrectedNineTalentBudget.EMPTY);
  n(CorrectedNineTalentBudget.valid(first)&&CorrectedNineTalentBudget.previous(null,first));n(CorrectedNineTalentBudget.base(first,base,CorrectedNineTalentBudget.profileSha(base),true,book));n(!CorrectedNineTalentBudget.base(first,base,"a".repeat(64),true,book));n(!CorrectedNineTalentBudget.base(first,base,CorrectedNineTalentBudget.profileSha(base),false,book));
  n(!CorrectedNineTalentBudget.valid(mark(base,11,1,3,2,CorrectedNineTalentBudget.EMPTY)));n(!CorrectedNineTalentBudget.valid(mark(base,11,1,4,2,CorrectedNineTalentBudget.EMPTY)));
  var second=mark(base,11,2,3,2,first.choice().after());n(CorrectedNineTalentBudget.previous(first,second));n(CorrectedNineTalentBudget.remaining(second.choice().after(),3)==0);n(!CorrectedNineTalentBudget.previous(second,second));n(!CorrectedNineTalentBudget.valid(mark(base,12,3,2,2,second.choice().after())));
  var planScope=second.scope();var plan=new origins.qa.lifecycle.CorrectedOwnerPermit.Plan(planScope.stage(),planScope.geometry(),planScope.packset(),planScope.world(),planScope.deployment(),planScope.owner(),planScope.session(),planScope.nonce(),"TALENT",29,second.choice().tick(),second.choice().tick()+40,CorrectedNineTalentBudget.sha(CorrectedNineTalentBudget.wire(second,null)));
  n(CorrectedNineTalentRuntime.matches(second,plan));n(!CorrectedNineTalentRuntime.matches(first,plan));
  n(CorrectedNineTalentRuntime.commonReceipt(new byte[]{1,2},new byte[]{3,4}).equals("82e4be8b30074e6d101ac96288a5857ae65574905fd78b8faacb000f1fea28fa"));
  var spent=new FiftyHuntXpPersistentProfile(base.owner(),base.world(),base.deployment(),base.session(),base.claim(),base.terminal(),base.slot(),base.generation(),base.geometry(),base.stage(),base.packset(),base.policy(),base.realm(),base.role(),base.xp(),base.level(),1,List.of(1,0,0,0),base.milestones(),base.revision(),base.previousXp(),base.previousLevel(),1,base.outcome());
  n(!CorrectedNineTalentBudget.base(first,spent,CorrectedNineTalentBudget.profileSha(spent),true,book));
  var talent=AttachmentRegistry.<CorrectedNineTalentBudget.Mark>create(class_2960.method_60654(CorrectedNineTalentBudget.ID),b->b.persistent(CorrectedNineTalentBudget.CODEC).copyOnDeath());
  var profile=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(class_2960.method_60654(FiftyHuntXpNativeSave.ID),b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
  var root=new class_2487();root.method_10569("DataVersion",3955);root.method_25927("UUID",base.owner());root.method_10569("SelectedItemSlot",0);root.method_10566("Inventory",new class_2499());
  var oldRoot=FiftyHuntXpNativeSave.fixtureRoot(root,base,profile,reg);var sealed=CorrectedNineTalentSave.fixture(oldRoot,second,talent,reg);
  n(second.equals(CorrectedNineTalentSave.extract(sealed,talent,reg)));n(base.equals(FiftyHuntXpNativeSave.extract(sealed,profile,reg)));
  var folder=Files.createTempDirectory("origins-nine-talent-");var dir=Files.createDirectory(folder.resolve("playerdata")).toRealPath();var file=dir.resolve(base.owner()+".dat");
  var host=new CorrectedNineTalentSave.Host(){
   public boolean independentlyExactCurrentProfile(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m,FiftyHuntXpPersistentProfile b){return false;}
   public boolean legacyTalentWriterOff(class_3218 w,class_3222 p){return false;}public boolean priorSettled(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark b){return false;}
   public boolean stillFrozen(CorrectedNineTalentSave.Ticket t){return true;}public class_2487 witness(class_3218 w,class_3222 p){return null;}public Path playerdata(class_3218 w){return null;}public void quarantine(class_3218 w,class_3222 p,CorrectedNineTalentBudget.Mark m){}
  };
  var ticket=new CorrectedNineTalentSave.Ticket(second,base,oldRoot,dir,reg,Thread.currentThread(),105,null);var worker=Executors.newSingleThreadExecutor();
  try{try(var out=Files.newOutputStream(file)){class_2507.method_10634(sealed,out);}
   n(CorrectedNineTalentSave.readback(ticket,talent,profile,book,host)==null);
   var proof=worker.submit(()->CorrectedNineTalentSave.readback(ticket,talent,profile,book,host)).get();n(proof!=null&&second.equals(proof.mark())&&proof.committedTick()==105);
   var key=new SecretKeySpec("t".repeat(32).getBytes(java.nio.charset.StandardCharsets.US_ASCII),"HmacSHA256");n(CorrectedNineTalentSave.seal(proof,key).length==32);
   var changed=sealed.method_10553();changed.method_10569("SelectedItemSlot",1);try(var out=Files.newOutputStream(file)){class_2507.method_10634(changed,out);}
   n(worker.submit(()->CorrectedNineTalentSave.readback(ticket,talent,profile,book,host)).get()==null);
   n(CorrectedNineTalentSave.candidate(false,null,null,null,null,null).begin(null,null,null)==null);
   try{CorrectedNineTalentSave.candidate(true,null,host,talent,profile,book);throw new AssertionError("mount");}catch(IllegalStateException expected){cases++;}
  }finally{worker.shutdownNow();Files.deleteIfExists(file);Files.deleteIfExists(dir);Files.deleteIfExists(folder);}
  raw[0]^=1;try{new CorrectedNineTalentBudget.Book(raw);throw new AssertionError("changed tree");}catch(IllegalArgumentException expected){cases++;}
  System.out.println("Nine talent plan="+new String(CorrectedNineTalentBudget.wire(second,null),java.nio.charset.StandardCharsets.US_ASCII));
  System.out.println("PASS "+cases+" corrected native nine-talent exact choices, budget, legacy exclusivity, actual detached same-file codec and inventory conservation; no mount");
 }
}
