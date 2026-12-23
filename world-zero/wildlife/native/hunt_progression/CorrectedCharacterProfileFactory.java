package origins.huntxp;
import java.nio.file.Path;
import java.util.*;
import javax.crypto.SecretKey;
import net.fabricmc.api.EnvType;
import net.fabricmc.loader.api.FabricLoader;
import net.fabricmc.fabric.api.attachment.v1.*;
import net.fabricmc.fabric.impl.attachment.AttachmentRegistryImpl;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
/** Explicit typed assembly of the native character-profile unit. Registration
 * is inert, no player mutation or default entrypoint. Worker mailbox must be
 * prepared independently before the exact signed composition activates. */
public final class CorrectedCharacterProfileFactory {
 public static final class Descriptors{
  private final AttachmentType<FiftyHuntXpPersistentProfile> earned;private final AttachmentType<CorrectedNineTalentBudget.Mark> talent;private final AttachmentType<Stage33NineTalentBudget.Mark> legacy;
  private Descriptors(AttachmentType<FiftyHuntXpPersistentProfile> e,AttachmentType<CorrectedNineTalentBudget.Mark> t,AttachmentType<Stage33NineTalentBudget.Mark> l){earned=e;talent=t;legacy=l;}
  public AttachmentType<?> earned(){return earned;}public AttachmentType<?> talent(){return talent;}public AttachmentType<?> legacyNine(){return legacy;}
  AttachmentType<FiftyHuntXpPersistentProfile> earnedType(){return exact()?earned:null;}
  boolean exact(){return FiftyHuntXpNativeSave.descriptor(earned)&&CorrectedNineTalentSave.descriptor(talent)&&Stage33NineTalentSave.descriptor(legacy)&&AttachmentRegistryImpl.get(earned.identifier())==earned&&AttachmentRegistryImpl.get(talent.identifier())==talent&&AttachmentRegistryImpl.get(legacy.identifier())==legacy;}
 }
 public record Keys(SecretKey coordinator,SecretKey currentProfile,SecretKey nativeReceipt,SecretKey ingress,SecretKey workerFrame,SecretKey currentTalent){
  boolean distinct(){var set=new HashSet<String>();for(var k:Arrays.asList(coordinator,currentProfile,nativeReceipt,ingress,workerFrame,currentTalent))if(!CorrectedNineTalentCombatProof.key(k)||!set.add(HexFormat.of().formatHex(k.getEncoded())))return false;return set.size()==6;}
 }
 public interface RoomSource{
  boolean exactReviewed(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence.Scope scope);
  /** Returns independently retained native room identity, never a user label. */
  Object originalRoom(class_3218 w,class_3222 player,int tick);
 }
 public static final class Mailbox implements AutoCloseable{
  private final CorrectedTalentTransport transport;private final Keys keys;private final CorrectedNativeOwnerFence.Scope scope;private final UUID boot;private final Thread nativeThread;
  private Mailbox(CorrectedTalentTransport t,Keys keys,CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread){transport=t;this.keys=keys;this.scope=scope;this.boot=boot;this.nativeThread=nativeThread;}
  public boolean ready(){return transport.ready();}public void close(){transport.close();}
 }
 private static Descriptors registered;
 private CorrectedCharacterProfileFactory(){}
 /** Only pre-world reviewed server startup may call this. Existing unknown
  * attachment IDs refuse; legacy descriptor remains dormant and cannot issue. */
 public static synchronized Descriptors registerDormant(boolean explicitlyRequested){
  if(!explicitlyRequested||FabricLoader.getInstance().getEnvironmentType()!=EnvType.SERVER)return null;
  if(registered!=null)return registered.exact()?registered:null;
  try{
   var e=class_2960.method_60654(FiftyHuntXpNativeSave.ID);var t=class_2960.method_60654(CorrectedNineTalentBudget.ID);var l=class_2960.method_60654(Stage33NineTalentBudget.ID);
   if(AttachmentRegistryImpl.get(e)!=null||AttachmentRegistryImpl.get(t)!=null||AttachmentRegistryImpl.get(l)!=null)return null;
   var earned=AttachmentRegistry.<FiftyHuntXpPersistentProfile>create(e,b->b.persistent(FiftyHuntXpPersistentProfile.CODEC).copyOnDeath());
   var talent=AttachmentRegistry.<CorrectedNineTalentBudget.Mark>create(t,b->b.persistent(CorrectedNineTalentBudget.CODEC).copyOnDeath());
   var legacy=AttachmentRegistry.<Stage33NineTalentBudget.Mark>create(l,b->b.persistent(Stage33NineTalentBudget.CODEC).copyOnDeath());
   var d=new Descriptors(earned,talent,legacy);return d.exact()?(registered=d):null;
  }catch(RuntimeException|LinkageError refused){return null;}
 }
 /** Called only off native thread, after actual thread identity is available;
  * no synchronous file or SQLite access in composition's tick. */
 public static Mailbox openMailbox(boolean requested,Path privateFolder,Path actualWorld,CorrectedNativeOwnerFence.Scope scope,UUID boot,Thread nativeThread,Keys keys)throws java.io.IOException{
  if(!requested||keys==null||!keys.distinct())return null;
  return new Mailbox(new CorrectedTalentTransport(privateFolder,actualWorld,scope,boot,nativeThread,keys.ingress(),keys.workerFrame(),keys.coordinator(),keys.currentTalent()),keys,scope,boot,nativeThread);
 }
 public static CorrectedCharacterTalentUnit candidate(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness code,Mailbox mailbox,Descriptors types,AttachmentType<CorrectedOriginMarker> origin,CorrectedOriginPrivateAdmission originAdmission,RoomSource room,byte[] tree){
  if(!requested||s==null||w==null||f==null||code==null||mailbox==null||types==null||!types.exact()||!mailbox.ready()||mailbox.nativeThread!=Thread.currentThread()||!f.scope().equals(mailbox.scope)||!f.accepts(s,f.scope())||originAdmission==null||room==null||!CorrectedOriginNativeSave.descriptor(origin)||AttachmentRegistryImpl.get(origin.identifier())!=origin||!code.matchesActualClassOrigin(CorrectedCharacterProfileFactory.class)||!code.matchesActualClassOrigin(CorrectedEarnedProfileRegistry.class)||!code.matchesActualClassOrigin(CorrectedTalentHost.class)||!code.matchesActualClassOrigin(CorrectedTalentTransport.class))return null;
  var context=new CorrectedEarnedProfileRegistry.Context(){
   public boolean independentlyReviewed(MinecraftServer server,class_3218 world,CorrectedNativeOwnerFence.Scope exact){return s==server&&w==world&&f.scope().equals(exact)&&room.exactReviewed(server,world,exact);}
   public boolean liveLegacyWritersOff(class_3218 world,class_3222 p){return world==w&&CorrectedOriginGateAuthority.current(s,w,f);}
   public CorrectedOriginPrivateAdmission.ReleasedProfile originalEarly(class_3218 world,class_3222 p){return world==w?originAdmission.currentProfile(p):null;}
   public Object exactRoom(class_3218 world,class_3222 p,int tick){return world==w?room.originalRoom(world,p,tick):null;}
   public CorrectedOriginNativeSave.DurableProof guardianPaidLineage(class_3218 world,class_3222 p,FiftyCurrentHuntProfileProof earned,int tick){return world==w?originAdmission.historicalPaidLineage(p,earned):null;}
  };
  var keys=mailbox.keys;var registry=new CorrectedEarnedProfileRegistry(s,w,f,mailbox.transport,context,types.earned,types.legacy,origin);
  var host=new CorrectedTalentHost(s,w,f,registry,mailbox.transport,types.earned,types.talent,types.legacy,keys.currentProfile(),keys.currentTalent(),keys.coordinator());
  return CorrectedCharacterTalentUnit.candidate(true,s,w,f,code,host,tree,types.earned,types.talent,keys.coordinator(),keys.currentProfile(),keys.nativeReceipt());
 }
}
