package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Actual selected 9-party / 6-solo candidate. No callback registration until the active composition token. */
public final class CorrectedPartyDungeonCompositionUnit implements CorrectedWoodlandRuntimeComposition.Unit {
 static final Set<String> NINE=Set.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass","whiteout","thunderhead","ashencrown");
 static final Set<String> SIX=Set.of("moraine","reedglass","cinderline","iceglass","fulgar","blackglass");
 public record Survey(byte[] raw,String tag,List<class_3222> actors){public Survey{raw=raw.clone();actors=List.copyOf(actors);}@Override public byte[] raw(){return raw.clone();}}
 /** Source accepts only independently signed same-scope journal and actual authenticated survey. Native callbacks may enqueue or read immutable ACK; never do receipt disk I/O. */
 public record DueWire(byte[] raw,String tag){public DueWire{raw=raw.clone();}@Override public byte[] raw(){return raw.clone();}}
 public interface Admission extends GuardianSelectedSpawnHost.Host,GuardianSelectedBattleSession.Host,GuardianSelectedCompletion.Host,CorrectedGuardianSurveyHost.Host {
  @Override boolean publish(byte[] raw,String mac);
  boolean reviewReady(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedOriginScope scope,String adapter);
  boolean deploymentCurrent(CorrectedOriginScope scope,class_3218 w,long tick);
  Survey nextSurvey(CorrectedOriginScope scope,class_3218 world,long tick);
  boolean insertionDue(GuardianSelectedSpawnHost.Prepared p,long tick);
  /** Off-thread worker must already have durably scheduled the exact future tick. */
  default boolean battleDue(GuardianSelectedSpawnHost.Bound b,long tick){return false;}
  default DueWire insertionWire(GuardianSelectedSpawnHost.Prepared p,long tick){return null;}
  default DueWire battleWire(GuardianSelectedSpawnHost.Bound b,long tick){return null;}
  void retired(String run);
  default void unreturned(GuardianSelectedBattleSession.Terminal terminal,long now){}
  void joined(MinecraftServer s,class_3222 p);
  void left(MinecraftServer s,class_3222 p);
 }
 private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final Admission source;private final String adapter;private final CorrectedGuardianLifecyclePort lifecyclePort;
 private final byte[] permitKey,terminalKey,completionKey,pairSelection,soloSelection,returnGeometry,eggGeometry,surveyKey,anchorBytes,spawnKey,dueKey;private final String permitPin,terminalPin,completionPin,surveyPin,spawnPin,duePin;private final Stage33SurveyProgressWitness.PhysicalReview physical;
 private final Map<String,byte[]> pairGeometry,soloGeometry,lowerProfiles;
 private MinecraftServer server;private class_3218 world;private CorrectedNativeOwnerFence.Scope owner;private CorrectedOriginScope scope;private CorrectedNativeOwnerFence fence;private CorrectedWoodlandRuntimeComposition.Prepared prepared;private CorrectedWoodlandRuntimeComposition.Token token;
 private CorrectedGuardianFutureDue due;private CorrectedGuardianSurveyHost survey;private GuardianSelectedSpawnHost spawn;private GuardianSelectedRuntimeBridge bridge;private volatile boolean retired;private boolean attempted;private long last=Long.MIN_VALUE;
 public CorrectedPartyDungeonCompositionUnit(Woodland43NativeDeploymentPrerequisite.Permit p,Full43NativeInventory.Witness f,Full43RuntimeCodeWitness.Witness c,Admission source,String adapter,byte[] permitKey,String permitPin,byte[] terminalKey,String terminalPin,byte[] completionKey,String completionPin,byte[] pairSelection,byte[] soloSelection,Map<String,byte[]> pairGeometry,Map<String,byte[]> soloGeometry,Map<String,byte[]> lowerProfiles,byte[] returnGeometry,byte[] eggGeometry,byte[] surveyKey,String surveyPin,byte[] anchorBytes,Stage33SurveyProgressWitness.PhysicalReview physical,byte[] spawnKey,String spawnPin,byte[] dueKey,String duePin,CorrectedGuardianLifecyclePort lifecyclePort){
  permit=Objects.requireNonNull(p);files=Objects.requireNonNull(f);code=Objects.requireNonNull(c);this.source=Objects.requireNonNull(source);this.adapter=adapter;this.permitKey=permitKey.clone();this.permitPin=permitPin;this.terminalKey=terminalKey.clone();this.terminalPin=terminalPin;this.completionKey=completionKey.clone();this.completionPin=completionPin;this.pairSelection=pairSelection.clone();this.soloSelection=soloSelection.clone();this.pairGeometry=copy(pairGeometry);this.soloGeometry=copy(soloGeometry);this.lowerProfiles=copy(lowerProfiles);this.returnGeometry=returnGeometry.clone();this.eggGeometry=eggGeometry.clone();this.surveyKey=surveyKey.clone();this.surveyPin=surveyPin;this.anchorBytes=anchorBytes.clone();this.physical=physical;this.spawnKey=spawnKey.clone();this.spawnPin=spawnPin;this.dueKey=dueKey.clone();this.duePin=duePin;this.lifecyclePort=lifecyclePort;
 }
 private static Map<String,byte[]> copy(Map<String,byte[]> in){var out=new HashMap<String,byte[]>();in.forEach((k,v)->out.put(k,v.clone()));return Map.copyOf(out);}
 private static boolean key(byte[] k,String pin){return k.length==32&&!Arrays.equals(k,new byte[32])&&Stage33SoloGuardianEventExporter.sha(k).equals(pin);}
 private boolean review(){try{
  if(!key(permitKey,permitPin)||!key(terminalKey,terminalPin)||!key(completionKey,completionPin)||!key(surveyKey,surveyPin)||!key(spawnKey,spawnPin)||!key(dueKey,duePin)||new HashSet<>(List.of(permitPin,terminalPin,completionPin,surveyPin,spawnPin,duePin)).size()!=6||physical==null||Stage33SurveyProgressWitness.catalog(anchorBytes).size()!=9||!pairGeometry.keySet().equals(NINE)||!soloGeometry.keySet().equals(SIX)||!lowerProfiles.keySet().equals(Set.of("moraine","reedglass","cinderline"))||!GuardianStage33LaterSelectionReview.exact(pairSelection)||!GuardianStage33SoloSelectionReview.exact(soloSelection)||!Stage33ReturnEventExporter.geometryMatches(returnGeometry,Stage33ReturnPathWitness.GEOMETRY_PROOF)||!Stage33EggEventExporter.geometryMatches(eggGeometry)||!GuardianReedglassCurrentPairReview.exactProfile(lowerProfiles.get("reedglass"))||!GuardianStage33LowerRealmPairReview.exactProfile(GuardianStage33LowerRealmPairReview.MORAINE,lowerProfiles.get("moraine"))||!GuardianStage33LowerRealmPairReview.exactProfile(GuardianStage33LowerRealmPairReview.CINDERLINE,lowerProfiles.get("cinderline")))return false;
  for(var id:NINE){var rows=id.equals("reedglass")?GuardianMultiArena.stage33ReedglassRows(pairGeometry.get(id)):GuardianMultiArena.stage33Rows(pairGeometry.get(id));if(!rows.containsKey(id))return false;}
  for(var d:GuardianStage33SoloSelectionReview.DRAFTS)if(GuardianStage33SoloSelectionReview.cells(d,soloGeometry.get(d.site())).size()!=d.witnesses())return false;
  return true;}catch(Exception|LinkageError denied){return false;}}
 public CorrectedWoodlandRuntimeComposition.Prepared prepare(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope exact,CorrectedNativeOwnerFence f){
  if(retired||prepared!=null||s==null||w==null||exact==null||f==null||!f.accepts(s,exact)||!code.matches(permit)||!code.matchesActualClassOrigin(getClass())||!(code.fields().get("adapterPins") instanceof Map<?,?> pins)||adapter==null||!adapter.equals(pins.get("PARTY_DUNGEON"))||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null||!review()||lifecyclePort==null||!lifecyclePort.matches(Thread.currentThread(),CorrectedOriginScope.from(permit.scope()),permit.candidateRuntimeSha(),surveyPin,spawnPin,terminalPin,completionPin,permitPin,duePin)||!GuardianMultiHpBoundary.transformed())return null;
  var sc=CorrectedOriginScope.from(permit.scope());if(sc==null||!exact.world().equals(sc.world())||!exact.deployment().equals(sc.deployment())||!exact.stage().equals(sc.stage())||!exact.geometry().equals(sc.archive())||!exact.packset().equals(sc.packset())||!source.reviewReady(s,w,exact,sc,adapter)||!source.deploymentCurrent(sc,w,w.method_8510()))return null;
  server=s;world=w;owner=exact;scope=sc;fence=f;prepared=new CorrectedWoodlandRuntimeComposition.Prepared(CorrectedWoodlandRuntimeComposition.Kind.PARTY_DUNGEON,owner,adapter,new Object(),f);return prepared;
 }
 public boolean attach(MinecraftServer s,class_3218 w,CorrectedWoodlandRuntimeComposition.Token inactive,CorrectedWoodlandRuntimeComposition.Prepared own){if(retired||token!=null||s!=server||w!=world||inactive==null||inactive.active()||own!=prepared||!Stage33OwnerFreezeHooks.installedCorrectedExact(s,fence))return false;token=inactive;return true;}
 private boolean active(){return !retired&&token!=null&&token.current(server,owner);}
 private boolean current(long t){return active()&&world.method_8510()==t&&source.deploymentCurrent(scope,world,t);}
 private boolean exact(GuardianSelectedNativeScope.Permit p,long t){return p!=null&&scope.fields().equals(p.scope())&&GuardianSelectedNativeScope.site(p.site(),p.mode(),p.seats().size())&&p.issued()<=t&&t<p.expires()&&current(t);}
 private boolean originals(GuardianSelectedNativeScope.Permit p,List<class_3222> actors,long t){return exact(p,t)&&actors.size()==p.seats().size()&&actors.stream().allMatch(a->a!=null&&!Stage33OwnerFreezeHooks.frozen(a))&&source.originalSeats(p,actors,t);}
 private void activate(){
  if(attempted)return;attempted=true;if(!current(world.method_8510())||server.method_3788()!=0)throw new IllegalStateException("party dungeon exact zero-client activation required");
  try{due=new CorrectedGuardianFutureDue(true,scope,Thread.currentThread(),spawnKey,spawnPin,new javax.crypto.spec.SecretKeySpec(dueKey,"HmacSHA256"),duePin);}catch(Exception denied){throw new IllegalStateException("exact guardian future due authority refused",denied);}
  survey=CorrectedGuardianSurveyHost.candidate(true,scope,world,new CorrectedGuardianSurveyHost.Host(){
   public CorrectedGuardianSurveyHost.Run next(CorrectedOriginScope sc,class_3218 w,long n,Set<UUID> excluded){return source.next(sc,w,n,excluded);}
   public boolean current(CorrectedOriginScope sc,class_3218 w,CorrectedGuardianSurveyHost.Run run,long n,java.nio.file.Path path){return CorrectedPartyDungeonCompositionUnit.this.current(n)&&source.current(sc,w,run,n,path);}
   public Stage33SurveyProgressWitness.PhysicalReview currentPhysicalReview(CorrectedOriginScope sc){return source.currentPhysicalReview(sc);}
   public CorrectedGuardianSurveyHost.Profile profile(CorrectedOriginScope sc,class_3222 p,UUID lead,long n){return source.profile(sc,p,lead,n);}
   public String nativeAuthProof(CorrectedOriginScope sc,CorrectedGuardianSurveyHost.Run run,long n){return source.nativeAuthProof(sc,run,n);}
   public boolean publish(byte[] raw,String mac){return !retired&&lifecyclePort.publish(raw,mac);}
   public void abandoned(UUID run){source.abandoned(run);}
  },surveyKey,surveyPin,anchorBytes,physical,this::active,()->!retired&&token.active());if(survey==null)throw new IllegalStateException("exact actual survey authority not armed");
  spawn=GuardianSelectedSpawnHost.candidate(true,world,new GuardianSelectedSpawnHost.Host(){
   public boolean exactCurrent(GuardianSelectedNativeScope.Permit p,class_3218 w,long t){return w==world&&exact(p,t)&&source.exactCurrent(p,w,t);}
   public boolean originalSeats(GuardianSelectedNativeScope.Permit p,List<class_3222> actors,long t){return originals(p,actors,t);}
   public boolean durablePrepared(GuardianSelectedSpawnHost.Prepared p,long t){return exact(p.permit(),t)&&lifecyclePort.insertion(p)!=null;}
   public boolean beginInsertion(GuardianSelectedSpawnHost.Prepared p,long t){return exact(p.permit(),t)&&insertion(p,t,true);}
   public boolean durableBound(GuardianSelectedSpawnHost.Bound b,long t){return exact(b.prepared().permit(),t)&&lifecyclePort.battle(b)!=null;}
   public void prepared(GuardianSelectedSpawnHost.Prepared p){if(active()&&lifecyclePort.prepared(p))source.prepared(p);else source.uncertain(p);}
   public void bound(GuardianSelectedSpawnHost.Bound b){if(active()&&lifecyclePort.bound(b))source.bound(b);}
   public void uncertain(GuardianSelectedSpawnHost.Prepared p){source.uncertain(p);}
  },permitKey,permitPin);
  if(spawn==null)throw new IllegalStateException("actual selected guardian native spawn refused");
  bridge=GuardianSelectedRuntimeBridge.arm(true,world,spawn,new GuardianSelectedRuntimeBridge.Host(){
   public boolean deploymentCurrent(class_3218 w,long t){return w==world&&current(t);}
   public boolean insertionDue(GuardianSelectedSpawnHost.Prepared p,long t){return exact(p.permit(),t)&&insertion(p,t,false);}
   public GuardianSelectedBattleSession battle(GuardianSelectedSpawnHost.Bound b,long t){return battleSession(b,t);}
   public GuardianSelectedCompletion completion(GuardianSelectedBattleSession.Terminal t,long now){return completionSession(t,now);}
   public void retired(String run){source.retired(run);}
   public void unreturned(GuardianSelectedBattleSession.Terminal terminal,long now){source.unreturned(terminal,now);}
   public void completed(String run){lifecyclePort.forget(run);}
  });if(bridge==null)throw new IllegalStateException("actual guardian native bridge refused");
 }
 private boolean insertion(GuardianSelectedSpawnHost.Prepared p,long t,boolean begin){var wire=lifecyclePort.insertion(p);return due!=null&&wire!=null&&due.insertion(p,wire.raw(),wire.tag(),t,begin);}
 private boolean battle(GuardianSelectedSpawnHost.Bound b,long t,boolean begin){var wire=lifecyclePort.battle(b);return due!=null&&wire!=null&&due.battle(b,wire.raw(),wire.tag(),t,begin);}
 private GuardianSelectedBattleSession battleSession(GuardianSelectedSpawnHost.Bound b,long tick){
  var p=b.prepared().permit();if(!originals(p,b.actors(),tick)||!source.current(b,tick)||!battle(b,tick,false))return null;
  var leads=new ArrayList<GuardianSelectedBattleSession.Lead>();for(int i=0;i<b.actors().size();i++){var a=b.actors().get(i);var store=Cobblemon.INSTANCE.getStorage().getParty(a);var m=store.get(p.seats().get(i).lead());if(m==null||!source.exactLead(b,i,a,m,tick))return null;leads.add(new GuardianSelectedBattleSession.Lead(a,store,m));}
  return GuardianSelectedBattleSession.candidate(true,spawn,b,new GuardianSelectedBattleSession.Host(){
   public boolean current(GuardianSelectedSpawnHost.Bound x,long t){return x==b&&originals(p,b.actors(),t)&&source.current(x,t);}
   public boolean exactLead(GuardianSelectedSpawnHost.Bound x,int seat,class_3222 a,Pokemon m,long t){return x==b&&current(x,t)&&source.exactLead(x,seat,a,m,t);}
   public boolean beginBattle(GuardianSelectedSpawnHost.Bound x,long t){return x==b&&current(x,t)&&battle(x,t,true);}
   public boolean publishTerminal(byte[] raw,String mac){return !retired&&token.active()&&lifecyclePort.publish(raw.clone(),mac);}
   public void uncertain(GuardianSelectedSpawnHost.Bound x){source.uncertain(x);}
  },world,leads,terminalKey,terminalPin,permitPin);
 }
 private GuardianSelectedCompletion completionSession(GuardianSelectedBattleSession.Terminal terminal,long now){
  if(!current(now)||!scope.fields().equals(terminal.bound().prepared().permit().scope())||!lifecyclePort.retained(CorrectedGuardianLifecyclePort.TERMINAL,terminal.digest()))return null;
  return GuardianSelectedCompletion.candidate(true,world,terminal,new GuardianSelectedCompletion.Host(){
   public boolean exactDurableTerminal(GuardianSelectedBattleSession.Terminal t,long n){return terminal==t&&current(n)&&lifecyclePort.retained(CorrectedGuardianLifecyclePort.TERMINAL,t.digest());}
   public boolean originalCurrent(GuardianSelectedBattleSession.Terminal t,int role,class_3222 a,long n){return exactDurableTerminal(t,n)&&a!=null&&!Stage33OwnerFreezeHooks.frozen(a)&&source.originalCurrent(t,role,a,n);}
   public boolean durableEgg(GuardianSelectedBattleSession.Terminal t,String sha,long n){return terminal==t&&active()&&lifecyclePort.retained(CorrectedGuardianLifecyclePort.EGG,sha);}
   public boolean publish(byte[] raw,String mac){return !retired&&token.active()&&lifecyclePort.publish(raw.clone(),mac);}
  },completionKey,completionPin,returnGeometry,eggGeometry);
 }
 public boolean activated(CorrectedWoodlandRuntimeComposition.Token a){return a==token&&active()&&survey!=null&&survey.ready()&&spawn!=null&&spawn.attached()&&bridge!=null&&bridge.attached();}
 public void tick(MinecraftServer s,CorrectedWoodlandRuntimeComposition.Token a){
  if(s!=server||a!=token||!active())throw new IllegalStateException("wrong PARTY_DUNGEON composition");activate();if(!activated(a))throw new IllegalStateException("selected guardian native bridge lost readiness");lifecyclePort.pump();survey.tick();long n=world.method_8510();if(last!=Long.MIN_VALUE&&n-last<5)return;last=n;
  var q=lifecyclePort.next(world,n);if(q==null)return;var p=GuardianSelectedNativeScope.verify(scope.fields(),q.raw(),q.tag(),permitKey,n);if(p==null||!originals(p,q.actors(),n))return;
  byte[] g=(p.mode()==GuardianSelectedNativeScope.Mode.solo?soloGeometry:pairGeometry).get(p.site());if(g==null)return;
  if(bridge.prepare(scope.fields(),q.raw(),q.tag(),pairSelection,soloSelection,lowerProfiles.get(p.site()),g,q.actors())!=null)lifecyclePort.consumePermit(p.run());
 }
 public void join(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s!=server||!activated(a))throw new IllegalStateException("party dungeon not armed before client");source.joined(s,p);}
 public void leave(MinecraftServer s,class_3222 p,CorrectedWoodlandRuntimeComposition.Token a){if(s==server&&activated(a))source.left(s,p);}
 public void retire(){if(retired)return;retired=true;var b=bridge;var sp=spawn;Runnable stop=()->{if(survey!=null)survey.close();if(due!=null)due.close();if(lifecyclePort!=null)lifecyclePort.close();Arrays.fill(spawnKey,(byte)0);Arrays.fill(dueKey,(byte)0);if(b!=null)b.close();else if(sp!=null)sp.close();Arrays.fill(permitKey,(byte)0);Arrays.fill(terminalKey,(byte)0);Arrays.fill(completionKey,(byte)0);};if(server==null||server.method_18854())stop.run();else server.execute(stop);}
}
