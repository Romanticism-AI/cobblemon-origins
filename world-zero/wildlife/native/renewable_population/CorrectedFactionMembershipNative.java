package origins.nativeproof;
import com.google.gson.*;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import com.mojang.brigadier.builder.RequiredArgumentBuilder;
import java.nio.file.*;
import java.nio.file.attribute.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.concurrent.*;
import java.util.concurrent.atomic.AtomicBoolean;
import javax.crypto.spec.SecretKeySpec;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.CorrectedCharacterTalentUnit;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Actual authenticated request-only faction command. Native profile proof,
 * exact original plain packet and durable worker ACK; no arbitrary client
 * actor/realm/faction identity and no native scoreboard/team mutation. */
public final class CorrectedFactionMembershipNative implements AutoCloseable{
 public interface CommandMounted{}
 private static final String NAME="origins_faction",REQUEST="ORIGINS-CORRECTED-FACTION-NATIVE-REQUEST-V1",REPLY="ORIGINS-CORRECTED-FACTION-NATIVE-REPLY-V1",CONTROL="ORIGINS-CORRECTED-FACTION-ISSUER-CONTROL-V1";
 private record Frame(class_3244 handler,class_7472 packet,class_3222 actor,long tick,String command){}
 private static CorrectedFactionMembershipNative live;
 public static final class Prepared{
  private final Thread game;private final Path root;private final Object identity;private final CorrectedOriginScope scope;private final UUID boot;private final String runtime;private final byte[] nativeKey,replyKey;private volatile Control control;private volatile boolean closed;private boolean consumed;private long sequence=-1,observed=-1;private byte[] prior;private volatile ScheduledExecutorService monitor;
  private Prepared(Thread game,Path root,CorrectedOriginScope scope,UUID boot,String runtime,byte[] nativeKey,byte[] replyKey)throws Exception{this.game=game;this.root=root;this.scope=scope;this.boot=boot;this.runtime=runtime;this.nativeKey=nativeKey.clone();this.replyKey=replyKey.clone();identity=attrs(root).fileKey();if(!currentRoot())throw new IllegalArgumentException("private faction request root");}
  private record Control(long sequence,long observed,long expires){}
  public boolean refreshOffThread(){return refresh();}
  synchronized boolean refresh(){if(Thread.currentThread()==game||closed)return false;for(int attempt=0;attempt<2;attempt++)try{return readControl();}catch(ConcurrentModificationException replaced){continue;}catch(Exception|LinkageError denied){break;}control=null;return false;}
  private boolean readControl()throws Exception{
   byte[] data=read(root.resolve("faction-issuer-control.receipt"));var env=JsonParser.parseString(new String(data,StandardCharsets.US_ASCII)).getAsJsonObject();if(!env.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(data,canonical(env)))throw new IllegalStateException("invalid issuer control");
   byte[] raw=HexFormat.of().parseHex(env.get("raw").getAsString()),tag=HexFormat.of().parseHex(env.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(new SecretKeySpec(replyKey,"HmacSHA256"),raw,tag))throw new IllegalStateException("issuer control signature");var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();
   if(j.size()!=2||!CONTROL.equals(j.get(0).getAsString())||!Arrays.equals(raw,canonical(j)))throw new IllegalStateException("issuer control domain");var v=j.get(1).getAsJsonObject();
   if(!v.keySet().equals(Set.of("scope","boot","runtimeSha","nativeRequestKey","ledgerKey","sequence","observed","expires"))||!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))||!FiftyRegionalAdmission.hex(boot).equals(v.get("boot").getAsString())||!runtime.equals(v.get("runtimeSha").getAsString())||!SelectedFactionHealthLease.sha(nativeKey).equals(v.get("nativeRequestKey").getAsString())||!SelectedFactionHealthLease.sha(replyKey).equals(v.get("ledgerKey").getAsString()))throw new IllegalStateException("issuer control scope");
   long seq=num(v,"sequence"),n=num(v,"observed"),until=num(v,"expires");if(seq<1||n<0||until<=n||until-n>12||seq<sequence||n<observed||seq==sequence&&!Arrays.equals(raw,prior))throw new IllegalStateException("issuer control rollback");sequence=seq;observed=n;prior=raw.clone();control=new Control(seq,n,until);return true;
  }
  public boolean bootstrapReady(long now){return ready(now);}
  boolean readerMounted(){var m=monitor;return !closed&&m!=null&&!m.isShutdown();}
  boolean ready(long now){var c=control;return !closed&&Thread.currentThread()==game&&c!=null&&c.observed()<=now&&now<c.expires();}
  private synchronized void start(){if(monitor!=null||closed)throw new IllegalStateException("one issuer reader");monitor=Executors.newSingleThreadScheduledExecutor(r->{var t=new Thread(r,"origins-faction-issuer-ready");t.setDaemon(true);return t;});monitor.scheduleWithFixedDelay(this::refresh,0,100,TimeUnit.MILLISECONDS);}
  void close(){closed=true;control=null;var m=monitor;if(m!=null)m.shutdownNow();Arrays.fill(nativeKey,(byte)0);Arrays.fill(replyKey,(byte)0);}
  private static PosixFileAttributes attrs(Path p)throws Exception{return Files.readAttributes(p,PosixFileAttributes.class,LinkOption.NOFOLLOW_LINKS);}
  private boolean currentRoot()throws Exception{var a=attrs(root);return identity!=null&&identity.equals(a.fileKey())&&a.isDirectory()&&a.permissions().equals(PosixFilePermissions.fromString("rwx------"))&&root.equals(root.toRealPath());}
  byte[] read(Path file)throws Exception{if(Thread.currentThread()==game||!currentRoot()||!file.getParent().equals(root))throw new IllegalStateException("private faction source");
   var a=attrs(file);if(!a.isRegularFile()||!a.owner().equals(attrs(root).owner())||!a.permissions().equals(PosixFilePermissions.fromString("rw-------"))||a.size()<1||a.size()>16384||!Integer.valueOf(1).equals(Files.getAttribute(file,"unix:nlink",LinkOption.NOFOLLOW_LINKS)))throw new IllegalStateException("unsafe faction source");
   byte[] value;try(var c=Files.newByteChannel(file,Set.of(StandardOpenOption.READ,LinkOption.NOFOLLOW_LINKS))){var b=java.nio.ByteBuffer.allocate((int)a.size()+1);while(b.hasRemaining()&&c.read(b)!=-1){}if(b.position()!=a.size())throw new IllegalStateException("changed faction source");value=Arrays.copyOf(b.array(),b.position());}
   var end=attrs(file);if(!currentRoot())throw new IllegalStateException("changed faction root");if(!Objects.equals(a.fileKey(),end.fileKey())||a.size()!=end.size()||!a.lastModifiedTime().equals(end.lastModifiedTime()))throw new ConcurrentModificationException("atomic faction source replace");return value;
  }
  void write(Path path,byte[] bytes)throws Exception{
   if(Thread.currentThread()==game||!currentRoot()||!path.getParent().equals(root))throw new IllegalStateException("private faction source");
   Path tmp=Files.createTempFile(root,".faction-request-",".tmp",PosixFilePermissions.asFileAttribute(PosixFilePermissions.fromString("rw-------")));
   try{try(var c=java.nio.channels.FileChannel.open(tmp,StandardOpenOption.WRITE)){var b=java.nio.ByteBuffer.wrap(bytes);while(b.hasRemaining())c.write(b);c.force(true);}if(!currentRoot())throw new IllegalStateException("changed faction root");
    try{Files.createLink(path,tmp);}catch(FileAlreadyExistsException replay){}
   }finally{Files.deleteIfExists(tmp);}
   if(!Arrays.equals(bytes,read(path)))throw new IllegalStateException("changed immutable faction command");try(var d=java.nio.channels.FileChannel.open(root,StandardOpenOption.READ)){d.force(true);}
  }
 }
 public static Prepared prepareOffThread(boolean requested,Thread game,Path root,CorrectedOriginScope sc,UUID boot,String runtime,byte[] nativeKey,String nativePin,byte[] replyKey,String replyPin)throws Exception{
  if(!requested||game==null||Thread.currentThread()==game||root==null||!root.isAbsolute()||!root.equals(root.toRealPath())||sc==null||!sc.exact()||!FiftyRegionalAdmission.real(boot)||!FiftyRegionalAdmission.digest(runtime)||nativeKey==null||replyKey==null||nativeKey.length!=32||replyKey.length!=32||Arrays.equals(nativeKey,new byte[32])||Arrays.equals(replyKey,new byte[32])||Arrays.equals(nativeKey,replyKey)||!SelectedFactionHealthLease.sha(nativeKey).equals(nativePin)||!SelectedFactionHealthLease.sha(replyKey).equals(replyPin))return null;
  var p=new Prepared(game,root,sc,boot,runtime,nativeKey,replyKey);if(!p.refresh()){p.close();return null;}return p;
 }
 record Reply(String message,long observed,String result){}
 record CommandWire(String sha,byte[] source){CommandWire{source=source.clone();}@Override public byte[] source(){return source.clone();}}
 private static final class Pending{
  final class_3222 actor;final UUID owner,session;final String action,sha;final long observed;final byte[] source;final AtomicBoolean queued=new AtomicBoolean();volatile Reply reply;
  Pending(class_3222 a,UUID owner,UUID session,String action,String sha,long observed,byte[] source){actor=a;this.owner=owner;this.session=session;this.action=action;this.sha=sha;this.observed=observed;this.source=source.clone();}
 }
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Woodland43NativeDeploymentPrerequisite.Permit permit;private final Full43NativeInventory.Witness files;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedCharacterTalentUnit character;private final CorrectedOriginPrivateAdmission origin;private final Prepared p;
 private final Map<UUID,Pending> commands=new HashMap<>(),heartbeats=new HashMap<>();private final Map<UUID,Long> heartbeatTick=new HashMap<>();private final Map<UUID,UUID> noMembership=new HashMap<>(),heartbeatSession=new HashMap<>();private final ThreadPoolExecutor io=new ThreadPoolExecutor(1,1,0,TimeUnit.MILLISECONDS,new ArrayBlockingQueue<>(128),r->{var t=new Thread(r,"origins-native-faction-commands");t.setDaemon(true);return t;},new ThreadPoolExecutor.AbortPolicy());
 private CorrectedWoodlandRuntimeComposition.Token token;private com.mojang.brigadier.tree.CommandNode<class_2168> registered;private java.util.function.LongPredicate effectReady;private Frame frame;private boolean consumed;private volatile boolean closed;
 private CorrectedFactionMembershipNative(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,Prepared p){server=s;world=w;fence=f;this.permit=permit;this.files=files;this.code=code;this.character=character;this.origin=origin;this.p=p;}
 public static CorrectedFactionMembershipNative candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,CorrectedCharacterTalentUnit character,CorrectedOriginPrivateAdmission origin,Prepared p){
  if(!requested||s==null||w==null||f==null||permit==null||files==null||code==null||character==null||origin==null||p==null||p.consumed||Thread.currentThread()!=p.game||!s.method_18854()||s.method_3788()!=0||!character.boundTo(s,w,f)||!p.scope.equals(CorrectedOriginScope.from(permit.scope()))||!p.boot.equals(permit.boot())||!p.runtime.equals(permit.candidateRuntimeSha())||!f.accepts(s,f.scope())||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedFactionMembershipNative.class)||!CommandMounted.class.isAssignableFrom(class_3244.class)||!p.ready(w.method_8510())||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null)return null;
  p.consumed=true;return new CorrectedFactionMembershipNative(s,w,f,permit,files,code,character,origin,p);
 }
 boolean startReader(java.util.function.LongPredicate effectReady){if(effectReady==null||this.effectReady!=null||closed||!server.method_18854()||server.method_3788()!=0||!p.bootstrapReady(world.method_8510()))return false;p.start();this.effectReady=effectReady;return true;}
 boolean distinctFrom(byte[]... keys){return Arrays.stream(keys).noneMatch(k->Arrays.equals(k,p.nativeKey)||Arrays.equals(k,p.replyKey));}
 boolean boundTo(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,CorrectedOriginScope sc,UUID boot){return !closed&&server==s&&world==w&&fence==f&&p.scope.equals(sc)&&p.boot.equals(boot);}
 static boolean match(String cmd){return cmd!=null&&!cmd.contains("  ")&&(cmd.equals(NAME)||cmd.matches(NAME+" (?:status|list|leave|join [a-f0-9]{32}|create [A-Za-z0-9][A-Za-z0-9 _-]{1,22}[A-Za-z0-9])"));}
 private static boolean stack(String name){return StackWalker.getInstance(Set.of(StackWalker.Option.RETAIN_CLASS_REFERENCE,StackWalker.Option.SHOW_HIDDEN_FRAMES)).walk(f->{var q=f.skip(2).limit(3).toList();if(q.size()!=3)return false;var m=q.get(0);var e=q.get(1);var h=q.get(2);var c=h.getDeclaringClass();return m.getDeclaringClass()==class_3244.class&&m.getMethodName().contains(name)&&m.getDescriptor().equals("(Lnet/minecraft/class_7472;Lorg/spongepowered/asm/mixin/injection/callback/CallbackInfo;)V")&&e.getDeclaringClass()==class_3244.class&&e.getMethodName().equals("method_44356")&&e.getDescriptor().equals("(Lnet/minecraft/class_7472;)V")&&c.isHidden()&&c.getNestHost()==class_3244.class.getNestHost()&&h.getMethodName().equals("run")&&h.getDescriptor().equals("()V");});}
 public static void head(class_3244 handler,class_7472 packet){var q=live;if(q==null||handler==null||packet==null||!match(packet.comp_808()))return;if(!stack("guardianPlainHead")||q.frame!=null){q.close();return;}var a=handler.method_32311();if(a!=null&&a.field_13987==handler&&q.ready()&&CorrectedWoodlandRuntimeOperator.authenticatedNative(q.server,q.world,a)){q.frame=new Frame(handler,packet,a,q.world.method_8510(),packet.comp_808());q.consumed=false;}}
 public static void tail(class_3244 handler,class_7472 packet){var q=live;if(q==null||q.frame==null||q.frame.handler()!=handler||q.frame.packet()!=packet)return;if(!stack("guardianPlainTail")){q.close();return;}q.frame=null;q.consumed=false;}
 private boolean current(class_2168 src){var f=frame;return ready()&&src!=null&&f!=null&&src.method_9211()==server&&src.method_9225()==world&&src.method_44023()==f.actor()&&f.actor().field_13987==f.handler()&&world.method_8510()==f.tick()&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,f.actor());}
 private boolean visible(class_2168 src){return structuralReady()&&src!=null&&src.method_9211()==server&&src.method_9225()==world&&src.method_44023()!=null&&CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,src.method_44023());}
 private int request(class_2168 src,String action,String arg){
  if(!current(src)||consumed)return 0;String exact=NAME+(action.equals("status")&&frame.command().equals(NAME)?"":" "+action+(Set.of("create","join").contains(action)?" "+arg:""));if(!frame.command().equals(exact))return 0;consumed=true;
  var a=frame.actor();if(commands.containsKey(a.method_5667())){message(a,"A faction request is still awaiting saved confirmation.");return 0;}
  var q=submit(a,action,arg);if(q==null){message(a,"Faction request unavailable until your current paid character profile is verified.");return 0;}commands.put(q.owner,q);message(a,"Faction request submitted. Wait for saved confirmation.");return 1;
 }
 private void message(class_3222 a,String m){if(CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,a))a.method_7353(class_2561.method_43470(m),false);}
 public boolean arm(CorrectedWoodlandRuntimeComposition.Token t){
  if(closed||token!=null||t==null||!server.method_18854()||server.method_3788()!=0||live!=null||!t.current(server,fence.scope()))return false;
  var d=server.method_3734().method_9235();if(d.getRoot().getChild(NAME)!=null)return false;token=t;live=this;
  try{var root=LiteralArgumentBuilder.<class_2168>literal(NAME).requires(this::current).executes(c->request(c.getSource(),"status","none"));
   for(String action:List.of("status","list","leave"))root.then(LiteralArgumentBuilder.<class_2168>literal(action).executes(c->request(c.getSource(),action,"none")));
   root.then(LiteralArgumentBuilder.<class_2168>literal("join").then(RequiredArgumentBuilder.<class_2168,String>argument("code",StringArgumentType.word()).executes(c->request(c.getSource(),"join",StringArgumentType.getString(c,"code")))));
   root.then(LiteralArgumentBuilder.<class_2168>literal("create").then(RequiredArgumentBuilder.<class_2168,String>argument("name",StringArgumentType.greedyString()).executes(c->request(c.getSource(),"create",StringArgumentType.getString(c,"name")))));registered=d.register(root);return structuralReady();
  }catch(RuntimeException|LinkageError denied){close();return false;}
 }
 private boolean structuralReady(){return !closed&&live==this&&token!=null&&token.current(server,fence.scope())&&server.method_18854()&&registered!=null&&server.method_3734().method_9235().getRoot().getChild(NAME)==registered&&p.readerMounted()&&effectReady!=null&&code.matches(permit)&&Full43NativeInventory.currentWoodlandRuntimeReadOnly(server,world,files,permit);}
 boolean fresh(long now){return p.ready(now)&&effectReady!=null&&effectReady.test(now);}
 private boolean ready(){return structuralReady()&&fresh(world.method_8510());}
 private Map<String,Object> profile(class_3222 a,long now){
  if(a==null||fence.frozen(a.method_5667())||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,a)||a.method_45163()==null)return null;var earned=character.currentEarnedProof(world,a);var early=origin.currentProfile(a);if((earned==null)==(early==null))return null;var f=earned!=null?earned.fields():early.proof().fields();
  if(early!=null&&!"PAID".equals(f.get("phase")))return null;String realm=String.valueOf(f.get("realm")).toLowerCase(Locale.ROOT);int level=((Number)f.get("characterLevel")).intValue();long revision=((Number)f.get("profileRevision")).longValue();String sha=(String)f.get("nativeProfileSha"),file=(String)f.get("playerFileSha");
  if(!p.scope.fields().equals(f.get("scope"))||!FiftyRegionalAdmission.hex(a.method_5667()).equals(f.get("actor"))||!FiftyRegionalAdmission.hex(a.method_45163().comp_1085()).equals(f.get("session"))||((Number)f.get("observed")).longValue()!=now||!Set.of("articuno","zapdos","moltres").contains(realm)||level<3||level>10||revision<1||!FiftyRegionalAdmission.digest(sha)||!FiftyRegionalAdmission.digest(file)||sha.equals(file))return null;
  return Map.of("realm",realm,"profileKind",early!=null?"origin":"earned","phase",f.get("phase"),"characterLevel",level,"profileRevision",revision,"profileProofSha",sha,"playerFileSha",file);
 }
 private Pending submit(class_3222 a,String action,String arg){try{
  if(!ready()||a==null||a.method_45163()==null)return null;long now=world.method_8510();var identity=profile(a,now);if(identity==null||!identity.equals(profile(a,now)))return null;UUID actor=a.method_5667(),session=a.method_45163().comp_1085(),nonce=UUID.randomUUID();
  var wire=wire(p.scope,p.boot,nonce,actor,session,action,arg,now,identity,p.nativeKey);if(wire==null)return null;var pending=new Pending(a,actor,session,action,wire.sha(),now,wire.source());enqueue(pending);return pending;
 }catch(Exception|LinkageError denied){return null;}}
 static CommandWire wire(CorrectedOriginScope scope,UUID boot,UUID nonce,UUID actor,UUID session,String action,String arg,long now,Map<String,Object> identity,byte[] key){try{
  if(scope==null||!scope.exact()||!FiftyRegionalAdmission.real(boot)||!FiftyRegionalAdmission.real(nonce)||!FiftyRegionalAdmission.real(actor)||!FiftyRegionalAdmission.real(session)||new HashSet<>(List.of(boot,nonce,actor,session,scope.world(),scope.deployment())).size()!=6||now<0||identity==null||!identity.keySet().equals(Set.of("realm","profileKind","phase","characterLevel","profileRevision","profileProofSha","playerFileSha"))||key==null||key.length!=32||Arrays.equals(key,new byte[32])||!Set.of("heartbeat","create","join","leave","status","list").contains(action)||arg==null)return null;
  if(Set.of("create","join").contains(action)?!match(NAME+" "+action+" "+arg):!arg.equals("none"))return null;
  var q=new TreeMap<String,Object>(identity);q.put("scope",new TreeMap<>(scope.fields()));q.put("boot",FiftyRegionalAdmission.hex(boot));q.put("nonce",FiftyRegionalAdmission.hex(nonce));q.put("actor",FiftyRegionalAdmission.hex(actor));q.put("session",FiftyRegionalAdmission.hex(session));q.put("action",action);q.put("arg",arg);q.put("observed",now);
  byte[] raw=Stage33PairGuardianEventExporter.canonical(List.of(REQUEST,q));String sha=ModeCaptureSpawnProof.serial(raw),seal=HexFormat.of().formatHex(ModeCaptureSpawnProof.mac(new SecretKeySpec(key,"HmacSHA256"),raw));byte[] source=Stage33PairGuardianEventExporter.canonical(new TreeMap<>(Map.of("raw",HexFormat.of().formatHex(raw),"tag",seal)));return new CommandWire(sha,source);
 }catch(Exception|LinkageError denied){return null;}}
 private static long num(JsonObject o,String k){var j=o.get(k);if(j==null||!j.isJsonPrimitive()||!j.getAsJsonPrimitive().isNumber()||!j.toString().matches("0|[1-9][0-9]{0,18}"))throw new IllegalArgumentException(k);return j.getAsLong();}
 private static byte[] canonical(JsonElement e){return CorrectedCaptureBallFingerprint.canonical(e).getBytes(StandardCharsets.US_ASCII);}
 private void enqueue(Pending q){if(closed||q.reply!=null||!q.queued.compareAndSet(false,true))return;try{io.execute(()->{try{
  if(closed)return;var src=p.root.resolve("faction-request-"+q.sha+".receipt");p.write(src,q.source);var dst=p.root.resolve("faction-reply-"+q.sha+".receipt");if(!Files.exists(dst,LinkOption.NOFOLLOW_LINKS))return;byte[] data=p.read(dst);var env=JsonParser.parseString(new String(data,StandardCharsets.US_ASCII)).getAsJsonObject();if(!env.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(data,canonical(env)))return;
  var reply=decodeReply(data,p.scope,p.boot,q.owner,q.session,q.action,q.sha,q.observed,p.replyKey);if(reply!=null)q.reply=reply;
 }catch(Exception|LinkageError denied){}finally{q.queued.set(false);}});}catch(RejectedExecutionException denied){q.queued.set(false);}}
 static Reply decodeReply(byte[] data,CorrectedOriginScope scope,UUID boot,UUID owner,UUID session,String action,String sha,long sent,byte[] key){try{
  var env=JsonParser.parseString(new String(data,StandardCharsets.US_ASCII)).getAsJsonObject();if(!env.keySet().equals(Set.of("raw","tag"))||!Arrays.equals(data,canonical(env)))return null;
  byte[] raw=HexFormat.of().parseHex(env.get("raw").getAsString()),tag=HexFormat.of().parseHex(env.get("tag").getAsString());if(!ModeCaptureSpawnProof.authentic(new SecretKeySpec(key,"HmacSHA256"),raw,tag))return null;var j=JsonParser.parseString(new String(raw,StandardCharsets.US_ASCII)).getAsJsonArray();if(j.size()!=2||!REPLY.equals(j.get(0).getAsString())||!Arrays.equals(raw,canonical(j)))return null;var v=j.get(1).getAsJsonObject();
  if(!v.keySet().equals(Set.of("scope","boot","actor","session","requestSha","action","result","group","groups","observed"))||!v.getAsJsonObject("scope").equals(new Gson().toJsonTree(scope.fields()))||!FiftyRegionalAdmission.hex(boot).equals(v.get("boot").getAsString())||!FiftyRegionalAdmission.hex(owner).equals(v.get("actor").getAsString())||!FiftyRegionalAdmission.hex(session).equals(v.get("session").getAsString())||!sha.equals(v.get("requestSha").getAsString())||!action.equals(v.get("action").getAsString()))return null;
  var results=switch(action){case "create"->Set.of("created","already_member","name_or_creator_exists","realm_capacity");case "join"->Set.of("joined","already_member","unknown_group");case "leave"->Set.of("left","not_member");case "status","heartbeat"->Set.of("member","not_member");case "list"->Set.of("list");default->Set.<String>of();};
  if(!results.contains(v.get("result").getAsString())||!action.equals("list")&&v.getAsJsonArray("groups").size()!=0)return null;long observed=num(v,"observed");if(observed<sent||observed-sent>40)return null;String m=render(v);return m==null?null:new Reply(m,observed,v.get("result").getAsString());
 }catch(Exception|LinkageError denied){return null;}}
 private static String group(JsonElement e){if(e==null||!e.isJsonObject())return null;var g=e.getAsJsonObject();if(!g.keySet().equals(Set.of("faction","name")))return null;String code=g.get("faction").getAsString(),name=g.get("name").getAsString();return code.matches("[a-f0-9]{32}")&&name.matches("[A-Za-z0-9][A-Za-z0-9 _-]{1,22}[A-Za-z0-9]")?name+" ("+code+")":null;}
 private static String render(JsonObject v){String result=v.get("result").getAsString();String g=group(v.get("group"));
  return switch(result){case "created"->g==null?null:"Faction created: "+g+". Share the public code with players in your realm.";case "joined"->g==null?null:"Joined faction: "+g;case "member"->g==null?null:"Current faction: "+g;case "already_member"->g==null?null:"Already in "+g+". Leave before joining another faction.";case "left"->"You left your faction.";case "not_member"->"You are not in a faction.";case "unknown_group"->"No public faction with that code in your realm.";case "name_or_creator_exists"->"Name or previous founder group already exists in your realm.";case "realm_capacity"->"Your realm has reached the alpha public-faction limit.";case "list"->{var rows=v.getAsJsonArray("groups");if(rows.size()>12)yield null;var out=new ArrayList<String>();for(var r:rows){String value=group(r);if(value==null)yield null;out.add(value);}yield out.isEmpty()?"No public factions in your realm yet.":String.join(" | ",out);}default->null;};
 }
 private void membershipResult(Pending q,Reply r){if(Set.of("created","joined","member","already_member").contains(r.result()))noMembership.remove(q.owner);else if(Set.of("left","not_member").contains(r.result()))noMembership.put(q.owner,q.session);}
 private boolean sameSession(Pending q){return q.actor.field_13987!=null&&q.actor.method_45163()!=null&&q.session.equals(q.actor.method_45163().comp_1085())&&server.method_3760().method_14602(q.owner)==q.actor;}
 public boolean tick(){if(!structuralReady())return false;long now=world.method_8510();
  // Stale signed authority is not a broken native registration. Suspend new
  // submissions/retries, and force a new heartbeat after recovery. Never
  // extend the old evidence or advance a pending command while paused.
  if(!fresh(now)){heartbeatTick.clear();return true;}for(var x:List.copyOf(commands.entrySet())){var q=x.getValue();if(!sameSession(q)){commands.remove(x.getKey());continue;}var r=q.reply;if(r!=null&&r.observed()<=now){membershipResult(q,r);if(q.actor.method_45163()!=null&&q.session.equals(q.actor.method_45163().comp_1085()))message(q.actor,r.message());commands.remove(x.getKey());}else if(now-q.observed>200){message(q.actor,"No saved faction confirmation received. Check status.");commands.remove(x.getKey());}else enqueue(q);}
  for(var x:List.copyOf(heartbeats.entrySet())){var q=x.getValue();if(!sameSession(q))heartbeats.remove(x.getKey());else if(q.reply!=null&&q.reply.observed()<=now){membershipResult(q,q.reply);heartbeats.remove(x.getKey());}else if(now-q.observed>40){heartbeats.remove(x.getKey());heartbeatTick.remove(x.getKey());}else enqueue(q);}
  var online=List.copyOf(server.method_3760().method_14571());if(online.size()>50)return false;var owners=new HashSet<UUID>();for(var a:online){UUID id=a.method_5667();owners.add(id);if(a.method_45163()==null||commands.containsKey(id)||heartbeats.containsKey(id)||a.method_45163().comp_1085().equals(noMembership.get(id))||a.method_45163().comp_1085().equals(heartbeatSession.get(id))&&heartbeatTick.containsKey(id)&&now-heartbeatTick.get(id)<80)continue;var q=submit(a,"heartbeat","none");if(q!=null){heartbeats.put(id,q);heartbeatTick.put(id,now);heartbeatSession.put(id,q.session);}}
  heartbeatTick.keySet().retainAll(owners);heartbeatSession.keySet().retainAll(owners);noMembership.keySet().retainAll(owners);return true;
 }
 @Override public void close(){if(closed)return;closed=true;io.shutdownNow();p.close();Runnable stop=()->{frame=null;commands.clear();heartbeats.clear();heartbeatTick.clear();heartbeatSession.clear();noMembership.clear();if(live==this)live=null;};if(server.method_18854())stop.run();else server.execute(stop);}
}
