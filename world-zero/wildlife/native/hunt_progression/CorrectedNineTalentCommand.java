package origins.huntxp;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Request-only vanilla-compatible native command. Actor, role, XP, scope
 * and current choices come from independently admitted native proof, never
 * from user-supplied arguments. Command cannot save or spend directly. */
final class CorrectedNineTalentCommand{
 static final String NAME="originstalents";
 interface Access<S>{
  boolean available(S source);
  CorrectedNineTalentMenu.View current(S source);
  boolean enqueue(S source,int node,int branch,long revision);
  void message(S source,String value);
  default void option(S source,String value,int node,int branch,long revision,boolean selectable){message(source,value);}
 }
 interface NativeHost{
  boolean directAuthenticatedCommand(class_2168 src,class_3222 p);
  default boolean takeChoice(class_2168 src,class_3222 p,int node,int branch,long revision){return false;}
 }
 static <S> void install(CommandDispatcher<S> d,Access<S> a,CorrectedNineTalentBudget.Book book){
  if(d==null||a==null||book==null||d.getRoot().getChild(NAME)!=null)throw new IllegalArgumentException("exclusive corrected talent command");
  var root=LiteralArgumentBuilder.<S>literal(NAME).requires(a::available).executes(c->show(a,c.getSource(),book));
  root.then(LiteralArgumentBuilder.<S>literal("show").executes(c->show(a,c.getSource(),book)));
  root.then(LiteralArgumentBuilder.<S>literal("choose").then(RequiredArgumentBuilder.<S,Integer>argument("level",IntegerArgumentType.integer(2,10)).then(RequiredArgumentBuilder.<S,Integer>argument("branch",IntegerArgumentType.integer(1,2)).then(RequiredArgumentBuilder.<S,Integer>argument("revision",IntegerArgumentType.integer(0,9)).executes(c->choose(a,c.getSource(),IntegerArgumentType.getInteger(c,"level"),IntegerArgumentType.getInteger(c,"branch"),IntegerArgumentType.getInteger(c,"revision"),book))))));
  d.register(root);
 }
 static <S> int show(Access<S> a,S src,CorrectedNineTalentBudget.Book book){
  if(!a.available(src))return 0;var v=a.current(src);if(v==null||v.role()<1||v.role()>6||v.available()<0){a.message(src,"Talents are unavailable until your current character profile is verified.");return 0;}
  a.message(src,CorrectedNineTalentBudget.ROLES.get(v.role()-1)+" · Level "+v.level()+" · "+v.available()+(v.spendAllowed()?" available points":" earned points · preview until first dungeon reward is verified"));
  for(int node=2;node<=10;node++){
   int selected=v.choices().get(node-2);String lock=!v.spendAllowed()?"awaiting first verified dungeon reward":node>v.level()?"locked until Level "+node:selected>0?"chosen":v.available()==0?"no points":CorrectedNineTalentBudget.PRE.containsKey(node)&&v.choices().get(CorrectedNineTalentBudget.PRE.get(node)-2)==0?"requires Level "+CorrectedNineTalentBudget.PRE.get(node)+" choice":"available";
   a.message(src,"Level "+node+" · "+lock);for(int b=1;b<=2;b++){var o=book.option(v.role(),node,b);if(o==null)return 0;a.option(src,(selected==b?"[Selected] ":"")+"["+b+"] "+o.name()+" · "+o.effect(),node,b,v.revision(),lock.equals("available"));}
  }
  if(v.spendAllowed())a.message(src,"Choose: /"+NAME+" choose <level> <branch> "+v.revision()+" (current revision)");
  return 1;
 }
 static <S> int choose(Access<S> a,S src,int node,int branch,int rev,CorrectedNineTalentBudget.Book book){
  if(!a.available(src))return 0;var v=a.current(src);
  if(v==null||CorrectedNineTalentMenu.select(v,v.role()*100+node*2+branch-1,rev,book)==null){a.message(src,"Choice unavailable or character changed. Use /"+NAME+" show.");return 0;}
  if(!a.enqueue(src,node,branch,rev)){a.message(src,"No change made. Reopen the talent tree when verification finishes.");return 0;}
  a.message(src,"Choice requested. Wait for saved confirmation.");return 1;
 }
 static class_2561 choiceText(String value,int node,int branch,long revision,boolean selectable){
  var label=class_2561.method_43470(value);
  if(!selectable||node<2||node>10||branch<1||branch>2||revision<0||revision>9)return label;
  String cmd="/"+NAME+" choose "+node+" "+branch+" "+revision;
  var link=class_2561.method_43470(" [Choose]").method_10862(class_2583.field_24360.method_36139(0x80df9b).method_10958(new class_2558(class_2558.class_2559.field_11750,cmd)));
  return label.method_10852(link);
 }
 static boolean nativeInstall(MinecraftServer server,CorrectedWoodlandRuntimeComposition.Token token,CorrectedNativeOwnerFence fence,CorrectedNineTalentRuntime runtime,NativeHost host,CorrectedNineTalentBudget.Book book){
  if(server==null||token==null||fence==null||runtime==null||host==null||!token.current(server,fence.scope()))return false;
  var dispatcher=server.method_3734().method_9235();if(dispatcher.getRoot().getChild(NAME)!=null)return false;
  install(dispatcher,new Access<class_2168>(){
   private class_3222 exact(class_2168 src){if(src==null||src.method_9211()!=server||!token.current(server,fence.scope()))return null;var p=src.method_44023();return p!=null&&p.method_5805()&&p.method_37908()==src.method_9225()&&server.method_3760().method_14602(p.method_5667())==p&&host.directAuthenticatedCommand(src,p)?p:null;}
   public boolean available(class_2168 s){return exact(s)!=null;}
   public CorrectedNineTalentMenu.View current(class_2168 s){var p=exact(s);return p==null?null:runtime.view(p);}
   public boolean enqueue(class_2168 s,int node,int branch,long rev){var p=exact(s);if(p==null)return false;var v=runtime.view(p);if(v==null||!host.takeChoice(s,p,node,branch,rev))return false;try{return runtime.request(p,v.role()*100+node*2+branch-1,rev);}catch(Exception|LinkageError refused){return false;}}
   public void message(class_2168 s,String value){if(exact(s)!=null)s.method_9226(()->class_2561.method_43470(value),false);}
   public void option(class_2168 s,String value,int node,int branch,long revision,boolean selectable){if(exact(s)!=null)s.method_9226(()->choiceText(value,node,branch,revision,selectable),false);}
  },book);return true;
 }
}
