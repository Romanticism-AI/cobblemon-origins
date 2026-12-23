package origins.nativeproof;
import com.cobblemon.mod.common.Cobblemon;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import java.util.function.BooleanSupplier;
import java.nio.file.Path;
import net.minecraft.*;
import origins.qa.lifecycle.Stage33OwnerFreezeHooks;
/** Native survey before selected guardian admission. No permit issuance, scoreboard mutation, or reward. */
final class CorrectedGuardianSurveyHost implements AutoCloseable {
 static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-GUARDIAN-SURVEY-V1";
 record Profile(UUID actor,UUID session,UUID lead,String realm,int level,String root,String species,String className,String profileProofSha){Map<String,Object> wire(){return new TreeMap<>(Map.of("actor",FiftyRegionalAdmission.hex(actor),"session",FiftyRegionalAdmission.hex(session),"lead",FiftyRegionalAdmission.hex(lead),"realm",realm,"level",level,"root",root,"species",species,"className",className,"profileProofSha",profileProofSha));}}
 record Run(UUID run,UUID nonce,int nativeNonce,String site,long expires,List<class_3222> actors,List<UUID> leads){Run{actors=List.copyOf(actors);leads=List.copyOf(leads);}}
 interface Host{
  Run next(CorrectedOriginScope scope,class_3218 world,long now,Set<UUID> excludedRuns);
  boolean current(CorrectedOriginScope scope,class_3218 world,Run run,long now,Path physicalProviderDirectory);
  Stage33SurveyProgressWitness.PhysicalReview currentPhysicalReview(CorrectedOriginScope sc);
  Profile profile(CorrectedOriginScope scope,class_3222 actor,UUID lead,long now);
  String nativeAuthProof(CorrectedOriginScope scope,Run run,long now);
  boolean publish(byte[] raw,String mac);
  void abandoned(UUID run);
 }
 private static final class Work {final Run run;final List<Profile> original;final Stage33SurveyProgressWitness.Native observer;final long start;final List<List<Object>> transitions=new ArrayList<>();final AtomicBoolean busy=new AtomicBoolean();volatile byte[] raw;volatile boolean finished;Work(Run r,List<Profile> p,Stage33SurveyProgressWitness.Native n,long start){run=r;original=List.copyOf(p);observer=n;this.start=start;}}
 private final CorrectedOriginScope scope;private final class_3218 world;private final Host host;private final byte[] key,anchors;private final Stage33SurveyProgressWitness.PhysicalReview physical;private final Map<String,Stage33SurveyProgressWitness.Site> catalog;private final BooleanSupplier nativeCurrent,workerCurrent;
 private final Map<UUID,Work> active=new HashMap<>();private final Set<UUID> burned=new HashSet<>();private final ThreadPoolExecutor worker=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(9),r->{var t=new Thread(r,"origins-corrected-survey-spool");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());private volatile boolean closed;
 private CorrectedGuardianSurveyHost(CorrectedOriginScope sc,class_3218 w,Host h,byte[] key,byte[] anchors,Stage33SurveyProgressWitness.PhysicalReview p,Map<String,Stage33SurveyProgressWitness.Site> catalog,BooleanSupplier n,BooleanSupplier b){scope=sc;world=w;host=h;this.key=key.clone();this.anchors=anchors.clone();physical=p;this.catalog=catalog;nativeCurrent=n;workerCurrent=b;}
 static CorrectedGuardianSurveyHost candidate(boolean explicit,CorrectedOriginScope sc,class_3218 w,Host h,byte[] key,String pin,byte[] anchors,Stage33SurveyProgressWitness.PhysicalReview p,BooleanSupplier nativeCurrent,BooleanSupplier workerCurrent){try{if(!explicit||sc==null||!sc.exact()||w==null||h==null||key==null||key.length!=32||Arrays.equals(key,new byte[32])||!Stage33SoloGuardianEventExporter.sha(key).equals(pin)||p==null||nativeCurrent==null||workerCurrent==null||!nativeCurrent.getAsBoolean()||!Stage33ReturnEventExporter.context(w))return null;return new CorrectedGuardianSurveyHost(sc,w,h,key,anchors,p,Stage33SurveyProgressWitness.catalog(anchors),nativeCurrent,workerCurrent);}catch(Exception|LinkageError denied){return null;}}
 boolean ready(){return !closed&&nativeCurrent.getAsBoolean()&&Stage33ReturnEventExporter.context(world)&&!worker.isShutdown();}
 private Profile profile(Run r,int i,long now){var a=r.actors().get(i);var lead=r.leads().get(i);var site=catalog.get(r.site());if(a==null||lead==null||a.method_45163()==null||Stage33OwnerFreezeHooks.frozen(a))return null;var store=Cobblemon.INSTANCE.getStorage().getParty(a);var m=store.get(lead);var p=host.profile(scope,a,lead,now);
  if(m==null||p==null||!p.actor().equals(a.method_5667())||!p.session().equals(a.method_45163().comp_1085())||!p.lead().equals(m.getUuid())||!p.actor().equals(m.getOwnerUUID())||m.isBattleClone()||m.getCurrentHealth()<1||m.getSpecies()==null||m.getForm()!=m.getSpecies().getStandardForm()||!p.species().equals(m.getSpecies().getResourceIdentifier().toString())||p.level()<site.minimum()||p.level()>10||!p.realm().equals(List.of("articuno","zapdos","moltres").get(site.realm()-1))||!p.root().matches("F(00[1-9]|0[1-8][0-9]|090)")||!Set.of("Guardian","Warrior","Rogue","Hunter","Mage","Priest").contains(p.className())||!FiftyRegionalAdmission.digest(p.profileProofSha()))return null;return p;
 }
 private static boolean same(Profile a,Profile b){return a!=null&&b!=null&&a.actor().equals(b.actor())&&a.session().equals(b.session())&&a.lead().equals(b.lead())&&a.realm().equals(b.realm())&&a.level()==b.level()&&a.root().equals(b.root())&&a.species().equals(b.species())&&a.className().equals(b.className());}
 private boolean current(Run r,List<Profile> originals,long now,Path path){if(!ready()||world.method_8510()!=now||now>=r.expires()||!host.current(scope,world,r,now,path))return false;try{for(int i=0;i<originals.size();i++)if(!same(originals.get(i),profile(r,i,now)))return false;return true;}catch(RuntimeException|LinkageError denied){return false;}}
 private void open(Run r,long now){try{
  if(r==null||!FiftyRegionalAdmission.real(r.run())||!FiftyRegionalAdmission.real(r.nonce())||r.nativeNonce()<=0||r.expires()<=now||r.expires()-now>12000||r.expires()>Integer.MAX_VALUE||!catalog.containsKey(r.site())||r.actors().size()!=r.leads().size()||!GuardianSelectedNativeScope.site(r.site(),r.actors().size()==1?GuardianSelectedNativeScope.Mode.solo:GuardianSelectedNativeScope.Mode.pair,r.actors().size())||burned.contains(r.run())||active.size()>=9||burned.size()>=100000||!host.current(scope,world,r,now,physical.path()))return;
  var distinct=new HashSet<UUID>(List.of(scope.world(),scope.deployment(),r.run(),r.nonce()));if(distinct.size()!=4)return;var f=class_8609.class.getDeclaredField("field_45013");if(!f.trySetAccessible())return;var sessions=new ArrayList<Stage33ReturnPathWitness.Session>();var profiles=new ArrayList<Profile>();
  for(int i=0;i<r.actors().size();i++){var p=profile(r,i,now);if(p==null||!distinct.add(p.actor())||!distinct.add(p.session())||!distinct.add(p.lead())||active.values().stream().flatMap(x->x.original.stream()).anyMatch(x->x.actor().equals(p.actor())||x.session().equals(p.session())||x.lead().equals(p.lead())))return;var s=Stage33ReturnEventExporter.session(world,r.actors().get(i),f);if(s==null)return;sessions.add(s);profiles.add(p);}
  var review=host.currentPhysicalReview(scope);if(review==null||!physical.path().equals(review.path()))return;
  var obs=Stage33SurveyProgressWitness.Native.openReviewed(true,anchors,r.site(),world,r.actors(),sessions,r.nativeNonce(),r.expires(),review,(actual,players,original,path,pack,anchor)->actual==world&&pack.equals(scope.packset())&&anchor.equals(Stage33SurveyProgressWitness.ANCHORS)&&current(r,profiles,world.method_8510(),path)).orElse(null);
  if(obs==null)return;burned.add(r.run());active.put(r.run(),new Work(r,profiles,obs,now));
 }catch(ReflectiveOperationException|RuntimeException|LinkageError denied){}}
 boolean holdsActor(UUID actor){return active.values().stream().anyMatch(w->w.original.stream().anyMatch(p->p.actor().equals(actor)));}
 private byte[] freeze(Work w,long now){if(w.transitions.size()!=4||!w.observer.complete())return null;var roster=new ArrayList<Map<String,Object>>();for(int i=0;i<w.original.size();i++){var p=profile(w.run,i,now);if(!same(w.original.get(i),p))return null;roster.add(p.wire());}String auth=host.nativeAuthProof(scope,w.run,now);if(!FiftyRegionalAdmission.digest(auth))return null;
  var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(scope.fields()));v.put("run",FiftyRegionalAdmission.hex(w.run.run()));v.put("nonce",FiftyRegionalAdmission.hex(w.run.nonce()));v.put("site",w.run.site());v.put("mode",w.original.size()==1?"solo":"pair");v.put("nativeNonce",w.run.nativeNonce());v.put("roster",roster);v.put("started",w.start);v.put("observed",now);v.put("expires",w.run.expires());v.put("anchors",Stage33SurveyProgressWitness.ANCHORS);v.put("transitions",List.copyOf(w.transitions));v.put("nativeAuthProofSha",auth);v.put("currentPuzzleProofSha",Stage33SoloGuardianEventExporter.sha(Stage33PairGuardianEventExporter.canonical(List.of("ORIGINS-STAGE33-NATIVE-ORDERED-PUZZLE-V1",new TreeMap<>(scope.fields()),FiftyRegionalAdmission.hex(w.run.run()),w.run.nativeNonce(),Stage33SurveyProgressWitness.ANCHORS,List.copyOf(w.transitions)))));return Stage33PairGuardianEventExporter.canonical(List.of(DOMAIN,v));
 }
 private void submit(Work w){if(w.raw==null||w.finished||!w.busy.compareAndSet(false,true))return;try{worker.execute(()->{try{if(!closed&&workerCurrent.getAsBoolean())w.finished=host.publish(w.raw.clone(),GuardianMultiReviewReceipt.mac(key,w.raw));}catch(RuntimeException|LinkageError pending){}finally{w.busy.set(false);}});}catch(RejectedExecutionException denied){w.busy.set(false);}}
 void tick(){if(!ready())throw new IllegalStateException("corrected survey host lost current scope");long now=world.method_8510();if(active.size()<9){var r=host.next(scope,world,now,Set.copyOf(burned));if(r!=null){open(r,now);if(!active.containsKey(r.run()))host.abandoned(r.run());}}
  for(var entry:List.copyOf(active.entrySet())){var w=entry.getValue();if(w.finished){active.remove(entry.getKey(),w);continue;}if(w.raw!=null){if(now-w.start>=12000){active.remove(entry.getKey(),w);host.abandoned(w.run.run());}else submit(w);continue;}
   if(now>=w.run.expires()||!current(w.run,w.original,now,physical.path())){active.remove(entry.getKey(),w);host.abandoned(w.run.run());continue;}
   try{var t=w.observer.tick().orElse(null);if(w.observer.retired()){active.remove(entry.getKey(),w);host.abandoned(w.run.run());continue;}if(t!=null){int i=w.transitions.size();if(i>=4||!Stage33SurveyProgressWitness.PHASES.get(i).equals(t.phase())||t.observed()!=now){active.remove(entry.getKey(),w);host.abandoned(w.run.run());continue;}w.transitions.add(List.of(t.phase(),t.observed(),t.activeRole()));}
    if(w.observer.complete()){w.raw=freeze(w,now);if(w.raw==null){active.remove(entry.getKey(),w);host.abandoned(w.run.run());}else submit(w);}
   }catch(RuntimeException|LinkageError denied){active.remove(entry.getKey(),w);host.abandoned(w.run.run());}
  }
 }
 @Override public void close(){if(closed)return;closed=true;for(var w:active.values())if(!w.finished)host.abandoned(w.run.run());active.clear();worker.shutdown();}
}
