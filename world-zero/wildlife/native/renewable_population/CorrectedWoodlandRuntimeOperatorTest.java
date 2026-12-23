package origins.nativeproof;
import java.util.*;
import java.security.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedWoodlandRuntimeOperatorTest{
 static int n;static void need(boolean v){n++;if(!v)throw new AssertionError("corrected native operator "+n);}
 static String h(int n){return String.format("%064x",n);}
 public static void main(String[] unused)throws Exception{
  var ws=Woodland43NativeScope.exact(new UUID(0,1),new UUID(0,2));var s=new CorrectedNativeOwnerFence.Scope(ws.world(),ws.deployment(),ws.reviewStage(),ws.geometry(),ws.providerPackset(),h(1));
  var a=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,String>(CorrectedWoodlandRuntimeComposition.Kind.class);int i=2;for(var k:CorrectedWoodlandRuntimeComposition.Kind.values())a.put(k,h(i++));
  var fields=new TreeMap<String,Object>();fields.put("scope",ws.fields());fields.put("boot","exact-boot");fields.put("tick",1200L);fields.put("orderedEnabled",List.of("vanilla","fabric","cobblemon"));fields.put("candidateRuntimeSha",h(1));fields.put("adapterReviewSha",h(20));fields.put("permitSha",h(21));fields.put("root",Map.of("key","exact-root"));fields.put("sourcePins",Woodland43NativeRoster.PINS);fields.put("observation","ZERO_CLIENT_NATIVE_PROVIDER_REGISTRY_ONLY");
  String identity=CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields);
  fields.put("tick",1201L);need(identity.equals(CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields)));
  fields.put("tick",(1L<<35));need(identity.equals(CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields)));
  fields.put("root",Map.of("key","other-root"));need(!identity.equals(CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields)));
  fields.put("root",Map.of("key","exact-root"));fields.put("orderedEnabled",List.of("cobblemon","fabric","vanilla"));need(!identity.equals(CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields)));
  fields.put("orderedEnabled",List.of("vanilla","fabric","cobblemon"));fields.put("boot","other-boot");need(!identity.equals(CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields)));
  fields.put("boot","exact-boot");fields.put("tick",-1L);try{CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields);throw new AssertionError();}catch(IllegalArgumentException expected){n++;}
  fields.put("tick",1202L);need(identity.equals(CorrectedWoodlandRuntimeComposition.stableLoadedIdentity(fields)));
  var gen=KeyPairGenerator.getInstance("Ed25519");var review=gen.generateKeyPair();var composition=gen.generateKeyPair();var rder=review.getPublic().getEncoded();var cder=composition.getPublic().getEncoded();var rpin=CorrectedWoodlandRuntimeComposition.sha(rder);var cpin=CorrectedWoodlandRuntimeComposition.sha(cder);
  var raw=CorrectedWoodlandRuntimeOperator.binding(s,a,h(21),h(22),identity,"exact-boot",cpin,rpin,100,200);var signer=Signature.getInstance("Ed25519");signer.initSign(review.getPrivate());signer.update(raw);byte[] sig=signer.sign();
  need(CorrectedWoodlandRuntimeOperator.verified(raw,raw,sig,rder,rpin));need(!CorrectedWoodlandRuntimeOperator.verified(raw,raw,sig,cder,rpin));
  var other=CorrectedWoodlandRuntimeOperator.binding(s,a,h(21),h(22),h(24),"exact-boot",cpin,rpin,100,200);need(!CorrectedWoodlandRuntimeOperator.verified(raw,other,sig,rder,rpin));
  try{CorrectedWoodlandRuntimeOperator.binding(s,a,h(21),h(22),identity,"exact-boot",cpin,cpin,100,200);throw new AssertionError();}catch(IllegalArgumentException expected){n++;}
  byte[] v2=CorrectedWoodlandRuntimeComposition.activation(s,a,h(21),h(22),identity,"exact-boot",100,200);String text=new String(v2,java.nio.charset.StandardCharsets.US_ASCII);need(text.contains("COMPOSITION-ACTIVATION-V2")&&text.contains("stableLoadedIdentitySha")&&!text.contains("loadedWitnessSha"));
  need(CorrectedWoodlandRuntimeOperator.candidate(false,null,null,null,null,null,null,null,null,null,null,null,0,0)==null);need(!CorrectedWoodlandRuntimeOperator.authenticatedNative(null,null,null));
  System.out.println("PASS "+n+" exact stable native loaded identity and independently signed V2 operator binding; no native activation or mock authentication");
 }
}
