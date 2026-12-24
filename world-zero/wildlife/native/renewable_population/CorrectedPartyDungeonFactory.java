package origins.nativeproof;
import com.google.gson.*;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.nio.file.*;
import java.util.*;
import java.time.Instant;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Concrete selected dungeon assembly. Native puzzle scores are only a
 * discovery hint; actual current authenticated profiles, exact owned slot-one
 * root, worker-held original roster, geometry and stock battle callbacks remain
 * independently required. No score writes, synthesized auth or reward. */
public final class CorrectedPartyDungeonFactory {
 private static final Set<String> KEYS=Set.of("permit","terminal","completion","survey","spawn","due");
 private static final String ROOTS="16e482d7599d200d833eb8bb106f7c49d66bfffe6b1ac1546b30923b9f0ef91c";
 private static final List<String> ROLES=List.of("Warrior","Rogue","Hunter","Mage","Priest","Guardian");
 public record Keys(Map<String,byte[]> values,Map<String,String> pins){
  public Keys{var out=new HashMap<String,byte[]>();values.forEach((k,v)->out.put(k,v.clone()));values=Map.copyOf(out);pins=Map.copyOf(pins);}
  @Override public Map<String,byte[]> values(){var out=new HashMap<String,byte[]>();values.forEach((k,v)->out.put(k,v.clone()));return Map.copyOf(out);}
  byte[] key(String n){return values.get(n).clone();}String pin(String n){return pins.get(n);}
  boolean exact(){try{return values.keySet().equals(KEYS)&&pins.keySet().equals(KEYS)&&new HashSet<>(pins.values()).size()==KEYS.size()&&values.entrySet().stream().allMatch(e->e.getValue().length==32&&!Arrays.equals(e.getValue(),new byte[32])&&Stage33SoloGuardianEventExporter.sha(e.getValue()).equals(pins.get(e.getKey())));}catch(Exception denied){return false;}}
 }
 public static final class Geometry{
  private final byte[] pair,solo,returns,egg,anchors,roots;private final Map<String,byte[]> pairs,solos,lower;
  public Geometry(byte[] pair,byte[] solo,Map<String,byte[]> pairs,Map<String,byte[]> solos,Map<String,byte[]> lower,byte[] returns,byte[] egg,byte[] anchors,byte[] roots){this.pair=pair.clone();this.solo=solo.clone();this.pairs=copy(pairs);this.solos=copy(solos);this.lower=copy(lower);this.returns=returns.clone();this.egg=egg.clone();this.anchors=anchors.clone();this.roots=roots.clone();}
  private static Map<String,byte[]> copy(Map<String,byte[]> m){var out=new HashMap<String,byte[]>();m.forEach((k,v)->out.put(k,v.clone()));return Map.copyOf(out);}
 }
 static boolean exactLinkedRoots(byte[] raw){return roots(raw)!=null;}
 private record Root(String id,String species,String role,Set<String> realms){}
 private static Map<String,Root> roots(byte[] raw){try{
  if(raw.length>65536||!ROOTS.equals(Stage33SoloGuardianEventExporter.sha(raw)))return null;var j=JsonParser.parseString(new String(raw,java.nio.charset.StandardCharsets.US_ASCII)).getAsJsonObject();if(j.get("approval").getAsBoolean())return null;
  var map=new HashMap<String,Root>();int i=0;for(var row:j.getAsJsonArray("rows")){var r=row.getAsJsonObject();String id=r.get("root").getAsString(),species=r.get("species").getAsString(),role=r.get("className").getAsString();var realms=new HashSet<String>();for(var x:r.getAsJsonArray("realm"))realms.add(x.getAsString());if(!id.equals(String.format(Locale.ROOT,"F%03d",++i))||!ROLES.contains(role)||!Set.of("articuno","zapdos","moltres").containsAll(realms)||realms.isEmpty()||map.put(species,new Root(id,species,role,Set.copyOf(realms)))!=null)return null;}return i==90?Map.copyOf(map):null;
 }catch(Exception denied){return null;}}
 public static final class Prepared{
  private final Thread game;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final Path providers;private final Geometry geometry;private final Keys keys;private final CorrectedGuardianLifecyclePort port;private final Map<String,Root> roots;private final Map<String,Stage33SurveyProgressWitness.Site> sites;private volatile Stage33SurveyProgressWitness.PhysicalReview physical;private boolean consumed;private java.util.concurrent.ScheduledExecutorService monitor;
  private Prepared(Thread g,CorrectedOriginScope sc,UUID b,String rt,Path p,Geometry geo,Keys k,CorrectedGuardianLifecyclePort port,Map<String,Root> roots,Map<String,Stage33SurveyProgressWitness.Site> sites,Stage33SurveyProgressWitness.PhysicalReview physical){game=g;scope=sc;boot=b;runtime=rt;providers=p;geometry=geo;keys=k;this.port=port;this.roots=roots;this.sites=sites;this.physical=physical;}
  /** Exact pack review refreshed only by external offthread reviewer. */
  public boolean refreshOffThread(){if(Thread.currentThread()==game)return false;physical=Stage33SurveyProgressWitness.reviewPhysicalPackset(providers).orElse(null);return physical!=null;}
  private void startMonitor(){if(monitor!=null)throw new IllegalStateException("one exact guardian provider monitor");monitor=java.util.concurrent.Executors.newSingleThreadScheduledExecutor(r->{var t=new Thread(r,"origins-guardian-physical-review");t.setDaemon(true);return t;});monitor.scheduleWithFixedDelay(()->{try{refreshOffThread();}catch(RuntimeException|LinkageError denied){physical=null;}},45,45,java.util.concurrent.TimeUnit.SECONDS);}
  private void stopMonitor(){if(monitor!=null)monitor.shutdownNow();physical=null;}

 }
 public static Prepared prepareOffThread(boolean requested,Thread game,CorrectedOriginScope sc,UUID boot,String runtime,Path eventRoot,Path providers,Geometry geo,Keys keys)throws Exception{
  if(!requested||game==null||Thread.currentThread()==game||sc==null||!sc.exact()||!FiftyRegionalAdmission.real(boot)||!FiftyRegionalAdmission.digest(runtime)||eventRoot==null||providers==null||eventRoot.startsWith(providers.getParent())||providers.startsWith(eventRoot)||geo==null||keys==null||!keys.exact())return null;
  var roots=roots(geo.roots);var sites=Stage33SurveyProgressWitness.catalog(geo.anchors);var physical=Stage33SurveyProgressWitness.reviewPhysicalPackset(providers).orElse(null);if(roots==null||physical==null)return null;
  var port=new CorrectedGuardianLifecyclePort(true,eventRoot,game,sc,runtime,keys.key("survey"),keys.key("spawn"),keys.key("terminal"),keys.key("completion"),keys.key("permit"),new SecretKeySpec(keys.key("due"),"HmacSHA256"));return new Prepared(game,sc,boot,runtime,providers,geo,keys,port,roots,sites,physical);
 }
 public static final class Assembly implements AutoCloseable {
  private final CorrectedPartyDungeonCompositionUnit unit;private final Source source;
  private Assembly(CorrectedPartyDungeonCompositionUnit u,Source s){unit=u;source=s;}
  public CorrectedPartyDungeonCompositionUnit unit(){return unit;}
  public CorrectedWorldRoomSource.DungeonRooms dungeonRooms(){return unit.dungeonRooms();}
  /** Internal exact retained native failure read only. The independently
   * reviewed retirement host must still authorize safe seats and flush. */
  Failure retainedFailure(String run){return source.retainedFailure(run);}
  List<Failure> retainedFailures(){return source.server.method_18854()?List.copyOf(source.failures.values()):List.of();}
  GuardianSelectedBattleSession.Terminal retainedUnreturned(String run){return source.retainedUnreturned(run);}
  List<GuardianSelectedBattleSession.Terminal> retainedUnreturned(){return source.server.method_18854()?List.copyOf(source.terminals.values()):List.of();}
  boolean terminalCurrent(GuardianSelectedBattleSession.Terminal t,class_3218 w,long n){if(t==null||!source.deploymentCurrent(source.p.scope,w,n)||source.retainedUnreturned(t.bound().prepared().permit().run())!=t)return false;var permit=t.bound().prepared().permit();return permit.seats().stream().allMatch(seat->source.p.port.terminalSeat(source.p.boot,seat.actor(),seat.session(),permit.run(),n));}
  UUID failureBoot(){return source.p.boot;}
  CorrectedOriginScope failureScope(){return source.p.scope;}
  String failureRuntime(){return source.p.runtime;}
  boolean failureCurrent(Failure f,class_3218 w,long n){return f!=null&&source.retainedFailure(f.bound().prepared().permit().run())==f&&source.deploymentCurrent(source.p.scope,w,n);}
  /** Character factory consumes the room interface first. Bind exact concrete
   * identity-only profile unit once before the aggregate prepare pass. */
  public boolean bindCharacter(CorrectedCharacterTalentUnit c){return source.bind(c);}
  /** Explicit typed optional retirement, before aggregate prepare only. */
  boolean configureRetirement(CorrectedGuardianRetirementFactory.Prepared p,CorrectedGuardianRetirementStageSpool stage){return unit.configureRetirement(this,p,stage);}
  boolean configureTerminalRetirement(CorrectedGuardianTerminalRetirementFactory.Prepared terminal){return unit.configureTerminalRetirement(this,terminal);}
  /** Incomplete explicit legacy config cannot silently mount without stage. */
  boolean configureRetirement(CorrectedGuardianRetirementFactory.Prepared p){return false;}
  @Override public void close(){unit.retire();}
 }
 public static Assembly candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedOriginPrivateAdmission origin,Prepared p){
  if(!requested||s==null||w==null||fence==null||permit==null||files==null||code==null||origin==null||p==null||p.consumed||Thread.currentThread()!=p.game||!s.method_18854()||s.method_3788()!=0||!fence.accepts(s,fence.scope())||!p.scope.equals(CorrectedOriginScope.from(permit.scope()))||!p.boot.equals(permit.boot())||!p.runtime.equals(permit.candidateRuntimeSha())||!p.providers.equals(permit.root().resolve("datapacks"))||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedPartyDungeonFactory.class)||!code.matchesActualClassOrigin(Source.class)||!code.matchesActualClassOrigin(CorrectedOriginPrivateAdmission.class)||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  try{if(!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||!(pins.get("PARTY_DUNGEON") instanceof String adapter)||p.physical==null||!p.physical.fresh(Instant.now()))return null;var source=new Source(s,w,fence,permit,files,code,origin,p,adapter);var k=p.keys;var g=p.geometry;
   var unit=new CorrectedPartyDungeonCompositionUnit(permit,files,code,source,adapter,k.key("permit"),k.pin("permit"),k.key("terminal"),k.pin("terminal"),k.key("completion"),k.pin("completion"),g.pair,g.solo,g.pairs,g.solos,g.lower,g.returns,g.egg,k.key("survey"),k.pin("survey"),g.anchors,p.physical,k.key("spawn"),k.pin("spawn"),k.key("due"),k.pin("due"),p.port);p.consumed=true;p.startMonitor();return new Assembly(unit,source);
  }catch(Exception|LinkageError denied){return null;}
 }
 record Failure(GuardianSelectedSpawnHost.Bound bound,String reason){}
 private static final class Source implements CorrectedPartyDungeonCompositionUnit.Admission{
  private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedOriginPrivateAdmission origin;private final Prepared p;private final String adapter;
  private CorrectedCharacterTalentUnit character;private final Map<UUID,RunState> runs=new HashMap<>();private final Set<Integer> nativeNonces=new HashSet<>();private final Map<String,Failure> failures=new HashMap<>();private final Map<String,GuardianSelectedBattleSession.Terminal> terminals=new HashMap<>();
  private record RunState(CorrectedGuardianSurveyHost.Run run,List<CorrectedGuardianSurveyHost.Profile> profiles){}
  Source(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedOriginPrivateAdmission origin,Prepared p,String adapter){server=s;world=w;fence=f;this.permit=permit;this.files=files;this.code=code;this.origin=origin;this.p=p;this.adapter=adapter;}
  boolean bind(CorrectedCharacterTalentUnit c){if(c==null||character!=null||server.method_3788()!=0||!server.method_18854()||!code.matchesActualClassOrigin(CorrectedCharacterTalentUnit.class)||!c.boundTo(server,world,fence))return false;character=c;return true;}
  public boolean bindingReady(){return character!=null&&character.boundTo(server,world,fence);}
  public boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope sc,String a){return server==s&&world==w&&fence.scope().equals(exact)&&p.scope.equals(sc)&&adapter.equals(a)&&p.physical!=null&&deploymentCurrent(sc,w,w.method_8510());}
  public boolean deploymentCurrent(CorrectedOriginScope sc,class_3218 w,long now){return w==world&&p.scope.equals(sc)&&server.method_18854()&&world.method_8510()==now&&fence.accepts(server,fence.scope())&&code.matches(permit)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,world,files,permit);}
  private int score(class_9015 holder,String objective){var b=server.method_3845();var o=b.method_1170(objective);if(o==null)return Integer.MIN_VALUE;var v=b.method_55430(holder,o);return v==null?Integer.MIN_VALUE:v.method_55397();}
  private boolean authenticated(class_3222 a){return a!=null&&!fence.frozen(a.method_5667())&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,a);}
  private Pokemon lead(class_3222 a,UUID id){try{var party=Cobblemon.INSTANCE.getStorage().getParty(a);var m=party.get(0);return a.method_5667().equals(party.getPlayerUUID())&&m!=null&&(id==null||id.equals(m.getUuid()))&&m==party.get(m.getUuid())&&!m.isBattleClone()&&a.method_5667().equals(m.getOwnerUUID())&&m.getSpecies()!=null&&PokemonSpecies.getByIdentifier(m.getSpecies().getResourceIdentifier())==m.getSpecies()&&m.getForm()==m.getSpecies().getStandardForm()&&m.getPreEvolution()==null&&GuardianMultiRoster.alphaLeadLevel(m.getLevel())?m:null;}catch(RuntimeException|LinkageError denied){return null;}}
  public CorrectedGuardianSurveyHost.Profile profile(CorrectedOriginScope sc,class_3222 a,UUID id,long now){try{
   if(!bindingReady()||!deploymentCurrent(sc,world,now)||!authenticated(a)||a.method_45163()==null)return null;var m=lead(a,id);if(m==null)return null;
   var earned=character.currentEarnedProof(world,a);var early=origin.currentProfile(a);if((earned==null)==(early==null))return null;var f=earned!=null?earned.fields():early.proof().fields();
   if(early!=null&&!"PAID".equals(f.get("phase")))return null;
   var realm=String.valueOf(f.get("realm")).toLowerCase(Locale.ROOT);int lvl=((Number)f.get("characterLevel")).intValue(),role=((Number)f.get("role")).intValue();if(!p.scope.fields().equals(f.get("scope"))||!FiftyRegionalAdmission.hex(a.method_5667()).equals(f.get("actor"))||!FiftyRegionalAdmission.hex(a.method_45163().comp_1085()).equals(f.get("session"))||((Number)f.get("observed")).longValue()!=now||lvl<3||lvl>10||role<1||role>6)return null;
   String species=m.getSpecies().getResourceIdentifier().toString();var root=p.roots.get(species);if(root==null||!root.realms().contains(realm)||!root.role().equals(ROLES.get(role-1))||!FiftyRegionalAdmission.digest((String)f.get("nativeProfileSha")))return null;
   return new CorrectedGuardianSurveyHost.Profile(a.method_5667(),a.method_45163().comp_1085(),m.getUuid(),realm,lvl,root.id(),species,root.role(),(String)f.get("nativeProfileSha"));
  }catch(RuntimeException|LinkageError denied){return null;}}
  private static boolean same(CorrectedGuardianSurveyHost.Profile a,CorrectedGuardianSurveyHost.Profile b){return a!=null&&b!=null&&a.equals(b);}
  public Stage33SurveyProgressWitness.PhysicalReview currentPhysicalReview(CorrectedOriginScope sc){var r=p.physical;return p.scope.equals(sc)&&r!=null&&r.fresh(Instant.now())?r:null;}
  private boolean surveySeat(class_3222 a,Stage33SurveyProgressWitness.Site site,int nonce,int size,int role,long expires,boolean initial){
   int stage=score(a,"ocs_stage");return authenticated(a)&&stage>=0&&stage<=4&&(!initial||stage==0)&&score(a,"ocs_nonce")==nonce&&score(a,"ocs_group")==nonce&&score(a,"ocs_bg")==nonce&&score(a,"ocs_size")==size&&score(a,"ocs_bz")==size&&score(a,"ocs_role")==role&&score(a,"ocs_br")==role&&score(a,"ocs_site")==site.code()&&score(a,"ocs_bs")==site.code()&&score(a,"ocs_bw")==site.realm()&&score(a,"ocs_exp")==expires&&score(class_9015.method_55422("#r"+nonce),"ocs_live")==1;
  }
  public CorrectedGuardianSurveyHost.Run next(CorrectedOriginScope sc,class_3218 w,long n,Set<UUID> excluded){try{
   if(!bindingReady()||!deploymentCurrent(sc,w,n)||currentPhysicalReview(sc)==null||runs.size()>=9||nativeNonces.size()>=100000||n>Integer.MAX_VALUE-12000)return null;
   var online=List.copyOf(server.method_3760().method_14571());if(online.size()>50)return null;
   for(var a:online){
    int nonce=score(a,"ocs_nonce"),size=score(a,"ocs_size"),siteCode=score(a,"ocs_site");long expiry=score(a,"ocs_exp");var site=p.sites.values().stream().filter(x->x.code()==siteCode).findFirst().orElse(null);
    if(nonce<=0||nativeNonces.contains(nonce)||site==null||size<1||size>2||site.minimum()==10&&size!=2||expiry<=n||expiry-n>12000||!surveySeat(a,site,nonce,size,1,expiry,true))continue;
    var actors=new ArrayList<class_3222>();var leads=new ArrayList<UUID>();var profiles=new ArrayList<CorrectedGuardianSurveyHost.Profile>();boolean ok=true;
    for(int role=1;role<=size;role++){final int position=role;var matches=online.stream().filter(x->surveySeat(x,site,nonce,size,position,expiry,true)).toList();if(matches.size()!=1){ok=false;break;}var actor=matches.getFirst();var m=lead(actor,null);var q=m==null?null:profile(sc,actor,m.getUuid(),n);
     if(q==null||m.getCurrentHealth()<1||q.level()<site.minimum()||!q.realm().equals(List.of("articuno","zapdos","moltres").get(site.realm()-1))||runs.values().stream().anyMatch(x->x.run().actors().contains(actor))||!p.port.roomSeat(p.boot,q.actor(),q.session(),n).absent()){ok=false;break;}actors.add(actor);leads.add(m.getUuid());profiles.add(q);}
    if(!ok)continue;UUID run=UUID.randomUUID(),op=UUID.randomUUID();if(excluded.contains(run)||run.equals(op))continue;
    var r=new CorrectedGuardianSurveyHost.Run(run,op,nonce,site.name(),expiry,actors,leads);nativeNonces.add(nonce);runs.put(run,new RunState(r,List.copyOf(profiles)));return r;
   }return null;
  }catch(RuntimeException|LinkageError denied){return null;}}
  public boolean current(CorrectedOriginScope sc,class_3218 w,CorrectedGuardianSurveyHost.Run r,long n,Path path){var state=runs.get(r.run());var site=p.sites.get(r.site());if(state==null||state.run()!=r||site==null||!deploymentCurrent(sc,w,n)||!p.providers.equals(path)||n>=r.expires())return false;for(int i=0;i<r.actors().size();i++)if(!surveySeat(r.actors().get(i),site,r.nativeNonce(),r.actors().size(),i+1,r.expires(),false)||!same(state.profiles().get(i),profile(sc,r.actors().get(i),r.leads().get(i),n)))return false;return true;}
  public String nativeAuthProof(CorrectedOriginScope sc,CorrectedGuardianSurveyHost.Run r,long n){if(!current(sc,world,r,n,p.providers))return null;var state=runs.get(r.run());return Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(List.of("ORIGINS-CORRECTED-NATIVE-GUARDIAN-AUTH-V1",new TreeMap<>(sc.fields()),FiftyRegionalAdmission.hex(p.boot),FiftyRegionalAdmission.hex(r.run()),FiftyRegionalAdmission.hex(r.nonce()),r.nativeNonce(),n,state.profiles().stream().map(CorrectedGuardianSurveyHost.Profile::wire).toList())));}
  private RunState retained(GuardianSelectedNativeScope.Permit q){try{return runs.get(UUID.fromString(q.run().replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5")));}catch(RuntimeException denied){return null;}}
  public boolean exactCurrent(GuardianSelectedNativeScope.Permit q,class_3218 w,long now){return q!=null&&q.scope().equals(p.scope.fields())&&deploymentCurrent(p.scope,w,now)&&q.issued()<=now&&now<q.expires()&&retained(q)!=null;}
  public boolean originalSeats(GuardianSelectedNativeScope.Permit q,List<class_3222> actors,long n){if(!exactCurrent(q,world,n))return false;var state=retained(q);if(!state.run().actors().equals(actors)||!q.site().equals(state.run().site())||!q.nonce().equals(state.run().nonce())||actors.size()!=q.seats().size())return false;
   for(int i=0;i<actors.size();i++){var seat=q.seats().get(i);var a=actors.get(i);var old=state.profiles().get(i);var d=p.port.roomSeat(p.boot,seat.actor(),seat.session(),n);
    if(!seat.actor().equals(old.actor())||!seat.session().equals(old.session())||!seat.lead().equals(old.lead())||!same(old,profile(p.scope,a,seat.lead(),n))||!d.known()||!q.run().equals(d.run()))return false;}return true;}
  public boolean current(GuardianSelectedSpawnHost.Bound b,long n){return b!=null&&originalSeats(b.prepared().permit(),b.actors(),n);}
  public boolean exactLead(GuardianSelectedSpawnHost.Bound b,int i,class_3222 a,Pokemon m,long n){return current(b,n)&&i>=0&&i<b.actors().size()&&b.actors().get(i)==a&&lead(a,b.prepared().permit().seats().get(i).lead())==m;}
  public boolean originalCurrent(GuardianSelectedBattleSession.Terminal t,int role,class_3222 a,long n){if(t==null||role<1||role>t.bound().actors().size()||a!=t.bound().actors().get(role-1)||!deploymentCurrent(p.scope,world,n))return false;var q=t.bound().prepared().permit();var state=retained(q);if(state==null)return false;var seat=q.seats().get(role-1);var d=p.port.roomSeat(p.boot,seat.actor(),seat.session(),n);return d.known()&&q.run().equals(d.run())&&same(state.profiles().get(role-1),profile(p.scope,a,seat.lead(),n));}
  public boolean publish(byte[] raw,String tag){return p.port.publish(raw,tag);}
  public CorrectedPartyDungeonCompositionUnit.Survey nextSurvey(CorrectedOriginScope sc,class_3218 w,long n){return deploymentCurrent(sc,w,n)?p.port.next(w,n):null;}
  public boolean insertionDue(GuardianSelectedSpawnHost.Prepared p,long n){return false;/* composition owns independently signed future dispatch */}
  public void abandoned(UUID run){runs.remove(run);}
  public void heldFailure(GuardianSelectedSpawnHost.Bound b,String reason){if(b==null||!server.method_18854()||!Set.of("disconnect","uncertain-cleanup","loss","fled","cancelled").contains(reason)||retained(b.prepared().permit())==null)return;String run=b.prepared().permit().run();failures.putIfAbsent(run,new Failure(b,reason));}
  Failure retainedFailure(String run){if(run==null||!server.method_18854())return null;var value=failures.get(run);return value!=null&&retained(value.bound().prepared().permit())!=null?value:null;}
  public void unreturned(GuardianSelectedBattleSession.Terminal t,long now){if(t==null||!deploymentCurrent(p.scope,world,now)||retained(t.bound().prepared().permit())==null||!FiftyRegionalAdmission.digest(t.digest()))return;String run=t.bound().prepared().permit().run();if(!failures.containsKey(run))terminals.putIfAbsent(run,t);}
  GuardianSelectedBattleSession.Terminal retainedUnreturned(String run){if(run==null||!server.method_18854())return null;var t=terminals.get(run);return t!=null&&retained(t.bound().prepared().permit())!=null?t:null;}
  public void retired(String run){failures.remove(run);terminals.remove(run);try{var id=UUID.fromString(run.replaceFirst("(.{8})(.{4})(.{4})(.{4})(.{12})","$1-$2-$3-$4-$5"));runs.remove(id);}catch(RuntimeException denied){}}
  public void completed(String run){retired(run);}
  public void closeAdmission(){p.stopMonitor();runs.clear();failures.clear();terminals.clear();}
  public void joined(MinecraftServer s,class_3222 a){}
  public void left(MinecraftServer s,class_3222 a){/* original native session no longer current; durable seat stays fail-closed */}
 }
}
