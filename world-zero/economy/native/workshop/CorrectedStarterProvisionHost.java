package origins.workshop;
import java.util.*;
import java.nio.file.Path;
import java.nio.charset.StandardCharsets;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.*;
/** Concrete starter issuing source from independently released ORIGIN
 * native profile and actual canonical court. No scoreboard-only class,
 * no legacy issued tag conversion, no unrelated profession authority. */
final class CorrectedStarterProvisionHost implements CorrectedProfessionNativeTransport.Host,CorrectedStarterToolCommonHost.Independent,CorrectedWorkshopCommonHost.Independent,CorrectedStarterKitCommonHost.Independent,CorrectedRecurringToolCommonHost.Independent,CorrectedFoodCommonHost.Independent,CorrectedCookCommonHost.Independent,CorrectedAlchemyCommonHost.Independent,CorrectedSalveCommonHost.Independent,CorrectedFrostironBraceCommonHost.Independent {
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;
 private final java.util.concurrent.atomic.AtomicBoolean cookRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedCookRuntimeCache cookCache;private CorrectedCookRuntimeSource cook;private Path cookMailbox;private java.util.concurrent.Executor cookExecutor;private long cookPoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean alchemyRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedAlchemyRuntimeCache alchemyCache;private CorrectedAlchemyRuntimeSource alchemy;private Path alchemyMailbox;private java.util.concurrent.Executor alchemyExecutor;private long alchemyPoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean braceRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedBraceRuntimeCache braceCache;private CorrectedBraceRuntimeSource brace;private Path braceMailbox;private java.util.concurrent.Executor braceExecutor;private long bracePoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean salveRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedSalveRuntimeCache salveCache;private CorrectedSalveRuntimeSource salve;private Path salveMailbox;private java.util.concurrent.Executor salveExecutor;private long salvePoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean foodRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedFoodRuntimeCache foodCache;private CorrectedFoodRuntimeSource food;private Path foodMailbox;private java.util.concurrent.Executor foodExecutor;private long foodPoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean recurringRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedRecurringRuntimeCache recurringCache;private CorrectedRecurringRuntimeSource recurring;private Path recurringMailbox;private java.util.concurrent.Executor recurringExecutor;private long recurringPoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean starterRead=new java.util.concurrent.atomic.AtomicBoolean();private CorrectedStarterCustodyCache starterCache;private CorrectedStarterHarvestSource starterHarvest;private Path starterMailbox;private java.util.concurrent.Executor starterExecutor;private long starterPoll=-1;
 private final java.util.concurrent.atomic.AtomicBoolean frostironRead=new java.util.concurrent.atomic.AtomicBoolean();
 private origins.huntxp.CorrectedCharacterTalentUnit earnedCharacter;private CorrectedFrostironRuntimeCache frostironCache;private java.util.concurrent.Executor frostironExecutor;private Path frostironMailbox;private long frostironPoll=-1;
 private final CorrectedOriginPrivateAdmission origin;private final Path dir;private CorrectedWorkshopNativeSource workshop;private CorrectedStarterRepairSource repair;private CorrectedFrostironRuntimeSource frostiron;private final CorrectedOwnerCoordinatorCache cache;
 CorrectedStarterProvisionHost(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOriginPrivateAdmission origin,CorrectedOwnerCoordinatorCache cache){
  if(s==null||w==null||f==null||origin==null||cache==null||!s.method_18854()||w.method_8503()!=s||!f.accepts(s,f.scope()))throw new IllegalArgumentException("exact active Woodland starter source");
  server=s;world=w;fence=f;this.origin=origin;this.cache=cache;dir=s.method_27050(class_5218.field_24182).toAbsolutePath().normalize();
  if(!"playerdata".equals(dir.getFileName().toString()))throw new IllegalArgumentException("exact actual player data directory");
 }
 @Override public boolean retainedActualSession(class_3218 w,class_3222 p,UUID session){return w==world&&fence.accepts(server,fence.scope())&&CorrectedLiveOwnerFenceHost.authenticatedNative(server,w,p)&&session!=null&&session.equals(p.method_45163().comp_1085());}
 @Override public Path playerData(class_3218 w){return w==world&&fence.accepts(server,fence.scope())?dir:null;}
 @Override public Path directory(class_3218 w){return playerData(w);}
 @Override public String exactApprovedRuntime(class_3218 w,class_3222 p){return p!=null&&p.method_45163()!=null&&retainedActualSession(w,p,p.method_45163().comp_1085())?fence.scope().runtime():null;}
 @Override public CorrectedProfessionNativeTransport.RepairWitness independentlyVerifiedRepair(class_3218 w,class_3222 p,String lane,int grade,boolean residual){return lane.equals("FROSTIRON_BRACE")?brace==null||residual?null:brace.request(w,p,grade):lane.equals("STARTER_REPAIR_CRAFT")?(repair==null?null:repair.request(w,p,lane,grade,residual)):(recurring==null?null:recurring.request(w,p,lane,grade,residual));}
 private CorrectedProfessionNativeTransport.IssueWitness issue(class_3218 w,class_3222 player,CorrectedOriginPrivateAdmission.ReleasedProfile profile){
  try{
   if(profile==null||player==null||player.method_45163()==null||!retainedActualSession(w,player,player.method_45163().comp_1085())||!NativeCaptureStockReceipt.hash(profile.receiptSha()))return null;
   var f=profile.proof().fields();UUID session=player.method_45163().comp_1085();String owner=player.method_5667().toString().replace("-","");
   if(!owner.equals(f.get("actor"))||!session.toString().replace("-","").equals(f.get("session"))||!Set.of("CLASS","MOUTH","FIELD","PAID").contains(f.get("phase"))||!(f.get("role") instanceof Number role)||role.intValue()<1||role.intValue()>6||!(f.get("nativeProfileSha") instanceof String psha)||!NativeCaptureStockReceipt.hash(psha)||!(f.get("observed") instanceof Number tick)||tick.longValue()!=w.method_8510())return null;
   int realm=List.of("articuno","zapdos","moltres").indexOf(f.get("realm"))+1;if(realm<1)return null;
   var court=WorkshopAdmission.Realm.values()[realm-1];
   if(!WorkshopAdmission.exactCourt(w,court)||!CorrectedStarterToolWriter.near(court,player.method_23317(),player.method_23318(),player.method_23321())||NativeGatherCallback.score(w,player,"owz_realm")!=realm||NativeGatherCallback.score(w,player,"owpa_home")!=realm||NativeGatherCallback.score(w,player,"owz_entry_safe")!=0||!player.method_24828()||!CorrectedStarterToolWriter.oldOff(w))return null;
   // Stable single issuer identity, independent released origin receipt and
   // exact canonical issuer/court. Does not vary with request tick or slot.
   var sc=fence.scope();
   var b=new TreeMap<String,Object>();b.put("domain","ORIGINS-CORRECTED-STARTER-ISSUER-WITNESS-V1");b.put("stage",sc.stage());b.put("geometry",sc.geometry());b.put("packset",sc.packset());b.put("world",sc.world().toString());b.put("deployment",sc.deployment().toString());b.put("owner",player.method_5667().toString());b.put("realm",realm);b.put("role",role.intValue());b.put("originReceipt",profile.receiptSha());b.put("issuer",CorrectedStarterToolReceipt.ISSUER);
   String witness=FinalPhysicalStageScope.digest(new com.google.gson.Gson().toJson(b).getBytes(StandardCharsets.US_ASCII));
   return new CorrectedProfessionNativeTransport.IssueWitness(session,realm,role.intValue(),profile.receiptSha(),witness);
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 @Override public CorrectedProfessionNativeTransport.IssueWitness independentlyVerifiedStarterClassCourt(class_3218 w,class_3222 p){
  return p!=null&&!fence.frozen(p.method_5667())?issue(w,p,origin.currentProfile(p)):null;
 }
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket ticket,String runtime){
  try{
   if(ticket==null||!CorrectedStarterToolWriter.exact(ticket)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
   var m=ticket.mark();var i=m.identity();var e=m.evidence();
   var plan=cache.activePlan(p.method_5667(),UUID.fromString(i.nonce()),"STARTED");if(plan==null)return false;
   var now=issue(w,p,origin.retainedProfile(p,e.originClassProof(),plan));
   return now!=null&&now.session().toString().equals(i.session())&&p.method_5667().toString().equals(i.owner())&&now.realm()==e.realm()&&now.role()==e.role()&&now.originClassProof().equals(e.originClassProof())&&now.issuerWitness().equals(e.issuerWitness())&&fence.frozen(p.method_5667())&&m.scope().source().equals("5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173");
  }catch(RuntimeException|LinkageError refused){return false;}
 }
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedStarterToolWriter.Ticket ticket,String runtime,CorrectedNativeOwnerFence.WriteToken token){
  try{
   if(ticket==null||token==null||!fence.stillFrozen(token)||!CorrectedStarterToolWriter.exact(ticket)||!Objects.equals(runtime,exactApprovedRuntime(w,p)))return false;
   var m=ticket.mark();var i=m.identity();var e=m.evidence();var plan=token.plan();
   var now=issue(w,p,origin.retainedProfile(p,e.originClassProof(),token));
   return now!=null&&plan.nonce().toString().equals(i.nonce())&&plan.intent().equals(i.intent())&&now.session().toString().equals(i.session())&&p.method_5667().toString().equals(i.owner())&&now.realm()==e.realm()&&now.role()==e.role()&&now.originClassProof().equals(e.originClassProof())&&now.issuerWitness().equals(e.issuerWitness())&&m.scope().source().equals("5ee64492d5ad3d50c93c2df1ce9f3fe84cebbe89fc7a119e58b072b372b25173");
  }catch(RuntimeException|LinkageError refused){return false;}
 }

 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String runtime){return repair!=null&&repair.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedStarterKitWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return repair!=null&&repair.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}
 @Override public boolean exactPaidSourceAndPriorWear(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t){return recurring!=null&&recurring.exactPaidSourceAndPriorWear(w,p,t);}
 @Override public boolean exactPaidSourceAfterClaim(class_3218 w,class_3222 p,CorrectedRecurringToolWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return recurring!=null&&recurring.exactPaidSourceAfterClaim(w,p,t,token);}
 boolean bindRecurringMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor,net.fabricmc.fabric.api.attachment.v1.AttachmentType<CorrectedStarterToolReceipt.Mark> type){
  if(recurring!=null||starterCache==null||earnedCharacter==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedRecurringRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedRecurringRuntimeSource(server,world,fence,cache,origin,earnedCharacter,starterCache,c,type);
   recurring=source;recurringCache=c;recurringExecutor=executor;recurringMailbox=privateRoot.resolve("recurring-runtime.cache");return true;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshRecurringMailbox(){
  if(recurringCache==null||!server.method_18854())return;long tick=world.method_8510();if(recurringPoll>=0&&tick>=recurringPoll&&tick-recurringPoll<3)return;
  if(!recurringRead.compareAndSet(false,true))return;recurringPoll=tick;
  try{recurringExecutor.execute(()->{try{recurringCache.refresh(recurringMailbox,dir.getParent());}finally{recurringRead.set(false);}});}catch(RuntimeException rejected){recurringRead.set(false);}
 }
 @Override public CorrectedProfessionNativeTransport.CookWitness independentlyVerifiedCook(class_3218 w,class_3222 p,int realm,int quality){return cook==null?null:cook.request(w,p,realm,quality);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedCookPaidWriter.Ticket t,String runtime){return cook!=null&&cook.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedCookPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return cook!=null&&cook.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}
 boolean bindCookMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor){
  if(cook!=null||food==null||earnedCharacter==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedCookRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedCookRuntimeSource(server,world,fence,cache,origin,earnedCharacter,c);cook=source;cookCache=c;cookExecutor=executor;cookMailbox=privateRoot.resolve("cook-runtime.cache");return true;}catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshCookMailbox(){
  if(cookCache==null||!server.method_18854())return;long tick=world.method_8510();if(cookPoll>=0&&tick>=cookPoll&&tick-cookPoll<3)return;if(!cookRead.compareAndSet(false,true))return;cookPoll=tick;
  try{cookExecutor.execute(()->{try{cookCache.refresh(cookMailbox,dir.getParent());}finally{cookRead.set(false);}});}catch(RuntimeException rejected){cookRead.set(false);}
 }
 CorrectedStarterCustodyCache.Head starterHead(UUID owner,long tick){return starterCache==null?null:starterCache.head(owner,tick);}
 CorrectedFoodRuntimeCache.Head foodHead(UUID owner,long tick){return foodCache==null?null:foodCache.head(owner,tick);}
 CorrectedCookRuntimeCache.Owner cookHead(UUID owner,long tick){return cookCache==null?null:cookCache.owner(owner,tick);}
 @Override public CorrectedProfessionNativeTransport.AlchemyWitness independentlyVerifiedAlchemy(class_3218 w,class_3222 p,int realm,int quality,UUID nonce){return alchemy==null?null:alchemy.request(w,p,realm,quality,nonce);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedAlchemyPaidWriter.Ticket t,String runtime){return alchemy!=null&&alchemy.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedAlchemyPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return alchemy!=null&&alchemy.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}
 boolean bindAlchemyMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor){
  if(alchemy!=null||food==null||earnedCharacter==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedAlchemyRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedAlchemyRuntimeSource(server,world,fence,cache,origin,earnedCharacter,c);alchemy=source;alchemyCache=c;alchemyExecutor=executor;alchemyMailbox=privateRoot.resolve("alchemy-runtime.cache");return true;}catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshAlchemyMailbox(){
  if(alchemyCache==null||!server.method_18854())return;long tick=world.method_8510();if(alchemyPoll>=0&&tick>=alchemyPoll&&tick-alchemyPoll<3)return;if(!alchemyRead.compareAndSet(false,true))return;alchemyPoll=tick;
  try{alchemyExecutor.execute(()->{try{alchemyCache.refresh(alchemyMailbox,dir.getParent());}finally{alchemyRead.set(false);}});}catch(RuntimeException rejected){alchemyRead.set(false);}
 }
 CorrectedAlchemyRuntimeCache.Owner alchemyHead(UUID owner,long tick){return alchemyCache==null?null:alchemyCache.owner(owner,tick);}
 @Override public boolean exactPaidCommercialAndTimber(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t){return brace!=null&&brace.exactPaidCommercialAndTimber(w,p,t);}
 @Override public boolean exactPaidCommercialAndTimberAfterClaim(class_3218 w,class_3222 p,CorrectedFrostironBraceWriter.Ticket t,CorrectedNativeOwnerFence.WriteToken token){return brace!=null&&brace.exactPaidCommercialAndTimberAfterClaim(w,p,t,token);}
 boolean bindBraceMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor){
  if(brace!=null||food==null||earnedCharacter==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedBraceRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedBraceRuntimeSource(server,world,fence,cache,origin,earnedCharacter,c);brace=source;braceCache=c;braceExecutor=executor;braceMailbox=privateRoot.resolve("brace-runtime.cache");return true;}catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshBraceMailbox(){
  if(braceCache==null||!server.method_18854())return;long tick=world.method_8510();if(bracePoll>=0&&tick>=bracePoll&&tick-bracePoll<3)return;if(!braceRead.compareAndSet(false,true))return;bracePoll=tick;
  try{braceExecutor.execute(()->{try{braceCache.refresh(braceMailbox,dir.getParent());}finally{braceRead.set(false);}});}catch(RuntimeException rejected){braceRead.set(false);}
 }
 CorrectedBraceRuntimeCache.Owner braceHead(UUID owner,long tick){return braceCache==null?null:braceCache.owner(owner,tick);}
 @Override public boolean retainedSalve(class_3218 w,class_3222 p,CorrectedProfessionNativeTransport.SalveWitness witness,CorrectedOwnerPermit.Plan plan){return salve!=null&&salve.retained(w,p,witness,plan);}
 @Override public CorrectedProfessionNativeTransport.SalveWitness independentlyVerifiedSalve(class_3218 w,class_3222 p,int quality){return salve==null?null:salve.request(w,p,quality);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String runtime){return salve!=null&&salve.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedSalveUseWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return salve!=null&&salve.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}
 boolean bindSalveMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor,origins.fishing.CorrectedMeltwaterPhysicalReview.Custody review){
  if(salve!=null||food==null||earnedCharacter==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedSalveRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedSalveRuntimeSource(server,world,fence,cache,origin,earnedCharacter,c,review);salve=source;salveCache=c;salveExecutor=executor;salveMailbox=privateRoot.resolve("salve-runtime.cache");return true;}catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshSalveMailbox(){
  if(salveCache==null||!server.method_18854())return;long tick=world.method_8510();if(salvePoll>=0&&tick>=salvePoll&&tick-salvePoll<3)return;if(!salveRead.compareAndSet(false,true))return;salvePoll=tick;
  try{salveExecutor.execute(()->{try{salveCache.refresh(salveMailbox,dir.getParent());}finally{salveRead.set(false);}});}catch(RuntimeException rejected){salveRead.set(false);}
 }
 @Override public boolean verifiedCorrectedReview(class_3218 w,String stage,String geometry,String packset,String source,String region,String packet){return salve!=null&&salve.verifiedCorrectedReview(w,stage,geometry,packset,source,region,packet);}
 CorrectedSalveRuntimeCache.Owner salveHead(UUID owner,long tick){return salveCache==null?null:salveCache.owner(owner,tick);}
 CorrectedFrostironRuntimeCache.Owner frostironHead(UUID owner,long tick){return frostironCache==null?null:frostironCache.owner(owner,tick);}
 CorrectedRecurringRuntimeCache.Owner recurringHead(UUID owner,long tick){return recurringCache==null?null:recurringCache.owner(owner,tick);}
 CorrectedFoodRuntimeSource foodHitSource(){return food;}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String runtime){return food!=null&&food.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedFoodHarvestWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return food!=null&&food.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}
 boolean bindFoodMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor,net.fabricmc.fabric.api.attachment.v1.AttachmentType<CorrectedStarterToolReceipt.Mark> type){
  if(food!=null||starterCache==null||earnedCharacter==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedFoodRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedFoodRuntimeSource(server,world,fence,cache,origin,earnedCharacter,starterCache,c,type);food=source;foodCache=c;foodExecutor=executor;foodMailbox=privateRoot.resolve("food-runtime.cache");return true;}catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshFoodMailbox(){
  if(foodCache==null||!server.method_18854())return;long tick=world.method_8510();if(foodPoll>=0&&tick>=foodPoll&&tick-foodPoll<3)return;if(!foodRead.compareAndSet(false,true))return;foodPoll=tick;
  try{foodExecutor.execute(()->{try{foodCache.refresh(foodMailbox,dir.getParent());}finally{foodRead.set(false);}});}catch(RuntimeException rejected){foodRead.set(false);}
 }
 CorrectedProfessionRuntimeClock runtimeClock(UUID boot,javax.crypto.SecretKey key,Path root,Object rootKey,java.util.concurrent.Executor executor){try{return new CorrectedProfessionRuntimeClock(server,world,fence,boot,key,root,rootKey,executor);}catch(RuntimeException|LinkageError denied){return null;}}
 CorrectedStarterHarvestSource starterHitSource(){return starterHarvest;}
 boolean bindStarterWorkshopMailbox(javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor,net.fabricmc.fabric.api.attachment.v1.AttachmentType<CorrectedStarterToolReceipt.Mark> type){
  if(workshop!=null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedStarterCustodyCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedWorkshopNativeSource(server,world,fence,cache,origin,c,type);var harvest=new CorrectedStarterHarvestSource(fence,c,type);
   if(!bindWorkshop(source))return false;starterCache=c;starterHarvest=harvest;starterExecutor=executor;starterMailbox=privateRoot.resolve("starter-custody.cache");return true;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshStarterMailbox(){
  if(starterCache==null||!server.method_18854())return;long tick=world.method_8510();if(starterPoll>=0&&tick>=starterPoll&&tick-starterPoll<3)return;
  if(!starterRead.compareAndSet(false,true))return;starterPoll=tick;
  try{starterExecutor.execute(()->{try{starterCache.refresh(starterMailbox,dir.getParent());}finally{starterRead.set(false);}});}catch(RuntimeException rejected){starterRead.set(false);}
 }
 boolean workshopBound(){return workshop!=null;}
 boolean bindWorkshop(CorrectedWorkshopNativeSource source){if(workshop!=null||source==null)return false;if(earnedCharacter!=null&&!source.bindCharacter(earnedCharacter))return false;repair=source.repairSource();workshop=source;return true;}
 @Override public CorrectedProfessionNativeTransport.WorkshopWitness independentlyVerifiedWorkshop(class_3218 w,class_3222 p,String recipe,int grade){return workshop==null?null:workshop.request(w,p,recipe,grade);}
 @Override public boolean exactStageGateAndSource(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String runtime){return workshop!=null&&workshop.exactStageGateAndSource(w,p,t,runtime);}
 @Override public boolean exactStageGateAndSourceAfterClaim(class_3218 w,class_3222 p,CorrectedWorkshopPaidWriter.Ticket t,String runtime,CorrectedNativeOwnerFence.WriteToken token){return workshop!=null&&workshop.exactStageGateAndSourceAfterClaim(w,p,t,runtime,token);}

 boolean bindFrostiron(CorrectedFrostironRuntimeSource source){if(source==null||frostiron!=null)return false;frostiron=source;return true;}
 boolean bindFrostironMailbox(origins.huntxp.CorrectedCharacterTalentUnit character,javax.crypto.SecretKey key,UUID boot,Path privateRoot,java.util.concurrent.Executor executor){
  if(frostiron!=null||character==null||privateRoot==null||!privateRoot.isAbsolute()||executor==null||!server.method_18854())return false;
  try{var c=new CorrectedFrostironRuntimeCache(fence.scope(),boot,Thread.currentThread(),key);var source=new CorrectedFrostironRuntimeSource(server,world,fence,character,origin,c);
   if(workshop!=null&&!workshop.bindCharacter(character))return false;if(!bindFrostiron(source))return false;earnedCharacter=character;frostironCache=c;frostironExecutor=executor;frostironMailbox=privateRoot.resolve("frostiron-runtime.cache");return true;
  }catch(RuntimeException|LinkageError denied){return false;}
 }
 void refreshFrostironMailbox(){
  if(frostironCache==null||!server.method_18854())return;long tick=world.method_8510();if(frostironPoll>=0&&tick>=frostironPoll&&tick-frostironPoll<3)return;
  if(!frostironRead.compareAndSet(false,true))return;frostironPoll=tick;
  try{frostironExecutor.execute(()->{try{frostironCache.refresh(frostironMailbox,dir.getParent());}finally{frostironRead.set(false);}});}catch(RuntimeException rejected){frostironRead.set(false);}
 }
 CorrectedFrostironRuntimeSource frostiron(){return frostiron;}
 @Override public String commercialMarkerProof(class_3218 w,class_3222 p,class_8150 m){return frostiron==null?null:frostiron.markerProof(w,p,m);}

}
