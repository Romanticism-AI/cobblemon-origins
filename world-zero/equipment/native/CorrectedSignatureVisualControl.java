package origins.equipment;

import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.security.PublicKey;
import java.security.MessageDigest;
import javax.crypto.SecretKey;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.nativeproof.Full43RuntimeCodeWitness;
import origins.nativeproof.CorrectedWoodlandRuntimeOperator;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;

/** Real native observed resource handshake plus independent three-signer
 * per-title authority. No packet sent, no optional art auto-selected.
 * Inactive unless exact separately signed historical visual profile armed. */
public final class CorrectedSignatureVisualControl implements AutoCloseable {
 public interface Transformed{class_2535 origins$signatureConnection();}
 public static boolean transformed(){return Transformed.class.isAssignableFrom(class_8609.class);}
 public record Keys(PublicKey resource,PublicKey registry,PublicKey title){}
 public record ProofWire(UUID owner,UUID session,UUID serial,String item,int grade,long epoch,long revision,byte[] resource,byte[] registry,byte[] title){
  public ProofWire{resource=resource.clone();registry=registry.clone();title=title.clone();}
  @Override public byte[] resource(){return resource.clone();}@Override public byte[] registry(){return registry.clone();}@Override public byte[] title(){return title.clone();}
 }
 private record Identity(UUID owner,UUID session,UUID serial,String item,int grade,long epoch){}
 private enum Status{OFFERED,ACCEPTED,DOWNLOADED,LOADED,REFUSED}
 private record Accepted(UUID owner,UUID pack,Status status){}
 private static final Map<MinecraftServer,CorrectedSignatureVisualControl> INSTALLED=new WeakHashMap<>();
 private final MinecraftServer server;private final class_3218 world;private final CorrectedNativeOwnerFence fence;private final Full43RuntimeCodeWitness.Witness code;private final CorrectedSignatureVisualReview.Verified review;private final Stage33CompleteSignatureVisualFactory factory;private final Stage33CompleteVisualAuthority.Keys keys;private final Thread game;
 private final Map<class_2535,Accepted> network=new WeakHashMap<>();private final Map<Identity,ProofWire> proofs=new ConcurrentHashMap<>();private volatile boolean closed;
 private CorrectedSignatureVisualControl(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,CorrectedSignatureVisualReview.Verified review,Stage33CompleteSignatureVisualFactory v,Stage33CompleteVisualAuthority.Keys k){server=s;world=w;fence=f;code=c;this.review=review;factory=v;keys=k;game=Thread.currentThread();}
 public static CorrectedSignatureVisualControl candidate(boolean explicit,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f,Full43RuntimeCodeWitness.Witness c,byte[] reviewRaw,byte[] reviewTag,SecretKey reviewKey,SecretKey request,SecretKey payment,SecretKey receipt,SecretKey offer,byte[] signatureIndex,byte[] basicVisualIndex,byte[] resource,byte[] data,byte[] pilot,Keys publicKeys){
  if(!explicit||s==null||w==null||f==null||c==null||publicKeys==null||!s.method_18854()||s.method_3788()!=0||w.method_8503()!=s||!f.accepts(s,f.scope())||!c.matchesActualClassOrigin(CorrectedSignatureVisualControl.class)||!c.matchesActualClassOrigin(CorrectedSignatureVisualReview.class)||!c.matchesActualClassOrigin(Stage33CompleteSignatureVisualFactory.class)||!c.matchesActualClassOrigin(Stage33CompleteVisualAuthority.class))return null;
  try{var k=new Stage33CompleteVisualAuthority.Keys(publicKeys.resource(),publicKeys.registry(),publicKeys.title());var review=CorrectedSignatureVisualReview.verify(f.scope(),reviewRaw,reviewTag,reviewKey,request,payment,receipt,offer,k,w.method_8510());if(review==null||!CorrectedSignatureVisualReview.RESOURCE_SHA1.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-1").digest(resource))))return null;var factory=new Stage33CompleteSignatureVisualFactory(signatureIndex,basicVisualIndex,resource,data,pilot);return new CorrectedSignatureVisualControl(s,w,f,c,review,factory,k);}catch(Exception|LinkageError denied){return null;}
 }
 public boolean installBeforeClients(){if(Thread.currentThread()!=game||closed||!transformed()||server.method_3788()!=0||!fence.accepts(server,fence.scope()))return false;synchronized(INSTALLED){if(INSTALLED.containsKey(server))return false;INSTALLED.put(server,this);return true;}}
 public String approvedProfile(){return review.profile();}
 private boolean current(){return !closed&&Thread.currentThread()==game&&server.method_18854()&&world.method_8510()>=review.issued()&&world.method_8510()<=review.expires()&&fence.accepts(server,fence.scope())&&code.matchesActualClassOrigin(getClass());}
 private static CorrectedSignatureVisualControl get(MinecraftServer s){synchronized(INSTALLED){return INSTALLED.get(s);}}
 /** Observes the actual common handler's outgoing resource pack push/pop. */
 public static void outbound(MinecraftServer s,class_8609 handler,class_2596<?> packet){var g=get(s);if(g==null||handler==null||!g.current())return;var connection=handler instanceof Transformed accessor?accessor.origins$signatureConnection():null;var profile=handler.method_52404();if(connection==null||profile==null||profile.getId()==null)return;
  synchronized(g.network){if(packet instanceof class_2720 pack){boolean exact=g.review.pack().equals(pack.comp_2158())&&g.review.uri().equals(pack.comp_2159())&&CorrectedSignatureVisualReview.RESOURCE_SHA1.equals(pack.comp_2160())&&pack.comp_2161();g.network.put(connection,new Accepted(profile.getId(),pack.comp_2158(),exact?Status.OFFERED:Status.REFUSED));}else if(packet instanceof class_9053 pop){var old=g.network.get(connection);if(old!=null&&(pop.comp_2157().isEmpty()||pop.comp_2157().get().equals(old.pack())))g.network.remove(connection);}}
 }
 /** Actual success after an original exact offered and accepted pack only. */
 public static void inbound(MinecraftServer s,class_8609 handler,class_2856 packet){var g=get(s);if(g==null||handler==null||packet==null||!g.current())return;var connection=handler instanceof Transformed accessor?accessor.origins$signatureConnection():null;var profile=handler.method_52404();if(connection==null||profile==null||profile.getId()==null)return;
  synchronized(g.network){var old=g.network.get(connection);if(old==null||old.status()==Status.REFUSED||!old.owner().equals(profile.getId())||!old.pack().equals(packet.comp_2163())||!g.review.pack().equals(packet.comp_2163()))return;Status after=Status.REFUSED;var status=packet.comp_2164();if(status==class_2856.class_2857.field_13016&&(old.status()==Status.OFFERED||old.status()==Status.ACCEPTED))after=Status.ACCEPTED;else if(status==class_2856.class_2857.field_47704&&(old.status()==Status.ACCEPTED||old.status()==Status.DOWNLOADED))after=Status.DOWNLOADED;else if(status==class_2856.class_2857.field_13017&&(old.status()==Status.ACCEPTED||old.status()==Status.DOWNLOADED||old.status()==Status.LOADED))after=Status.LOADED;g.network.put(connection,new Accepted(old.owner(),old.pack(),after));}
 }
 private boolean nativeAccepted(class_3222 p){if(!current()||!CorrectedWoodlandRuntimeOperator.authenticatedNative(server,world,p))return false;var connection=p.field_13987 instanceof Transformed accessor?accessor.origins$signatureConnection():null;synchronized(network){var accepted=network.get(connection);return accepted!=null&&accepted.status()==Status.LOADED&&accepted.owner().equals(p.method_5667())&&accepted.pack().equals(review.pack());}}
 /** Offthread cache of independently signed per-title attestations. No
  * native actor or registry accessed here. Signatures are checked twice. */
 public boolean offerProof(ProofWire p){if(closed||Thread.currentThread()==game||p==null||!CorrectedGearReadControl.uuid(p.owner())||!CorrectedGearReadControl.uuid(p.session())||!CorrectedGearReadControl.uuid(p.serial())||new HashSet<>(List.of(p.owner(),p.session(),p.serial())).size()!=3||p.revision()!=review.revision()||p.epoch()<1||!Set.of(CorrectedSignaturePilotPolicy.TRACK,CorrectedSignaturePilotPolicy.HORN).contains(p.item())||CorrectedSignaturePilotPolicy.item(p.item(),p.grade())==null||new HashSet<>(List.of(p.owner(),p.session(),p.serial(),review.scope().world(),review.scope().deployment(),review.pack())).size()!=6)return false;
  var witness=witness(p,null);var signed=signed(p,witness);if(Stage33CompleteVisualAuthority.verified(keys,signed,p.grade())==null||new HashSet<>(List.of(p.owner(),p.session(),p.serial(),review.scope().world(),review.scope().deployment(),review.pack())).size()!=6)return false;var id=new Identity(p.owner(),p.session(),p.serial(),p.item(),p.grade(),p.epoch());if(proofs.size()>=4096&&!proofs.containsKey(id))return false;proofs.put(id,p);return true;
 }
 private Stage33BasicVisualStackFactory.Witness witness(ProofWire p,class_7225.class_7874 lookup){return new Stage33BasicVisualStackFactory.Witness(p.owner(),p.session(),p.serial(),p.item(),p.epoch(),p.revision(),lookup,Stage33CompleteSignatureVisualFactory.PROFILE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_RESOURCE,Stage33BasicVisualStackFactory.COMPLETE_DATA,true,true,true,true);}
 private static Stage33CompleteVisualAuthority.Signed signed(ProofWire p,Stage33BasicVisualStackFactory.Witness w){return new Stage33CompleteVisualAuthority.Signed(w,p.grade(),p.resource(),p.registry(),p.title());}
 Stage33CompleteSignatureVisualFactory.Seat seat(class_3218 w,class_3222 p){if(w!=world||!nativeAccepted(p))return null;var lookup=w.method_30349();UUID owner=p.method_5667(),session=p.method_45163().comp_1085();return factory.open(owner,session,review.revision(),lookup,(a,b,serial,item,grade,epoch)->{if(!nativeAccepted(p)||!a.equals(owner)||!b.equals(session)||p.method_45163()==null||!session.equals(p.method_45163().comp_1085())||lookup!=w.method_30349())return null;var x=proofs.get(new Identity(a,b,serial,item,grade,epoch));return x==null?null:signed(x,witness(x,lookup));},keys);}
 public void invalidate(UUID owner,UUID session){proofs.keySet().removeIf(x->x.owner().equals(owner)&&x.session().equals(session));}
 @Override public void close(){closed=true;proofs.clear();synchronized(network){network.clear();}synchronized(INSTALLED){INSTALLED.remove(server,this);}}
}
