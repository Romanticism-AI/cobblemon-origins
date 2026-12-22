package origins.nativeproof;
import java.util.*;
import java.security.*;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
final class CorrectedWoodlandRuntimeCompositionTest{
 static int n;static void need(boolean b){if(!b)throw new AssertionError("composition "+n);n++;}
 static String h(int i){return String.format("%064x",i);}
 public static void main(String[] args)throws Exception{
  need(new HashSet<>(CorrectedWoodlandRuntimeComposition.ORDER).equals(EnumSet.allOf(CorrectedWoodlandRuntimeComposition.Kind.class))&&CorrectedWoodlandRuntimeComposition.ORDER.indexOf(CorrectedWoodlandRuntimeComposition.Kind.PROFESSION_ECONOMY)<CorrectedWoodlandRuntimeComposition.ORDER.indexOf(CorrectedWoodlandRuntimeComposition.Kind.CAPTURE));
  var p=Woodland43NativeScope.exact(new UUID(0,1),new UUID(0,2));var s=new CorrectedNativeOwnerFence.Scope(p.world(),p.deployment(),p.reviewStage(),p.geometry(),p.providerPackset(),h(1));
  var a=new EnumMap<CorrectedWoodlandRuntimeComposition.Kind,String>(CorrectedWoodlandRuntimeComposition.Kind.class);int i=2;for(var k:CorrectedWoodlandRuntimeComposition.Kind.values())a.put(k,h(i++));
  need(CorrectedWoodlandRuntimeComposition.exactAdapters(a,CorrectedWoodlandRuntimeComposition.names(a)));
  var b=new EnumMap<>(a);b.put(CorrectedWoodlandRuntimeComposition.Kind.ORIGIN,b.get(CorrectedWoodlandRuntimeComposition.Kind.CAPTURE));need(!CorrectedWoodlandRuntimeComposition.exactAdapters(b,CorrectedWoodlandRuntimeComposition.names(b)));
  b.remove(CorrectedWoodlandRuntimeComposition.Kind.CAPTURE);need(!CorrectedWoodlandRuntimeComposition.exactAdapters(b,CorrectedWoodlandRuntimeComposition.names(b)));
  var raw=CorrectedWoodlandRuntimeComposition.activation(s,a,h(20),h(21),h(22),new UUID(0,5).toString(),100,200);
  var gen=KeyPairGenerator.getInstance("Ed25519");var key=gen.generateKeyPair();var signer=Signature.getInstance("Ed25519");signer.initSign(key.getPrivate());signer.update(raw);var sig=signer.sign();var der=key.getPublic().getEncoded();String pin=CorrectedWoodlandRuntimeComposition.sha(der);
  need(CorrectedWoodlandRuntimeComposition.signature(raw,sig,der,pin));need(!CorrectedWoodlandRuntimeComposition.signature(raw,sig,der,h(8)));
  byte[] changed=raw.clone();changed[2]^=1;need(!CorrectedWoodlandRuntimeComposition.signature(changed,sig,der,pin));
  try{CorrectedWoodlandRuntimeComposition.activation(s,a,h(20),h(21),h(22),new UUID(0,5).toString(),100,14501);throw new AssertionError();}catch(IllegalArgumentException expected){n++;}
  need(!CorrectedWoodlandRuntimeComposition.exactPrepared(s,null,Map.of(),a));
  need(CorrectedWoodlandRuntimeComposition.install(false,null,null,null,null,null,null,null,null,null,null,0,0)==null);
  need(CorrectedWoodlandRuntimeComposition.install(true,null,null,null,null,null,null,null,null,null,null,0,0)==null);
  System.out.println("PASS "+n+" corrected Woodland whole-runtime composition exact ten adapters, independent signature, bounded scope and OFF default; no native mount");
 }
}
