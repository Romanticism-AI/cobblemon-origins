package origins.equipment;
import java.util.*;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
final class CorrectedGearCraftCommandTest{
 static int checks;static void need(boolean b){checks++;if(!b)throw new AssertionError("corrected craft command "+checks);}
 static final class Host implements CorrectedGearCraftCommand.Access<String>{
  boolean allowed=true;String slug;int min;int calls;Stage33GearCommand.Result result=Stage33GearCommand.Result.QUEUED;final List<String> feedback=new ArrayList<>();
  public boolean atCourt(String source){return allowed&&"player".equals(source);}
  public List<CorrectedGearCraftCommand.Recipe> recipes(String source){return List.of(new CorrectedGearCraftCommand.Recipe("frostpine_quilted_vest","Frostpine Quilted Vest","Artisan",1,2,"frostpine_timber",3,"origins:drop_f002_soft_down"));}
  public Stage33GearCommand.Result request(String source,String s,int q){slug=s;min=q;calls++;return result;}
  public void feedback(String source,String m){feedback.add(m);}
 }
 public static void main(String[] args)throws Exception{
  var host=new Host();var d=new CommandDispatcher<String>();var root=d.register(LiteralArgumentBuilder.<String>literal("originsgear"));CorrectedGearCraftCommand.add(root,host);
  need(d.execute("originsgear recipes","player")==1&&host.feedback.stream().anyMatch(s->s.contains("artisan 1")));need(d.execute("originsgear recipes artisan 1","player")==1&&host.feedback.stream().anyMatch(s->s.contains("Frostpine Quilted Vest")));
  need(d.execute("originsgear craft frostpine_quilted_vest 2","player")==1&&host.calls==1&&host.min==2&&host.slug.equals("frostpine_quilted_vest")&&host.feedback.getLast().contains("requested"));
  need(d.execute("originsgear craft invalid-slug 2","player")==0&&host.calls==1);
  for(String cmd:List.of("originsgear craft frostpine_quilted_vest 0","originsgear craft frostpine_quilted_vest 4","originsgear craft frostpine_quilted_vest 1 extra")){try{d.execute(cmd,"player");throw new AssertionError("invalid request");}catch(com.mojang.brigadier.exceptions.CommandSyntaxException ok){checks++;}}
  host.result=Stage33GearCommand.Result.BUSY;need(d.execute("originsgear craft frostpine_quilted_vest 1","player")==0&&host.feedback.getLast().contains("verified"));
  host.allowed=false;try{d.execute("originsgear craft frostpine_quilted_vest 1","player");throw new AssertionError("absent court");}catch(com.mojang.brigadier.exceptions.CommandSyntaxException ok){checks++;}
  need(host.calls==2);var c=CorrectedGearCraftCourt.Court.ARTICUNO;need(CorrectedGearCraftCourt.near(c,c.x+.5,c.y+1,c.z+.5)&&CorrectedGearCraftCourt.near(c,c.x+3.5,c.y+1,c.z+.5)&&!CorrectedGearCraftCourt.near(c,c.x+3.501,c.y+1,c.z+.5)&&!CorrectedGearCraftCourt.near(c,Double.NaN,c.y+1,c.z+.5));
  System.out.println("PASS "+checks+" corrected basic gear craft command / native court boundary checks; no runtime activation");
 }
}
