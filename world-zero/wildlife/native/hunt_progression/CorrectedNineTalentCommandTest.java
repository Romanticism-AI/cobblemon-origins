package origins.huntxp;
import com.mojang.brigadier.CommandDispatcher;
import java.nio.file.*;
import java.util.*;
final class CorrectedNineTalentCommandTest{
 static int count;static void need(boolean b){if(!b)throw new AssertionError("command "+count);count++;}
 public static void main(String[] args)throws Exception{
  var book=new CorrectedNineTalentBudget.Book(Files.readAllBytes(Path.of(args[0])));var d=new CommandDispatcher<String>();var msg=new ArrayList<String>();int[] requests={0};
  var a=new CorrectedNineTalentCommand.Access<String>(){
   public boolean available(String s){return "owner".equals(s);}
   public CorrectedNineTalentMenu.View current(String s){return available(s)?new CorrectedNineTalentMenu.View(6,3,0,CorrectedNineTalentBudget.EMPTY):null;}
   public boolean enqueue(String s,int lv,int branch,long rev){requests[0]++;return available(s)&&lv==2&&branch==1&&rev==0;}
   public void message(String s,String v){msg.add(v);}
  };
  CorrectedNineTalentCommand.install(d,a,book);need(d.execute("originstalents show","owner")==1);need(msg.stream().anyMatch(x->x.contains("Guardian · Level 3")));need(msg.stream().anyMatch(x->x.contains("Level 3 · requires Level 2 choice")));need(msg.stream().anyMatch(x->x.contains("Level 10 · locked")));
  need(d.execute("originstalents choose 3 1 0","owner")==0);need(d.execute("originstalents choose 2 1 1","owner")==0);need(requests[0]==0);
  need(d.execute("originstalents choose 2 1 0","owner")==1&&requests[0]==1);
  try{d.execute("originstalents choose 2 1 0","foreign");throw new AssertionError();}catch(com.mojang.brigadier.exceptions.CommandSyntaxException expected){count++;}
  var clicked=CorrectedNineTalentCommand.choiceText("Guardian",2,1,3,true);
  need(clicked.method_10855().size()==1&&clicked.method_10855().get(0).method_10866().method_10970().method_10844().equals("/originstalents choose 2 1 3"));
  need(CorrectedNineTalentCommand.choiceText("Locked",10,1,3,false).method_10855().isEmpty());
  System.out.println("PASS "+count+" corrected talent command grammar, exact earned role and revision, no direct mutation");
 }
}
