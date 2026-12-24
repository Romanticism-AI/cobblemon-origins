package origins.equipment;

import java.net.URI;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;

/** Actual corrected PRESENTATION unit: server-native actionbar + optional exact immutable
 * pack offer and actual client-reported status. Neither status nor HUD is visual approval,
 * a registry mount, entitlement, item grant, or client pixel verification. */
public final class CorrectedPresentationCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit{
 public interface StatusMounted{}
 static final String HUD_DOMAIN="origins/corrected-woodland-native-hud/1";
 public enum PackState{NONE,OFFERED,ACCEPTED,DOWNLOADED,CLIENT_REPORTED_LOADED,FAILED}
 public record Offer(String httpsUrl,String sha256,String sha1){}
 public record Status(UUID owner,UUID session,UUID pack,String resourceSha256,long observed,PackState state,boolean downloadedReported){}
 public record ProfileContext(Stage33ClassProfileView profile,Object session,Object admittedSession,Object life,Object combatProfile,Object room){}
 public record Hud(UUID owner,UUID session,String stage,String geometry,String packset,long observed,long revision,String nativeProfileSha,int role,int level,int xp,String realm,String zone,int mana,int maxMana,int stamina,int maxStamina){
  Map<String,Object> fields(){var m=new TreeMap<String,Object>();m.put("owner",owner.toString());m.put("session",session.toString());m.put("stage",stage);m.put("geometry",geometry);m.put("packset",packset);m.put("observed",observed);m.put("revision",revision);m.put("nativeProfileSha",nativeProfileSha);m.put("role",role);m.put("level",level);m.put("xp",xp);m.put("realm",realm);m.put("zone",zone);m.put("mana",mana);m.put("maxMana",maxMana);m.put("stamina",stamina);m.put("maxStamina",maxStamina);return m;}
 }
 public record SignedHud(Hud frame,byte[] tag){public SignedHud{tag=tag==null?null:tag.clone();}public byte[] tag(){return tag==null?null:tag.clone();}}
 public interface Admission{
  boolean readOnlyReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope,String adapter,Offer optional);
  /** Independently verified immutable HTTPS endpoint content; no client assertion or redirect inference. */
  boolean exactReviewedPackEndpoint(CorrectedNativeOwnerFence.Scope scope,Offer optional);
  ProfileContext currentProfile(class_3218 w,class_3222 p,long now);
  SignedHud currentHud(class_3218 w,class_3222 p,long now);
  /** Existing warning/tutorial/skill actionbar must not be overwritten. */
  boolean presentationQuiet(class_3218 w,class_3222 p,long now);
  void actualPackStatus(Status status);
  void joined(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token token);
  void left(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token token);
 }
 private record ReadyProof(String adapter,String nativePack,String hudDomain){}
 private record Client(class_3222 actor,Object handler,Object session,UUID packet,long issued,long statusTick,PackState state,boolean downloaded,String lastHud,long hudTick){}
 private static final Map<MinecraftServer,CorrectedPresentationCompositionUnit> MOUNTED=new WeakHashMap<>();
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final String adapter;private final Admission admission;private final Offer optional;private final byte[] packBytes;private final SecretKey hudKey;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedWoodlandRuntimeComposition.Token token;private final Map<UUID,Client> clients=new HashMap<>();private boolean armed;private volatile boolean retired;private CorrectedHudPacketArbiter arbiter;private com.mojang.brigadier.tree.CommandNode<class_2168> guide;
 public CorrectedPresentationCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,String adapter,Admission admission,Offer optional,byte[] packBytes,SecretKey hudKey){permit=p;files=f;code=c;this.adapter=adapter;this.admission=admission;this.optional=optional;this.packBytes=packBytes==null?null:packBytes.clone();this.hudKey=hudKey;}
 static String hash(String alg,byte[] bytes){try{return HexFormat.of().formatHex(MessageDigest.getInstance(alg).digest(bytes));}catch(Exception e){return null;}}
 static boolean exactOffer(Offer o,byte[] bytes){try{if(o==null)return bytes==null;if(bytes==null||bytes.length<1||bytes.length>100*1024*1024||!Stage33BasicVisualStackFactory.COMPLETE_RESOURCE.equals(o.sha256())||!o.sha256().equals(hash("SHA-256",bytes))||o.sha1()==null||!o.sha1().matches("[0-9a-f]{40}")||!o.sha1().equals(hash("SHA-1",bytes))||o.httpsUrl()==null||o.httpsUrl().length()>2048)return false;var uri=new URI(o.httpsUrl());return "https".equals(uri.getScheme())&&uri.getHost()!=null&&uri.getUserInfo()==null&&uri.getRawFragment()==null&&(uri.getPort()==-1||uri.getPort()==443)&&uri.getRawPath()!=null&&!uri.getRawPath().isEmpty();}catch(Exception denied){return false;}}
 private boolean pin(){return code!=null&&code.matchesActualClassOrigin(getClass())&&code.fields().get("adapterPins") instanceof Map<?,?> p&&adapter!=null&&adapter.equals(p.get("PRESENTATION"));}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope x,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||x==null||f==null||!f.accepts(s,x)||permit==null||files==null||admission==null||!pin()||!code.matches(permit)||!CorrectedGearAdmissionProof.key(hudKey)||!exactOffer(optional,packBytes)||!StatusMounted.class.isAssignableFrom(class_8609.class)||!CorrectedHudPacketArbiter.Mounted.class.isAssignableFrom(class_8609.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  if(optional!=null&&!admission.exactReviewedPackEndpoint(x,optional)||!admission.readOnlyReady(s,w,x,adapter,optional))return null;
  var p=permit.scope();if(!p.exact()||!x.world().equals(p.world())||!x.deployment().equals(p.deployment())||!x.stage().equals(p.reviewStage())||!x.geometry().equals(p.geometry())||!x.packset().equals(p.providerPackset())||!x.runtime().equals(permit.candidateRuntimeSha()))return null;
  server=s;world=w;scope=x;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.PRESENTATION,scope,adapter,new ReadyProof(adapter,optional==null?"OFF":optional.sha256(),HUD_DOMAIN),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;return true;}
 private boolean current(){return !retired&&token!=null&&token.current(server,scope);}
 private boolean live(class_3222 p){return p!=null&&p.method_37908()==world&&p.method_5805()&&p.method_45163()!=null&&!p.method_45163().method_51466()&&p.field_13987!=null&&p.field_13987.method_32311()==p&&server.method_3760().method_14602(p.method_5667())==p;}
 private void activate(){if(armed)return;if(!current()||server.method_3788()!=0||!StatusMounted.class.isAssignableFrom(class_8609.class)||!CorrectedHudPacketArbiter.Mounted.class.isAssignableFrom(class_8609.class)||!exactOffer(optional,packBytes)||optional!=null&&!admission.exactReviewedPackEndpoint(scope,optional))throw new IllegalStateException("corrected native PRESENTATION arm refused");synchronized(MOUNTED){if(MOUNTED.putIfAbsent(server,this)!=null)throw new IllegalStateException("duplicate presentation runtime");}arbiter=CorrectedHudPacketArbiter.mount(server,world);if(arbiter==null)throw new IllegalStateException("native HUD arbitration unmounted");var dispatcher=server.method_3734().method_9235();if(dispatcher.getRoot().getChild(CorrectedPlayerGuide.NAME)!=null||!code.matchesActualClassOrigin(CorrectedPlayerGuide.class))throw new IllegalStateException("exclusive native player guide unavailable");guide=dispatcher.register(com.mojang.brigadier.builder.LiteralArgumentBuilder.<class_2168>literal(CorrectedPlayerGuide.NAME).requires(this::guideAvailable).executes(c->showGuide(c.getSource())));armed=true;}
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token active){synchronized(MOUNTED){return active==token&&current()&&armed&&arbiter!=null&&guide!=null&&server.method_3734().method_9235().getRoot().getChild(CorrectedPlayerGuide.NAME)==guide&&MOUNTED.get(server)==this;}}
 private boolean guideAvailable(class_2168 src){
  if(!armed||!current()||src==null||src.method_9211()!=server||src.method_9225()!=world)return false;
  var p=src.method_44023();return live(p)&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,p);
 }
 private int showGuide(class_2168 src){
  if(!guideAvailable(src))return 0;var p=src.method_44023();long now=world.method_8510();var ctx=admission.currentProfile(world,p,now);String realm=null;
  if(profileCurrent(ctx,p,now)){String raw=(String)ctx.profile().fields().get("realm");realm=raw.substring(0,1).toUpperCase(Locale.ROOT)+raw.substring(1).toLowerCase(Locale.ROOT);}
  var root=server.method_3734().method_9235().getRoot();var available=new HashSet<String>();for(String name:CorrectedPlayerGuide.roots())if(root.getChild(name)!=null)available.add(name);
  if(!guideAvailable(src))return 0;for(String line:CorrectedPlayerGuide.lines(available,realm))p.method_7353(CorrectedPlayerGuide.nativeLine(line),false);return 1;
 }
 private static boolean sameClient(Client c,class_3222 p){return c!=null&&c.actor()==p&&c.session()==p.method_45163()&&c.handler()==p.field_13987;}
 private Client client(class_3222 p){var c=clients.get(p.method_5667());return sameClient(c,p)?c:null;}
 private void offer(class_3222 p){
  if(!current()||!live(p)||client(p)!=null)return;var old=clients.get(p.method_5667());if(old!=null&&old.handler()==p.field_13987&&old.session()==p.method_45163()){clients.put(p.method_5667(),new Client(p,old.handler(),old.session(),old.packet(),old.issued(),old.statusTick(),old.state(),old.downloaded(),old.lastHud(),old.hudTick()));return;}UUID packet=optional==null?null:UUID.randomUUID();long now=world.method_8510();
  if(optional==null){clients.put(p.method_5667(),new Client(p,p.field_13987,p.method_45163(),null,now,now,PackState.NONE,false,"",-1));return;}
  if(!admission.exactReviewedPackEndpoint(scope,optional))throw new IllegalStateException("pack endpoint no longer exact");
  clients.put(p.method_5667(),new Client(p,p.field_13987,p.method_45163(),packet,now,now,PackState.OFFERED,false,"",-1));
  p.field_13987.method_14364(new class_2720(packet,optional.httpsUrl(),optional.sha1(),false,Optional.of(class_2561.method_43470("ORIGINS optional original equipment visuals. Plain profile remains available."))));
 }
 static PackState advance(PackState current,class_2856.class_2857 response){
  if(current==null||response==null||current==PackState.NONE||current==PackState.FAILED)return null;
  if(response==class_2856.class_2857.field_13018||response==class_2856.class_2857.field_13015||response==class_2856.class_2857.field_47667||response==class_2856.class_2857.field_47668||response==class_2856.class_2857.field_47669)return PackState.FAILED;
  if(current==PackState.OFFERED&&response==class_2856.class_2857.field_13016)return PackState.ACCEPTED;
  if(current==PackState.ACCEPTED&&response==class_2856.class_2857.field_47704)return PackState.DOWNLOADED;
  if((current==PackState.ACCEPTED||current==PackState.DOWNLOADED)&&response==class_2856.class_2857.field_13017)return PackState.CLIENT_REPORTED_LOADED;
  return null;
 }
 /** Called from actual common resource-status packet handler after forced main-thread dispatch.
  * No cancellation and no action on unrelated pack IDs/connections. */
 public static void observe(class_3222 p,class_2856 packet){if(p==null||packet==null||!(p.method_37908() instanceof class_3218 w))return;CorrectedPresentationCompositionUnit a;synchronized(MOUNTED){a=MOUNTED.get(w.method_8503());}if(a!=null)a.status(p,packet);}
 private void status(class_3222 p,class_2856 packet){
  if(!current()||!live(p)||optional==null)return;var c=client(p);if(c==null||c.packet()==null||!c.packet().equals(packet.comp_2163()))return;
  var next=advance(c.state(),packet.comp_2164());if(next==null)return;boolean downloaded=c.downloaded()||next==PackState.DOWNLOADED;
  clients.put(p.method_5667(),new Client(p,c.handler(),c.session(),c.packet(),c.issued(),world.method_8510(),next,downloaded,c.lastHud(),c.hudTick()));
  admission.actualPackStatus(new Status(p.method_5667(),p.method_45163().comp_1085(),c.packet(),optional.sha256(),world.method_8510(),next,downloaded));
 }
 /** Status is a client claim only; never use as title/registry/visual approval. */
 public Status clientReported(class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(!activated(active)||!live(p)||optional==null)return null;var c=client(p);return c==null||c.packet()==null?null:new Status(p.method_5667(),p.method_45163().comp_1085(),c.packet(),optional.sha256(),c.statusTick(),c.state(),c.downloaded());}
 static boolean clean(String v){return v!=null&&v.matches("[A-Za-z][A-Za-z0-9 '-]{0,47}");}
 static boolean range(int value,int max){return value==-1&&max==-1||max>0&&max<=1000000&&value>=0&&value<=max;}
 static boolean validHud(Hud h){return h!=null&&Stage33GearOperationReceipt.uuid(h.owner())&&Stage33GearOperationReceipt.uuid(h.session())&&!h.owner().equals(h.session())&&CorrectedGearScope.STAGE.equals(h.stage())&&CorrectedGearScope.GEOMETRY.equals(h.geometry())&&CorrectedGearScope.PACKSET.equals(h.packset())&&h.observed()>=0&&h.revision()>=0&&CorrectedGearReceipt.hash(h.nativeProfileSha())&&h.role()>=1&&h.role()<=6&&h.level()>=1&&h.level()<=10&&h.xp()>=0&&Set.of("Articuno","Zapdos","Moltres").contains(h.realm())&&clean(h.zone())&&range(h.mana(),h.maxMana())&&range(h.stamina(),h.maxStamina());}
 static boolean verifyHud(SignedHud signed,Hud wanted,SecretKey key){try{if(signed==null||!validHud(wanted)||!wanted.equals(signed.frame())||signed.tag()==null||signed.tag().length!=32||!CorrectedGearAdmissionProof.key(key))return false;var mac=Mac.getInstance("HmacSHA256");mac.init(key);mac.update((HUD_DOMAIN+"\0").getBytes(StandardCharsets.US_ASCII));return MessageDigest.isEqual(signed.tag(),mac.doFinal(new com.google.gson.Gson().toJson(wanted.fields()).getBytes(StandardCharsets.US_ASCII)));}catch(Exception denied){return false;}}
 static String role(int n){return switch(n){case 1->"Warrior";case 2->"Rogue";case 3->"Hunter";case 4->"Mage";case 5->"Priest";case 6->"Guardian";default->"Unknown";};}
 private boolean profileCurrent(ProfileContext x,class_3222 p,long now){
  if(x==null||x.profile()==null||x.session()!=p.method_45163()||x.admittedSession()==null||x.life()==null||x.combatProfile()==null||x.room()==null)return false;var a=x.profile();var f=a.fields();
  return a.correctedSelected()&&!a.retainedOnly()&&a.account().equals(p.method_5667())&&a.role()>=1&&a.role()<=6&&a.level()>=1&&a.level()<=10&&CorrectedGearReceipt.hash(a.nativeProfileSha())&&a.nativeProfileSha().equals(f.get("nativeProfileSha"))&&p.method_5667().toString().replace("-","").equals(f.get("actor"))&&p.method_45163().comp_1085().toString().replace("-","").equals(f.get("session"))&&f.get("observed") instanceof Long observed&&observed==now&&f.get("realm") instanceof String actualRealm&&Set.of("articuno","zapdos","moltres").contains(actualRealm.toLowerCase(Locale.ROOT))&&f.get("scope") instanceof Map<?,?> sc&&scope.stage().equals(sc.get("stage"))&&scope.geometry().equals(sc.get("archive"))&&scope.packset().equals(sc.get("packset"))&&scope.world().toString().replace("-","").equals(sc.get("world"))&&scope.deployment().toString().replace("-","").equals(sc.get("deployment"))&&a.current(server,world,p,x.admittedSession(),x.life(),x.combatProfile(),x.room(),server.method_3780());
 }
 private boolean profile(ProfileContext x,class_3222 p,Hud h,long now){return h!=null&&profileCurrent(x,p,now)&&h.owner().equals(x.profile().account())&&h.session().equals(p.method_45163().comp_1085())&&h.observed()==now&&x.profile().role()==h.role()&&x.profile().level()==h.level()&&x.profile().xp()==h.xp()&&x.profile().profileRevision()==h.revision()&&x.profile().nativeProfileSha().equals(h.nativeProfileSha())&&h.realm().equalsIgnoreCase((String)x.profile().fields().get("realm"));}
 private static boolean sameProfile(ProfileContext a,ProfileContext b){return a!=null&&b!=null&&a.profile().sameLoadout(b.profile())&&a.profile().fields().equals(b.profile().fields())&&a.session()==b.session()&&a.admittedSession()==b.admittedSession()&&a.life()==b.life()&&a.combatProfile()==b.combatProfile()&&a.room()==b.room();}
 private void hud(class_3222 p){if(!current()||!live(p))return;var c=client(p);if(c==null)return;long now=world.method_8510();if(c.hudTick()>=0&&now-c.hudTick()<20||!admission.presentationQuiet(world,p,now)||arbiter==null||!arbiter.quiet(p,now))return;
  var signed=admission.currentHud(world,p,now);Hud h=signed==null?null:signed.frame();if(signed!=null&&!verifyHud(signed,h,hudKey))return;var a=admission.currentProfile(world,p,now);if(!profileCurrent(a,p,now)||h!=null&&!profile(a,p,h,now))return;
  var b=admission.currentProfile(world,p,now);if(!profileCurrent(b,p,now)||!sameProfile(a,b)||h!=null&&(!profile(b,p,h,now)||!verifyHud(admission.currentHud(world,p,now),h,hudKey))||h==null&&admission.currentHud(world,p,now)!=null||!admission.presentationQuiet(world,p,now)||!live(p))return;
  float hp=p.method_6032(),max=p.method_6063();if(!Float.isFinite(hp)||!Float.isFinite(max)||max<=0||hp<0||hp>max)return;
  String rawRealm=(String)b.profile().fields().get("realm");String realm=rawRealm.substring(0,1).toUpperCase(Locale.ROOT)+rawRealm.substring(1).toLowerCase(Locale.ROOT);var place=CorrectedNativeWaypointLabels.current(server,world,p,scope.geometry());String zone=place==null?(h==null?"":h.zone()):place.name();String line=realm+(zone.isEmpty()?"":" | "+zone)+" | Lv"+b.profile().level()+" "+role(b.profile().role())+" | HP "+Math.round(hp)+"/"+Math.round(max);var pool=origins.partybond.root.CorrectedCombatBondCompositionUnit.resourceHud(world,p,now);if(pool!=null&&pool.owner().equals(p.method_5667())&&pool.observed()==now&&pool.session().equals(p.method_45163().comp_1085())&&pool.role()==b.profile().role()&&pool.nativeProfileSha().equals(b.profile().nativeProfileSha())&&pool.profileRevision()==b.profile().profileRevision()&&pool.talentRevision()==b.profile().talentRevision())line+=(pool.mana()?" | MP ":" | ST ")+pool.points()+"/"+pool.max();
  if(!line.equals(c.lastHud())||c.hudTick()<0||now-c.hudTick()>=40){if(!arbiter.send(p,class_2561.method_43470(line),now))return;clients.put(p.method_5667(),new Client(p,c.handler(),c.session(),c.packet(),c.issued(),c.statusTick(),c.state(),c.downloaded(),line,now));}
 }
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||active!=token||!current())throw new IllegalStateException("wrong active PRESENTATION token");activate();for(var p:List.copyOf(s.method_3760().method_14571()))if(live(p)){if(client(p)==null)offer(p);hud(p);}}
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s!=server||!activated(active))throw new IllegalStateException("PRESENTATION not armed before join");offer(p);admission.joined(s,p,token);}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token active){if(s==server&&p!=null){clients.remove(p.method_5667());if(arbiter!=null)arbiter.leave(p);if(activated(active))admission.left(s,p,token);}}
 public void retire(){if(retired)return;retired=true;armed=false;clients.clear();if(arbiter!=null)arbiter.close();synchronized(MOUNTED){if(MOUNTED.get(server)==this)MOUNTED.remove(server);}}
}
