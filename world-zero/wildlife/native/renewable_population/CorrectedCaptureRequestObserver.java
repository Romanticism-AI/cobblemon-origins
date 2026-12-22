package origins.nativeproof;
import java.util.*;
import java.lang.reflect.Field;
import javax.crypto.SecretKey;
import com.mojang.brigadier.context.CommandContext;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
/** Actual player-side capture encounter request, no ball debit, owner fence
 * or spawn mutation here. Only original authenticated native plain packet
 * at exactly one reviewed observer stance can ask independent stock worker. */
public final class CorrectedCaptureRequestObserver implements AutoCloseable {
 public static final String COMMAND="origins_capture",DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-PLAYER-REQUEST-V1";
 public static final String MODE_UNIT="000b351d1d7b0acd3c4f4159873bcbf2039cc572b4fcd9cf0de4bf3de79ec567";
 public interface Mounted{}
 public interface Host{
  boolean current(CorrectedOriginScope scope,MinecraftServer server,class_3218 world,long tick);
  CorrectedCaptureControlFrame control(CorrectedOriginScope scope,long tick);
  CorrectedCaptureSpawnHost.Gate gate(CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog.Site site,class_3222 actor,long tick);
  boolean request(Request exact);
 }
 public static final class Request {
  private final Map<String,Object> fields;private final byte[] signer;
  private Request(CorrectedOriginScope scope,Choice q,UUID id,long tick,SecretKey key){
   var a=q.actor();var site=q.site();var g=q.gate();fields=Map.ofEntries(Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(scope)),Map.entry("slot",site.slot()),Map.entry("generation",q.generation()),Map.entry("actor",FiftyRegionalAdmission.hex(a.method_5667())),Map.entry("session",FiftyRegionalAdmission.hex(q.session().comp_1085())),Map.entry("request",FiftyRegionalAdmission.hex(id)),Map.entry("selected",q.selected()),Map.entry("ballCount",q.count()),Map.entry("unitFingerprint",q.fingerprint()),Map.entry("ballItem","cobblemon:poke_ball"),Map.entry("observed",tick),Map.entry("profileProofSha",g.profileProofSha()),Map.entry("authProofSha",g.authProofSha()),Map.entry("regionalProofSha",g.regionalProofSha()),Map.entry("characterLevel",g.characterLevel()),Map.entry("regionalMilestoneLevel",g.regionalMilestoneLevel()));signer=key.getEncoded().clone();
  }
  public Map<String,Object> fields(){return fields;}public byte[] payload(){return FiftyRegionalAdmission.canonical(List.of(DOMAIN,fields));}
  public byte[] seal(SecretKey key)throws Exception{if(!ModeCaptureSpawnProof.key(key)||!java.security.MessageDigest.isEqual(signer,key.getEncoded()))throw new IllegalArgumentException("exact native capture request signer");return ModeCaptureSpawnProof.mac(key,payload());}
 }
 private record Choice(CorrectedOrdinarySiteCatalog.Site site,long generation,CorrectedCaptureSpawnHost.Gate gate,class_3222 actor,class_3244 handler,class_2535 channel,class_7822 session,class_1799 selectedStack,int selected,int count,String fingerprint){}
 private record Pending(Choice choice,class_7472 packet,long tick,int serverTick){}
 private static CorrectedCaptureRequestObserver active;private static boolean mountedOnce;
 private final MinecraftServer server;private final class_3218 world;private final CorrectedOriginScope scope;private final CorrectedOrdinarySiteCatalog catalog;private final SecretKey key;private final Host host;private final Field transport;
 private final Map<UUID,Long> debounced=new HashMap<>();private final Map<UUID,Request> issued=new HashMap<>();private Pending pending;private boolean closed;
 private CorrectedCaptureRequestObserver(MinecraftServer s,class_3218 w,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog c,SecretKey key,Host h,Field transport){server=s;world=w;this.scope=scope;catalog=c;this.key=key;host=h;this.transport=transport;}
 public static synchronized CorrectedCaptureRequestObserver arm(boolean explicit,MinecraftServer server,class_3218 world,CorrectedOriginScope scope,CorrectedOrdinarySiteCatalog catalog,SecretKey key,String keyPin,Host host){
  try{if(!explicit||mountedOnce||active!=null||server==null||world==null||scope==null||!scope.exact()||catalog==null||catalog.slots().size()!=40||host==null||!FiftyRegionalAdmission.runtime(server,world)||server.method_3788()!=0||!Mounted.class.isAssignableFrom(class_3244.class)||!ModeCaptureSpawnProof.key(key)||!ModeCaptureSpawnProof.serial(key.getEncoded()).equals(keyPin)||!host.current(scope,server,world,world.method_8510()))return null;
   var f=class_8609.class.getDeclaredField("field_45013");if(f.getType()!=class_2535.class||!f.trySetAccessible())return null;var x=new CorrectedCaptureRequestObserver(server,world,scope,catalog,key,host,f);var dispatcher=server.method_3734().method_9235();if(dispatcher.getRoot().getChild(COMMAND)!=null)return null;
   dispatcher.register(class_2170.method_9247(COMMAND).requires(x::available).executes(x::execute));mountedOnce=true;active=x;return x;
  }catch(Exception|LinkageError denied){return null;}
 }
 private boolean live(){return !closed&&active==this&&server.method_18854()&&FiftyRegionalAdmission.runtime(server,world)&&host.current(scope,server,world,world.method_8510());}
 private boolean available(class_2168 src){try{return live()&&src!=null&&src.method_9211()==server&&src.method_9225()==world&&src.method_9228() instanceof class_3222 p&&p.field_13987!=null&&p.method_45163()!=null&&FiftyRegionalAdmission.actor(server,world,p,p.method_45163(),(class_2535)transport.get(p.field_13987));}catch(Exception denied){return false;}}
 private Choice choice(class_3222 p)throws Exception{
  if(!live()||p==null||p.field_13987==null||p.method_45163()==null||CorrectedCaptureSpawnHost.knownActor(server,p))return null;
  long t=world.method_8510();if(debounced.getOrDefault(p.method_5667(),Long.MIN_VALUE)>t-80)return null;var h=p.field_13987;var ses=p.method_45163();var ch=(class_2535)transport.get(h);
  if(!FiftyRegionalAdmission.actor(server,world,p,ses,ch))return null;var inv=p.method_31548();int selected=inv.field_7545;if(selected<0||selected>8)return null;var stack=inv.method_5438(selected);String f=CorrectedCaptureBallFingerprint.fingerprint(stack,world.method_30349());if(!MODE_UNIT.equals(f)||stack.method_7947()<1)return null;
  var frame=host.control(scope,t);if(frame==null||!frame.current(scope,t))return null;Choice chosen=null;
  for(var slot:catalog.slots()){
   var site=catalog.site(slot);long gen=frame.nextGeneration(scope,slot,t);if(gen<1||!site.day(Math.floorMod(world.method_8532(),24000))||Math.abs(p.method_23317()-site.ox()-.5)>1.25||Math.abs(p.method_23318()-site.oy())>.5||Math.abs(p.method_23321()-site.oz()-.5)>1.25)continue;
   var g=host.gate(scope,site,p,t);if(g==null||g.characterLevel()<site.level()||g.characterLevel()>10||g.regionalMilestoneLevel()<site.regionalFloor()||!FiftyRegionalAdmission.digest(g.profileProofSha())||!FiftyRegionalAdmission.digest(g.authProofSha())||!FiftyRegionalAdmission.digest(g.regionalProofSha()))continue;
   if(chosen!=null)return null;chosen=new Choice(site,gen,g,p,h,ch,ses,stack,selected,stack.method_7947(),f);
  }
  return chosen;
 }
 private static boolean stack(String merged){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->CorrectedGuardianClassObserver.exactCaller(f.skip(2).limit(3).toList(),merged));}
 public static void head(class_3244 handler,class_7472 packet){
  var x=active;if(x==null||packet==null||handler==null||!COMMAND.equals(packet.comp_808())||!x.server.method_18854())return;
  if(!stack("origins$guardianPlainHead")){x.close();return;}try{if(x.pending!=null){x.close();return;}var p=handler.method_32311();var c=x.choice(p);if(c!=null&&c.handler()==handler)x.pending=new Pending(c,packet,x.world.method_8510(),x.server.method_3780());else if(p!=null&&p.field_13987==handler&&x.available(p.method_5671()))p.method_7353(class_2561.method_43470("Stand at an available capture observation point with a plain Poké Ball selected. If an encounter was requested, wait for it to be ready."),true);}catch(Exception denied){x.close();}
 }
 public static void tail(class_3244 handler,class_7472 packet){var x=active;if(x==null||packet==null||handler==null||!COMMAND.equals(packet.comp_808())||!x.server.method_18854())return;if(!stack("origins$guardianPlainTail")){x.close();return;}if(x.pending!=null&&x.pending.packet()==packet&&x.pending.choice().handler()==handler)x.pending=null;}
 private int execute(CommandContext<class_2168> cmd){
  if(!live()||pending==null||cmd==null)return 0;var p=pending;pending=null;var old=p.choice();var actor=old.actor();
  try{var source=cmd.getSource();var now=world.method_8510();if(source.method_9211()!=server||source.method_9225()!=world||source.method_9228()!=actor||!COMMAND.equals(cmd.getInput())||!COMMAND.equals(p.packet().comp_808())||now!=p.tick()||server.method_3780()!=p.serverTick())return 0;
   var q=choice(actor);if(q==null||q.site()!=old.site()||q.generation()!=old.generation()||!q.gate().equals(old.gate())||q.handler()!=old.handler()||q.channel()!=old.channel()||q.session()!=old.session()||q.selectedStack()!=old.selectedStack()||q.selected()!=old.selected()||q.count()!=old.count()||!q.fingerprint().equals(old.fingerprint()))return 0;
   long t=world.method_8510();debounced.entrySet().removeIf(e->t-e.getValue()>1200);issued.entrySet().removeIf(e->t-(Long)e.getValue().fields().get("observed")>80);if(debounced.size()>=200&&!debounced.containsKey(actor.method_5667()))return 0;
   var request=new Request(scope,q,UUID.randomUUID(),t,key);if(!host.request(request))return 0;debounced.put(actor.method_5667(),t);issued.put(actor.method_5667(),request);actor.method_7353(class_2561.method_43470("Capture encounter requested. Stay on the observation path with your Poké Ball selected."),true);return 1;
  }catch(Exception|LinkageError denied){return 0;}
 }
 public boolean exactAck(CorrectedCaptureRequestAck ack,class_3222 actor,long now){return live()&&ack!=null&&actor!=null&&ack.actor().equals(actor.method_5667())&&actor.method_45163()!=null&&ack.session().equals(actor.method_45163().comp_1085())&&ack.matches(issued.get(actor.method_5667()),now);}
 public boolean consumeAck(CorrectedCaptureRequestAck ack,class_3222 actor,long now){if(!exactAck(ack,actor,now))return false;return issued.remove(actor.method_5667())!=null;}
 @Override public void close(){if(server.method_18854()){closed=true;pending=null;active=null;debounced.clear();issued.clear();}}
}
