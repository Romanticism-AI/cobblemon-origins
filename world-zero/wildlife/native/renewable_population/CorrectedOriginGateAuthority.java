package origins.nativeproof;
import java.security.*;
import java.security.spec.X509EncodedKeySpec;
import java.time.Instant;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.qa.lifecycle.*;

/** Explicit zero-client gate transition for the independently reviewed stock
 * arrival/class/route input path. The dormant core boot never calls this by
 * default. No legacy talent, tool, XP or commercial writer is armed. */
public final class CorrectedOriginGateAuthority {
 public static final String DOMAIN="ORIGINS-CORRECTED-ORIGIN-ONLY-GATES-V1";
 private record Gate(String holder,String objective){String id(){return holder+"/"+objective;}}
 private static final List<Gate> ACTIVE=List.of(new Gate("#armed","owca_gate"),new Gate("#armed","owpa_gate"),new Gate("#articuno","owxw_gate"),new Gate("#zapdos","owxw_gate"),new Gate("#moltres","owxw_gate"),new Gate("#onboard","owxw_xp_gate"));
 private static final List<Gate> OFF=List.of(new Gate("#build","owz_state"),new Gate("#talents","owtal_gate"),new Gate("#armed","owxt_gate"),new Gate("#armed","owxft_gate"),new Gate("#armed","owxsf_gate"),new Gate("#armed","owxb_gate"),new Gate("#armed","owxk_gate"),new Gate("#survey","owsuv_gate"),new Gate("#armed","owad_gate"),new Gate("#baked","owad_gate"),new Gate("#armed","owgt_gate"),new Gate("#armed","owhat_gate"),new Gate("#armed","owmft_gate"),new Gate("#guardian","owg6_gate"),new Gate("#armed","owcpx_gate"),new Gate("#articuno","owrp_gate"),new Gate("#zapdos","owrp_gate"),new Gate("#moltres","owrp_gate"),new Gate("#skinning","owrp_gate"));
 private static final Map<String,String> PACKS=Map.of("ORIGINS-Canonical-Arrival-OFF.zip","4510bf2a5d101543931c0b05f16ae4d53d44eac7c14db9771cf0401657de8c09","ORIGINS-Canonical-Class-OFF.zip","561fc42ba3823d90b1029bff2954bd6a7d405e3344a1289e159bbccd8e5e6f14","ORIGINS-Canonical-Starter-Service-OFF.zip","2ad20a63f9260dd0392a03e91e9aae5b30f42a73c4d7f4bc279c6dfd540c1b0d");
 private record Lease(class_3218 world,CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token token,long expires){}
 private static final Map<MinecraftServer,Lease> LIVE=new IdentityHashMap<>();
 private CorrectedOriginGateAuthority(){}
 private static Map<String,Integer> values(List<Gate> gates,int n){var m=new TreeMap<String,Integer>();for(var g:gates)m.put(g.id(),n);return m;}
 public static byte[] payload(CorrectedNativeOwnerFence.Scope scope,UUID boot,String permitSha,String markerSha,String adapter,String reviewSha,long issued,long expires){return CorrectedOriginWire.canonical(List.of(DOMAIN,Map.ofEntries(Map.entry("scope",Map.of("world",scope.world().toString(),"deployment",scope.deployment().toString(),"stage",scope.stage(),"geometry",scope.geometry(),"packset",scope.packset(),"runtime",scope.runtime())),Map.entry("boot",FiftyRegionalAdmission.hex(boot)),Map.entry("permitSha",permitSha),Map.entry("markerSha",markerSha),Map.entry("adapter",adapter),Map.entry("independentGateReviewSha",reviewSha),Map.entry("sourcePacks",PACKS),Map.entry("before",values(ACTIVE,0)),Map.entry("after",values(ACTIVE,1)),Map.entry("legacyStillOff",values(OFF,0)),Map.entry("issued",issued),Map.entry("expires",expires),Map.entry("purpose","EXPLICIT_ZERO_CLIENT_CORRECTED_ORIGIN_INPUT_ONLY"))));}
 private static int read(class_269 board,Gate g){var o=board.method_1170(g.objective);if(o==null)return Integer.MIN_VALUE;var v=board.method_55430(class_9015.method_55422(g.holder),o);return v==null?Integer.MIN_VALUE:v.method_55397();}
 private static boolean exact(class_269 board,List<Gate> gates,int value){return gates.stream().allMatch(g->read(board,g)==value);}
 private static boolean pads(class_3218 w){
  int[][] pts={{-90,76,-101},{-1176,116,-502},{672,79,290},{-896,104,673}};String[] floors={"stone_bricks","polished_andesite","andesite","polished_tuff"};
  for(int i=0;i<pts.length;i++){int[] p=pts[i];for(int dx=-1;dx<=1;dx++)for(int dz=-1;dz<=1;dz++){int x=p[0]+dx,y=p[1],z=p[2]+dz;if(!w.method_8398().method_12123(x>>4,z>>4)||!class_7923.field_41175.method_10221(w.method_8320(new class_2338(x,y-1,z)).method_26204()).toString().equals("minecraft:"+floors[i]))return false;for(int dy=0;dy<3;dy++)if(!w.method_8320(new class_2338(x,y+dy,z)).method_26215())return false;}}
  return w.method_43126().equals(new class_2338(-90,76,-101))&&w.method_8450().method_8356(class_1928.field_19403)==0;
 }
 private static boolean sign(byte[] raw,byte[] sig,byte[] der){try{if(sig==null||sig.length!=64||der==null||der.length>256)return false;var k=KeyFactory.getInstance("Ed25519").generatePublic(new X509EncodedKeySpec(der));var v=Signature.getInstance("Ed25519");v.initVerify(k);v.update(raw);return v.verify(sig);}catch(GeneralSecurityException denied){return false;}}
 public static synchronized boolean arm(boolean requested,MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence fence,CorrectedWoodlandRuntimeComposition.Token token,CorrectedOriginCompositionUnit unit,Woodland43NativeDeploymentPrerequisite.Permit permit,Full43NativeInventory.Witness files,Full43RuntimeCodeWitness.Witness code,String independentlyProvisionedKeySha,String independentlyReviewedGateSha,byte[] sig,byte[] der,long issued,long expires){
  try{long now=Instant.now().getEpochSecond();if(!requested||s==null||w==null||fence==null||token==null||unit==null||permit==null||files==null||code==null||LIVE.containsKey(s)||!s.method_18854()||s.method_3788()!=0||!s.method_3760().method_14571().isEmpty()||!token.current(s,fence.scope())||!unit.activated(token)||!CorrectedOriginNativeObserver.transformed()||!code.matches(permit)||!code.matchesActualClassOrigin(CorrectedOriginGateAuthority.class)||!FiftyRegionalAdmission.digest(independentlyReviewedGateSha)||!FiftyRegionalAdmission.digest(independentlyProvisionedKeySha)||!independentlyProvisionedKeySha.equals(token.originGatePublicKeySha(fence.scope()))||der==null||!independentlyProvisionedKeySha.equals(ModeCaptureSpawnProof.serial(der))||issued<0||issued>now||expires<now||expires-issued>14400||Full43NativeInventory.observeWoodlandLoadedReadOnly(s,w,files,permit)==null||!pads(w))return false;
   var fields=code.fields();if(!(fields.get("adapterPins") instanceof Map<?,?> adapters)||!(adapters.get("ORIGIN") instanceof String adapter)||!sign(payload(fence.scope(),permit.boot(),permit.payloadSha(),(String)fields.get("markerSha"),adapter,independentlyReviewedGateSha,issued,expires),sig,der))return false;
   var board=w.method_8428();if(!exact(board,ACTIVE,0)||!exact(board,OFF,0))return false;var targets=new ArrayList<class_266>();for(var g:ACTIVE){var obj=board.method_1170(g.objective);if(obj==null)return false;targets.add(obj);}
   if(!token.current(s,fence.scope())||!pads(w)||!exact(board,ACTIVE,0)||!exact(board,OFF,0))return false;
   try{for(int i=0;i<ACTIVE.size();i++)board.method_1180(class_9015.method_55422(ACTIVE.get(i).holder),targets.get(i)).method_55410(1);if(!exact(board,ACTIVE,1)||!exact(board,OFF,0))throw new IllegalStateException("uncertain origin gate readback");LIVE.put(s,new Lease(w,fence,token,expires));return true;}
   catch(RuntimeException|LinkageError failed){reset(board);return false;}
  }catch(Exception|LinkageError denied){return false;}
 }
 public static synchronized boolean current(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f){var l=LIVE.get(s);return l!=null&&l.world==w&&l.fence==f&&s.method_18854()&&Instant.now().getEpochSecond()<=l.expires&&l.token.current(s,f.scope())&&exact(w.method_8428(),ACTIVE,1)&&exact(w.method_8428(),OFF,0);}
 private static void reset(class_269 board){for(var g:ACTIVE){var obj=board.method_1170(g.objective);if(obj!=null)board.method_1180(class_9015.method_55422(g.holder),obj).method_55410(0);}}
 /** Disarm only leased exact six gates, never touch another subsystem's values. */
 public static synchronized void disarm(MinecraftServer s){var l=LIVE.get(s);if(l!=null&&s.method_18854()){reset(l.world.method_8428());LIVE.remove(s);}}
 static synchronized void enforce(MinecraftServer s,class_3218 w,CorrectedNativeOwnerFence f){if(LIVE.containsKey(s)&&!current(s,w,f))disarm(s);}
}
