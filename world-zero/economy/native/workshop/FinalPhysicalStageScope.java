package origins.workshop;
import java.nio.charset.StandardCharsets;
import java.security.*;
import java.util.*;
/** OFF review-only seal. Cannot authorize player mutation or register a provider. */
final class FinalPhysicalStageScope{
 static final String GEOMETRY="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
 static final String PACKSET="27f7a1e54471d5f8c13b428e946c6a40fc538e920029bba175592ddf6af1f4bc";
 static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
 static final String LEVEL="9674934dcae992fa61be2216b9cfed05cf4e30ee276bca3f35a589ea2a45cfec";
 static final String PARSER="6cb1c36a0a7bb1c8be42bfd8144d7ad8dbf2e0a0924e60cbb894bb9e04d54ab8";
 static final Map<String,String> PACKS=Map.ofEntries(
  Map.entry("file/ORIGINS-Blackglass-Survey-Chalk-OFF.zip","83950a1c3a1252be25cf944e5761943f49cce8151da0579a8ce7425c4229f069"),
  Map.entry("file/ORIGINS-Canonical-Arrival-OFF.zip","4510bf2a5d101543931c0b05f16ae4d53d44eac7c14db9771cf0401657de8c09"),
  Map.entry("file/ORIGINS-Canonical-Blackglass-Copper-OFF.zip","05eb1fc902b18b8010e01f4ad60a722cc74af29d3f4846fa7366cc75064a6a87"),
  Map.entry("file/ORIGINS-Canonical-Class-OFF.zip","561fc42ba3823d90b1029bff2954bd6a7d405e3344a1289e159bbccd8e5e6f14"),
  Map.entry("file/ORIGINS-Canonical-Discovery-OFF.zip","8df946d6661eb2c6c8c7a36e37a530488cc6bfbc80cc1cdb34d85589fac24404"),
  Map.entry("file/ORIGINS-Canonical-Drills-OFF.zip","4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d"),
  Map.entry("file/ORIGINS-Canonical-Expedition-XP-OFF.zip","cacb8b8685f56f5ededf7d76360d2c260f256aa5163c65eb1366344fff395f0b"),
  Map.entry("file/ORIGINS-Canonical-Frostpine-OFF.zip","9922e003d5a847130ab04adfdee10a37fb37e7b8f3b733f7ec709bc24a0efd76"),
  Map.entry("file/ORIGINS-Canonical-Repair-Kit-OFF.zip","f4b00920093cefc3209b8f9cdb5760d4f7199b3b368df13f695a1e6b206600b8"),
  Map.entry("file/ORIGINS-Canonical-Rift-Ring-OFF.zip","7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b"),
  Map.entry("file/ORIGINS-Canonical-Room-Authority-OFF.zip","6cf40329b99f921d0281f193812ab430c2332bddd990df5f898c8757a0c450ac"),
  Map.entry("file/ORIGINS-Canonical-Solo-Admission-OFF.zip","a43b08a441916f0a86a597d89ecad9d35167a73d8f1c15f01aac009aa15c4079"),
  Map.entry("file/ORIGINS-Canonical-Starter-Service-OFF.zip","2ad20a63f9260dd0392a03e91e9aae5b30f42a73c4d7f4bc279c6dfd540c1b0d"),
  Map.entry("file/ORIGINS-Canonical-Stormfern-OFF.zip","5b07253604e2e332c71e7e645871ef7c3cc390194a2d7eee44de1f521641ac10"),
  Map.entry("file/ORIGINS-Canonical-Talents-OFF.zip","df9e422c5ecd9ed0f5299d80e68bd53645f6d3d42a71e17d6c6cb7f9fc85f52f"),
  Map.entry("file/ORIGINS-Canonical-Tools-OFF.zip","795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3"),
  Map.entry("file/ORIGINS-Canonical-Workshops-OFF.zip","b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630"),
  Map.entry("file/ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip","3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886"),
  Map.entry("file/ORIGINS-Field-Signs-OFF.zip","96f9e2c407d6f2f16304f0325079f60a2a12f98e568cc5836694b35e5be87c6f"),
  Map.entry("file/ORIGINS-Iceglass-Commercial-Input-OFF.zip","dbe9e82b5943699c7aa03bb911561440f581a3c9048b4898ec2fe69575a1aa7f"),
  Map.entry("file/ORIGINS-Iceglass-Observation-Private.zip","b07f62da3cf09fbaa5982db24a681472a9e6f89df0e8dad6250d2a80dfcb7072"),
  Map.entry("file/ORIGINS-Iceglass-Physical-Qualification-OFF.zip","bb77a903bd0e99d5305f2f0f3db0391953b7df93df1b69d6b628abf0c6e40942"),
  Map.entry("file/ORIGINS-Lockbank-Clay-Shared-OFF.zip","8ee0e71a4b02f4715d6872c22844693bea410a211b91a5e3e2da0c46c079603f"),
  Map.entry("file/ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip","93fe1dea1abc0521e11fa0bf9dae1f680be112bfd6f6fa301a551b8d3b0e298c"),
  Map.entry("file/ORIGINS-Native-Gather-Markers-OFF.zip","d2cec94dc312a0750f695fa4d57343a0220aaa96b5895781ca37861bf81b77cc"),
  Map.entry("file/ORIGINS-Native-Workshop-Input-OFF.zip","8fc01123592689c75b4752fbd041155b57a2e9f5e3e337b84c367935d308bf85"),
  Map.entry("file/ORIGINS-Private-Priest-Aid-Talent-OFF.zip","1cff9d9429a4c2bdc22cbc14c0d329ade17676d88410a5cff2f0138b05df08a8"),
  Map.entry("file/ORIGINS-Private-Priest-Cleanse-OFF.zip","ea6f7140b2cf468d305639a5a1b14f707327e6b75a05472b017e2c16d794f556"),
  Map.entry("file/ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip","a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a"),
  Map.entry("file/ORIGINS-Regional-Cook-Expansion-OFF.zip","2e7bd29f55476ffb1be2e0dedb28e849033a505c1ba3107321ba51b4269447c1"),
  Map.entry("file/ORIGINS-Rushwater-Field-Poultice-OFF.zip","53fe5a6bdd2e7b255b6d1a94eba6df3e62c5b5103109a6f2b1fd95be556de583"),
  Map.entry("file/ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip","0e5049291985ea536d7cba8b67f4085de88ec6fe50386f05b96764e1e425917c"),
  Map.entry("file/Shore-Field-Cook-Scoped-XP-OFF.zip","f5a9c5857db1089647a04881b5f137f1cd2e02ad3a4a885aa04692427b7404da"));
 static final List<String> DISABLED=PACKS.keySet().stream().sorted().toList();
 record Claims(UUID world,UUID deployment,long epoch,String geometry,String packset,String stage,String level,String parser,Map<String,String> packDigests,List<String> available,List<String> enabled,List<String> disabled,boolean off){
  Claims{packDigests=Map.copyOf(packDigests);available=List.copyOf(available);enabled=List.copyOf(enabled);disabled=List.copyOf(disabled);}
 }
 record Signed(Claims claims,byte[] signature){Signed{signature=signature.clone();} @Override public byte[] signature(){return signature.clone();}}
 record Seal(UUID world,UUID deployment,long epoch,String proofDigest){boolean mutationAuthorized(){return false;}boolean packMountAuthorized(){return false;}}
 static boolean uuid(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
 static String digest(byte[] b){try{return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(b));}catch(NoSuchAlgorithmException e){throw new AssertionError(e);}}
 static boolean valid(Claims c){
  if(c==null||!uuid(c.world())||!uuid(c.deployment())||c.epoch()<=0||!c.off()||!GEOMETRY.equals(c.geometry())||!PACKSET.equals(c.packset())||!STAGE.equals(c.stage())||!LEVEL.equals(c.level())||!PARSER.equals(c.parser())||!PACKS.equals(c.packDigests())||!DISABLED.equals(c.disabled())||!List.of("vanilla").equals(c.enabled()))return false;
  var av=c.available();if(av.size()<34||av.size()>70||!av.equals(av.stream().distinct().sorted().toList())||!av.contains("vanilla")||!av.stream().allMatch(a->a.matches("[A-Za-z0-9_.:/-]{1,128}")))return false;
  return av.stream().filter(a->a.startsWith("file/")).toList().equals(DISABLED);
 }
 static byte[] body(Claims c){if(!valid(c))throw new IllegalArgumentException("not exact OFF stage");StringBuilder b=new StringBuilder("origins/final-physical-33/off-review/1\n");b.append(c.world()).append('\n').append(c.deployment()).append('\n').append(c.epoch()).append('\n').append(c.geometry()).append('\n').append(c.packset()).append('\n').append(c.stage()).append('\n').append(c.level()).append('\n').append(c.parser()).append("\nOFF\n");for(String n:DISABLED)b.append(n).append('=').append(c.packDigests().get(n)).append('\n');for(String a:c.available())b.append("AVAILABLE=").append(a).append('\n');b.append("ENABLED=vanilla\n");for(String a:c.disabled())b.append("DISABLED=").append(a).append('\n');return b.toString().getBytes(StandardCharsets.US_ASCII);}
 static Seal verify(Signed signed,PublicKey trusted,String trustedKeyDigest,UUID world,UUID deployment,long expectedEpoch,Collection<String> actualAvailable,List<String> actualEnabled,List<String> actualDisabled){
  try{if(signed==null||trusted==null||trustedKeyDigest==null||!trustedKeyDigest.matches("[0-9a-f]{64}")||!trustedKeyDigest.equals(digest(trusted.getEncoded()))||signed.signature().length!=64||!valid(signed.claims()))return null;var c=signed.claims();if(!Objects.equals(c.world(),world)||!Objects.equals(c.deployment(),deployment)||c.epoch()!=expectedEpoch||actualAvailable==null||!c.available().equals(actualAvailable.stream().sorted().toList())||!c.enabled().equals(actualEnabled)||!c.disabled().equals(actualDisabled))return null;var sig=Signature.getInstance("Ed25519");sig.initVerify(trusted);var bytes=body(c);sig.update(bytes);return sig.verify(signed.signature())?new Seal(world,deployment,expectedEpoch,digest(bytes)):null;}catch(GeneralSecurityException|RuntimeException refused){return null;}
 }
}
