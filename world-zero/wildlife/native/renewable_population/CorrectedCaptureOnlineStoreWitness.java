package origins.nativeproof;
import com.cobblemon.mod.common.api.storage.adapter.flatfile.NBTStoreAdapter;
import com.cobblemon.mod.common.api.storage.adapter.flatfile.OneToOneFileStoreAdapter;
import com.cobblemon.mod.common.api.storage.factory.FileBackedPokemonStoreFactory;
import com.cobblemon.mod.common.api.storage.party.PlayerPartyStore;
import com.cobblemon.mod.common.api.storage.pc.PCStore;
import java.io.ByteArrayOutputStream;
import java.security.*;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import javax.crypto.SecretKey;
import net.minecraft.*;

/** Exact released asynchronous Cobblemon primary store save completion.
 * Native server thread submits actual retained owned store refs; stock
 * executor only observes detached NBT and exact same adapter after STOCK
 * save RETURN. This proves bytes serialized/copied, not fsync by itself. */
public final class CorrectedCaptureOnlineStoreWitness {
 
 static final String DOMAIN="ORIGINS-STAGE33-CORRECTED-CAPTURE-ONLINE-STORE-SAVE-V1";
 private static final StackWalker WALK=StackWalker.getInstance(StackWalker.Option.RETAIN_CLASS_REFERENCE);
 private static final Map<UUID,Expected> EXPECTED=new ConcurrentHashMap<>();
 private static final Map<UUID,Map<String,Token>> COMPLETED=new ConcurrentHashMap<>();
 private CorrectedCaptureOnlineStoreWitness(){}
 static boolean transformed(){return ModeCaptureOnlineStoreWitness.Mounted.class.isAssignableFrom(OneToOneFileStoreAdapter.class);}
 private record Expected(CorrectedCaptureNativeObserver.Seat seat,CorrectedOrdinarySiteCatalog.Site site,String terminal,long terminalTick,long queuedTick,String location,Object adapter,SecretKey stage,SecretKey witness,Consumer<Token> callback){}
 public static final class Token{
  private final Map<String,Object> fields;private final String digest;private final byte[] stage,witness;
  private Token(Expected q,String store,String presence,String primary)throws GeneralSecurityException{
   var s=q.seat();fields=Map.ofEntries(Map.entry("schema",DOMAIN),Map.entry("scope",CorrectedCaptureNativeObserver.modeScope(s.scope())),Map.entry("slot",s.slot()),Map.entry("generation",s.generation()),Map.entry("entity",FiftyRegionalAdmission.hex(s.entity())),Map.entry("pokemon",FiftyRegionalAdmission.hex(s.pokemon())),Map.entry("actor",FiftyRegionalAdmission.hex(s.actor())),Map.entry("session",FiftyRegionalAdmission.hex(s.session())),Map.entry("terminalSerial",q.terminal()),Map.entry("terminalTick",q.terminalTick()),Map.entry("queuedTick",q.queuedTick()),Map.entry("location",q.location()),Map.entry("store",store),Map.entry("presence",presence),Map.entry("serializedPrimarySha",primary));
   digest=ModeCaptureSpawnProof.serial(payload());stage=q.stage().getEncoded().clone();witness=q.witness().getEncoded().clone();
  }
  public Map<String,Object> fields(){return fields;}public String proofSha(){return digest;}public byte[] payload(){return FiftyRegionalAdmission.canonical(fields);}
  public byte[] seal(SecretKey key)throws GeneralSecurityException{
   if(!ModeCaptureSpawnProof.key(key)||MessageDigest.isEqual(stage,key.getEncoded())||MessageDigest.isEqual(witness,key.getEncoded()))throw new GeneralSecurityException("independent native storage completion signer");
   return ModeCaptureSpawnProof.mac(key,payload());
  }
 }
 static boolean request(CorrectedCaptureNativeObserver.Seat q,CorrectedOrdinarySiteCatalog.Site site,String terminal,long terminalTick,long now,String location,NativeOwnedStorageWitness.Stores stores,class_5455 registry,SecretKey stage,SecretKey witness,Consumer<Token> callback)throws Exception{
  if(!transformed()||q==null||site==null||!q.slot().equals(site.slot())||!q.valid()||!FiftyRegionalAdmission.digest(terminal)||terminalTick>now||!Set.of("PARTY","PC").contains(location)||stores==null||callback==null||registry==null||stores.factory().getClass()!=FileBackedPokemonStoreFactory.class)return false;
  var f=FileBackedPokemonStoreFactory.class.getDeclaredField("adapter");if(!f.trySetAccessible())return false;var adapter=f.get(stores.factory());if(adapter==null||adapter.getClass()!=NBTStoreAdapter.class)return false;
  if(EXPECTED.size()>=50&&!EXPECTED.containsKey(q.actor()))return false;
  var old=EXPECTED.get(q.actor());if(old!=null&&(!old.seat().equals(q)||!old.terminal().equals(terminal)||now-old.queuedTick()<100))return false;
  var x=new Expected(q,site,terminal,terminalTick,now,location,adapter,stage,witness,callback);EXPECTED.put(q.actor(),x);COMPLETED.put(q.actor(),new ConcurrentHashMap<>());
  var factory=(FileBackedPokemonStoreFactory<?>)stores.factory();
  // Released native method serializes actual store on caller and queues the
  // ordinary storage executor. No wait or filesystem I/O on server thread.
  factory.save(stores.party(),registry);factory.save(stores.pc(),registry);
  return true;
 }
 static void forget(CorrectedCaptureNativeObserver.Seat q){if(q!=null)EXPECTED.computeIfPresent(q.actor(),(id,x)->{if(!x.seat().equals(q))return x;COMPLETED.remove(id);return null;});}
 static boolean completedPair(CorrectedCaptureNativeObserver.Seat q,String terminal){
  var expected=EXPECTED.get(q.actor());var pair=COMPLETED.get(q.actor());
  if(expected==null||pair==null||!expected.seat().equals(q)||!expected.terminal().equals(terminal))return false;
  var p=pair.get("PARTY");var c=pair.get("PC");
  if(p==null||c==null||EXPECTED.get(q.actor())!=expected||COMPLETED.get(q.actor())!=pair)return false;
  try{expected.callback().accept(p);expected.callback().accept(c);}catch(RuntimeException|LinkageError ignored){/* independently retained actual proof may be reoffered */}
  return EXPECTED.get(q.actor())==expected&&COMPLETED.get(q.actor())==pair;
 }
 private static boolean actualSavePath(){
  return WALK.walk(frames->frames.limit(18).anyMatch(f->f.getDeclaringClass()==FileBackedPokemonStoreFactory.class
    &&(f.getMethodName().equals("save$lambda$0")&&f.getByteCodeIndex()==16||f.getMethodName().equals("saveAll$lambda$1")&&f.getByteCodeIndex()==63)));
 }
 public static void completed(Object adapter,Class<?> store,UUID owner,Object detached){
  if(adapter==null||adapter.getClass()!=NBTStoreAdapter.class||owner==null||!(detached instanceof class_2487 nbt)||!actualSavePath())return;
  var q=EXPECTED.get(owner);if(q==null||q.adapter()!=adapter)return;
  try{
   String label=store==PlayerPartyStore.class?"PARTY":store==PCStore.class?"PC":null;if(label==null)return;
   String presence=presence(nbt,label,q.seat(),q.site(),q.location());if(presence==null)return;
   var out=new ByteArrayOutputStream();class_2507.method_10634(nbt,out);byte[] raw=out.toByteArray();
   if(raw.length<1||raw.length>24_000_000||EXPECTED.get(owner)!=q)return;
   var token=new Token(q,label,presence,ModeCaptureSpawnProof.serial(raw));var pair=COMPLETED.get(owner);
   if(pair==null||EXPECTED.get(owner)!=q)return;pair.put(label,token);q.callback().accept(token);
  }catch(Exception|LinkageError denied){/* no durable save proof */}
 }
 static String presence(class_2487 root,String kind,CorrectedCaptureNativeObserver.Seat seat,CorrectedOrdinarySiteCatalog.Site site,String location){
  try{
   var ids=new HashSet<UUID>();int hits=0;if(site==null||!seat.slot().equals(site.slot()))return null;
   if(kind.equals("PARTY")){
    if(!root.method_10573("SlotCount",3)||root.method_10550("SlotCount")!=6)return null;
    for(String k:root.method_10541()){if(k.equals("SlotCount"))continue;if(!k.matches("Slot[0-5]")||!root.method_10573(k,10))return null;int hit=member(root.method_10562(k),seat,site,ids);if(hit<0)return null;hits+=hit;}
   }else if(kind.equals("PC")){
    if(!root.method_10573("BoxCount",2)||!root.method_10573("BackupStore",10)||root.method_10568("BoxCount")<1||root.method_10568("BoxCount")>333)return null;
    var backup=root.method_10562("BackupStore");for(String k:backup.method_10541())if(!backup.method_10573(k,10)||member(backup.method_10562(k),seat,site,ids)!=0)return null;
    for(int i=0;i<root.method_10568("BoxCount");i++){
      String b="Box"+i;if(!root.method_10573(b,10))return null;var box=root.method_10562(b);
      for(String k:box.method_10541()){
       if(k.equals("BoxName")||k.equals("BoxWallpaper"))continue;if(!k.matches("Slot(?:[0-9]|[12][0-9])")||!box.method_10573(k,10))return null;
       int hit=member(box.method_10562(k),seat,site,ids);if(hit<0)return null;hits+=hit;
      }
    }
   }else return null;
   return hits==(kind.equals(location)?1:0)?(hits==1?"PRESENT":"ABSENT"):null;
  }catch(RuntimeException|LinkageError denied){return null;}
 }
 private static int member(class_2487 n,CorrectedCaptureNativeObserver.Seat q,CorrectedOrdinarySiteCatalog.Site site,Set<UUID> ids){
  if(!n.method_25928("UUID"))return -1;var id=n.method_25926("UUID");if(!FiftyRegionalAdmission.real(id)||id.equals(q.entity())||!ids.add(id))return -1;
  if(!id.equals(q.pokemon()))return 0;
  return site.species().equals(n.method_10558("Species"))&&"normal".equals(n.method_10558("FormId"))&&n.method_10573("Level",3)&&n.method_10550("Level")==site.level()&&"cobblemon:poke_ball".equals(n.method_10558("CaughtBall"))&&"PLAYER".equals(n.method_10558("PokemonOriginalTrainerType"))&&q.actor().toString().equals(n.method_10558("PokemonOriginalTrainer"))?1:-1;
 }
}
