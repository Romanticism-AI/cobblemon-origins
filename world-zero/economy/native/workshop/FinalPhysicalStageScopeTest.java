package origins.workshop;
import java.security.*;
import java.util.*;
final class FinalPhysicalStageScopeTest{
 static void need(boolean b){if(!b)throw new AssertionError("final 33 scope");}
 static final UUID WORLD=new UUID(2,1),DEP=new UUID(2,2);
 static List<String> available(){var a=new ArrayList<>(FinalPhysicalStageScope.DISABLED);a.add("vanilla");a.add("bundle");Collections.sort(a);return a;}
 static FinalPhysicalStageScope.Claims claims(String geo,String stage,List<String> enabled,Map<String,String> packs){return new FinalPhysicalStageScope.Claims(WORLD,DEP,7,geo,FinalPhysicalStageScope.PACKSET,stage,FinalPhysicalStageScope.LEVEL,FinalPhysicalStageScope.PARSER,packs,available(),enabled,FinalPhysicalStageScope.DISABLED,true);}
 static FinalPhysicalStageScope.Signed sign(FinalPhysicalStageScope.Claims c,PrivateKey privateKey)throws Exception{var sig=Signature.getInstance("Ed25519");sig.initSign(privateKey);sig.update(FinalPhysicalStageScope.body(c));return new FinalPhysicalStageScope.Signed(c,sig.sign());}
 public static void main(String[] a)throws Exception{
  need(FinalPhysicalWitnessBook.GROUPS.size()==26&&FinalPhysicalWitnessBook.GROUPS.values().stream().mapToInt(List::size).sum()==281&&FinalPhysicalWitnessBook.GROUPS.get("fishing:Lower Meltwater Pocket").size()==5);
  var pair=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();var c=claims(FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,List.of("vanilla"),FinalPhysicalStageScope.PACKS);var signed=sign(c,pair.getPrivate());String trust=FinalPhysicalStageScope.digest(pair.getPublic().getEncoded());
  var accepted=FinalPhysicalStageScope.verify(signed,pair.getPublic(),trust,WORLD,DEP,7,available(),List.of("vanilla"),FinalPhysicalStageScope.DISABLED);need(accepted!=null&&!accepted.mutationAuthorized()&&!accepted.packMountAuthorized());
  var old=claims("31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9",FinalPhysicalStageScope.STAGE,List.of("vanilla"),FinalPhysicalStageScope.PACKS);need(!FinalPhysicalStageScope.valid(old));need(!FinalPhysicalStageScope.valid(claims(FinalPhysicalStageScope.GEOMETRY,"e2b46f3b9dc5d2e8dbeb7d29fe436f98dabca6c8b23387e917730ae298469913",List.of("vanilla"),FinalPhysicalStageScope.PACKS)));
  var altered=new HashMap<>(FinalPhysicalStageScope.PACKS);altered.remove(FinalPhysicalStageScope.DISABLED.getFirst());need(!FinalPhysicalStageScope.valid(claims(FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,List.of("vanilla"),altered)));need(!FinalPhysicalStageScope.valid(claims(FinalPhysicalStageScope.GEOMETRY,FinalPhysicalStageScope.STAGE,List.of("vanilla",FinalPhysicalStageScope.DISABLED.getFirst()),FinalPhysicalStageScope.PACKS)));
  need(FinalPhysicalStageScope.verify(signed,pair.getPublic(),trust,new UUID(1,2),DEP,7,available(),List.of("vanilla"),FinalPhysicalStageScope.DISABLED)==null);need(FinalPhysicalStageScope.verify(signed,pair.getPublic(),trust,WORLD,DEP,8,available(),List.of("vanilla"),FinalPhysicalStageScope.DISABLED)==null);
  var roster=available();roster.add("file/alien.zip");need(FinalPhysicalStageScope.verify(signed,pair.getPublic(),trust,WORLD,DEP,7,roster,List.of("vanilla"),FinalPhysicalStageScope.DISABLED)==null);need(FinalPhysicalStageScope.verify(signed,pair.getPublic(),trust,WORLD,DEP,7,available(),List.of("vanilla","bundle"),FinalPhysicalStageScope.DISABLED)==null);
  byte[] tampered=signed.signature();tampered[0]^=1;need(FinalPhysicalStageScope.verify(new FinalPhysicalStageScope.Signed(c,tampered),pair.getPublic(),trust,WORLD,DEP,7,available(),List.of("vanilla"),FinalPhysicalStageScope.DISABLED)==null);
  System.out.println("PASS exact signed 33 OFF scope, old geometry/stage, roster, mounted pack, world/epoch and signature refusal; no mutation authority");
 }
}
