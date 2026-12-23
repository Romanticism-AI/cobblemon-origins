package origins.workshop;
import java.util.*;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.CorrectedWoodlandRuntimeComposition;
import origins.qa.lifecycle.CorrectedLiveOwnerFenceHost;
/** Actual player-only original plain packet command. Existing typed native
 * court/earned custody gates still own authorization. No console, selector,
 * execute alias, command block, synthetic profile or direct item grant. */
public final class CorrectedProfessionCommandIngress implements AutoCloseable{
 public interface Mounted{}
 private static final String NAME="origins_profession";
 private record Action(String lane,String recipe,int realm,int grade,boolean option){}
 private static final Map<String,Action> ACTIONS=actions();
 private static Map<String,Action> actions(){var a=new TreeMap<String,Action>();a.put(NAME,new Action("help","",0,0,false));a.put(NAME+" help",a.get(NAME));a.put(NAME+" starter",new Action("starter","",0,0,false));a.put(NAME+" first_repair_kit",new Action("first_repair_kit","",0,0,false));
  for(String k:List.of("stormfern_wrap","blackglass_rivet","cistern_fitting"))for(int g=1;g<=3;g++)a.put(NAME+" craft "+k+" "+g,new Action("workshop",k,0,g,false));
  for(int k:CorrectedCookPaidReceipt.RECIPES.keySet())a.put(NAME+" cook "+WorkshopAdmission.Realm.values()[k/10-1].key+" "+k%10,new Action("cook","",k/10,k%10,false));
  for(int k:CorrectedAlchemyPaidReceipt.RECIPES.keySet())a.put(NAME+" alchemy "+WorkshopAdmission.Realm.values()[k/10-1].key+" "+k%10,new Action("alchemy","",k/10,k%10,false));
  for(int g=1;g<=2;g++)a.put(NAME+" salve "+g,new Action("salve","",1,g,false));
  a.put(NAME+" frostiron issue",new Action("frostiron","issue",1,1,false));
  for(int g=1;g<=3;g++){for(String k:List.of("smelt","repair"))a.put(NAME+" frostiron "+k+" "+g,new Action("frostiron",k,1,g,false));a.put(NAME+" brace "+g,new Action("brace","",1,g,false));a.put(NAME+" repair_kit "+g,new Action("recurring","",0,g,true));a.put(NAME+" repair "+g,new Action("recurring","",0,g,false));}
  return Map.copyOf(a);
 }
 public static boolean match(String command){return command!=null&&ACTIONS.containsKey(command);}
 private static CorrectedProfessionCommandIngress ACTIVE;private static boolean mounted;
 private record Pending(class_3222 actor,class_7822 session,class_3244 handler,class_7472 packet,String literal,Action action,long tick,int callback){}
 private final MinecraftServer server;private final class_3218 world;private final CorrectedProfessionEconomyUnit unit;private final CorrectedWoodlandRuntimeComposition.Token token;private Pending pending;private boolean closed;
 private CorrectedProfessionCommandIngress(MinecraftServer s,class_3218 w,CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token t){server=s;world=w;this.unit=unit;token=t;}
 static synchronized CorrectedProfessionCommandIngress arm(MinecraftServer s,class_3218 w,CorrectedProfessionEconomyUnit unit,CorrectedWoodlandRuntimeComposition.Token t){
  if(s==null||w==null||unit==null||t==null||!s.method_18854()||s.method_3788()!=0||mounted||ACTIVE!=null||!Mounted.class.isAssignableFrom(class_3244.class))return null;
  try{var d=s.method_3734().method_9235();if(d.getRoot().getChild(NAME)!=null)return null;var x=new CorrectedProfessionCommandIngress(s,w,unit,t);var root=branch(NAME,NAME,x::execute).requires(x::visible);
   d.register(root);mounted=true;ACTIVE=x;return x;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 static LiteralArgumentBuilder<class_2168> branch(String token,String path,java.util.function.BiFunction<CommandContext<class_2168>,String,Integer> callback){var node=class_2170.method_9247(token);if(ACTIONS.containsKey(path))node.executes(c->callback.apply(c,path));var next=new TreeSet<String>();for(String k:ACTIONS.keySet())if(k.startsWith(path+" ")){String rest=k.substring(path.length()+1);int cut=rest.indexOf(' ');next.add(cut<0?rest:rest.substring(0,cut));}for(String n:next)node.then(branch(n,path+" "+n,callback));return node;}
 private boolean live(){return !closed&&ACTIVE==this&&server.method_18854()&&world.method_8503()==server&&unit.activated(token);}
 private boolean visible(class_2168 s){return live()&&s!=null&&s.method_9211()==server&&s.method_9225()==world&&s.method_9228() instanceof class_3222 p&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,world,p);}
 private static boolean stack(String merged){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->{var a=f.skip(2).limit(3).toList();if(a.size()!=3)return false;var m=a.get(0);var n=a.get(1);var q=a.get(2);var c=q.getDeclaringClass();return m.getDeclaringClass()==class_3244.class&&m.getMethodName().contains(merged)&&m.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&n.getDeclaringClass()==class_3244.class&&n.getMethodName().equals("method_44356")&&n.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&c.isHidden()&&c.getNestHost()==class_3244.class.getNestHost()&&c.getName().startsWith(class_3244.class.getName()+"$$Lambda")&&q.getMethodName().equals("run")&&q.getDescriptor().equals("()V");});}
 public static void head(class_3244 h,class_7472 packet){var x=ACTIVE;if(x==null||h==null||packet==null||!match(packet.comp_808())||!x.live())return;if(!stack("origins$guardianPlainHead")){x.close();return;}try{if(x.pending!=null){x.close();return;}var p=h.method_32311();Action action=ACTIONS.get(packet.comp_808());if(p==null||p.field_13987!=h||p.method_45163()==null||!x.visible(p.method_5671()))return;x.pending=new Pending(p,p.method_45163(),h,packet,packet.comp_808(),action,x.world.method_8510(),x.server.method_3780());}catch(RuntimeException|LinkageError denied){x.close();}}
 public static void tail(class_3244 h,class_7472 packet){var x=ACTIVE;if(x==null||h==null||packet==null||!match(packet.comp_808())||!x.live())return;if(!stack("origins$guardianPlainTail")){x.close();return;}if(x.pending!=null&&x.pending.packet==packet&&x.pending.handler==h)x.pending=null;}
 private static void message(class_3222 p,String text){p.method_7353(class_2561.method_43470(text),false);}
 private boolean request(class_3222 p,Action a){return switch(a.lane){case "starter"->unit.requestStarterTool(token,p);case "first_repair_kit"->unit.requestStarterRepairKit(token,p);case "workshop"->unit.requestWorkshop(token,p,a.recipe,a.grade);case "cook"->unit.requestCook(token,p,a.realm,a.grade);case "alchemy"->unit.requestAlchemy(token,p,a.realm,a.grade);case "salve"->unit.requestSalve(token,p,a.grade);case "frostiron"->unit.requestFrostiron(token,p,a.recipe,a.grade);case "brace"->unit.requestFrostironBrace(token,p,a.grade);case "recurring"->unit.requestRecurringRepair(token,p,a.option,a.grade,false);default->false;};}
 private int execute(CommandContext<class_2168> c,String literal){var q=pending;pending=null;try{if(!live()||q==null||c==null||!literal.equals(q.literal)||!literal.equals(c.getInput())||!literal.equals(q.packet.comp_808())||q.actor.field_13987!=q.handler||q.actor.method_45163()!=q.session||q.tick!=world.method_8510()||q.callback!=server.method_3780()||c.getSource().method_9228()!=q.actor||!visible(c.getSource()))return 0;
   if(q.action.lane.equals("help")){message(q.actor,"Professions: use /origins_profession starter at your realm's Workshop Court. Strike marked resource nodes with the issued tool. Use Tab after /origins_profession for available actions and exact grades. Keep earned materials in your inventory; repair or craft only at the correct station. Salves are used in the Meltwater field.");return 1;}
   if(!unit.actorReady(q.actor,token)||!request(q.actor,q.action)){message(q.actor,"Profession action unavailable: verify your court, earned materials, tool, grade and current saved character. Nothing was granted.");return 0;}
   message(q.actor,"Profession work requested. Stay in place until saved confirmation.");return 1;
  }catch(RuntimeException|LinkageError denied){return 0;}}
 @Override public void close(){if(server.method_18854()){closed=true;pending=null;if(ACTIVE==this)ACTIVE=null;}}
}
