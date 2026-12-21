package origins.nativeproof;
import java.util.*;
/** Exact stage33 file roster and 50 reviewed geometry sites; OFF, no mount. */
final class FiftyStage33Roster {
 static final String ARCHIVE="cb094dbb983a16ec2381f7ba904d0d0c5e4965dca66744402ec6c1d7f3d4ee4e";
 static final String POLICY="1250634fb849a9e41ca7d46e4f420842ab413078e124acc25d1b4fbc2a4f6296";
 static final String STAGE="591330e68676e97ac9180e520cd548e8dcd0670d282e059b9e38258c5c44ed4a";
 static final String PACKSET="8b2f669ed24847a8bbca32e5d37cd5e191d4d395d93bd3f30924416450839873";
 record Site(String slot,String family,String species,String region,String witness,String realm,int level,int bx,int by,int bz,int ox,int oy,int oz) {
   int milestone(){return level>=7?6:level>=4?3:0;}
 }
 static final Map<String,String> PACKS=Map.ofEntries(
  Map.entry("ORIGINS-Blackglass-Survey-Chalk-OFF.zip","83950a1c3a1252be25cf944e5761943f49cce8151da0579a8ce7425c4229f069"),
  Map.entry("ORIGINS-Canonical-Arrival-OFF.zip","4510bf2a5d101543931c0b05f16ae4d53d44eac7c14db9771cf0401657de8c09"),
  Map.entry("ORIGINS-Canonical-Blackglass-Copper-OFF.zip","05eb1fc902b18b8010e01f4ad60a722cc74af29d3f4846fa7366cc75064a6a87"),
  Map.entry("ORIGINS-Canonical-Class-OFF.zip","561fc42ba3823d90b1029bff2954bd6a7d405e3344a1289e159bbccd8e5e6f14"),
  Map.entry("ORIGINS-Canonical-Discovery-OFF.zip","8df946d6661eb2c6c8c7a36e37a530488cc6bfbc80cc1cdb34d85589fac24404"),
  Map.entry("ORIGINS-Canonical-Drills-OFF.zip","4f5d7bf86260366d0a5cf799e5478bbba193fb65c46c68a13fc3c782d417674d"),
  Map.entry("ORIGINS-Canonical-Expedition-XP-OFF.zip","cacb8b8685f56f5ededf7d76360d2c260f256aa5163c65eb1366344fff395f0b"),
  Map.entry("ORIGINS-Canonical-Frostpine-OFF.zip","9922e003d5a847130ab04adfdee10a37fb37e7b8f3b733f7ec709bc24a0efd76"),
  Map.entry("ORIGINS-Canonical-Repair-Kit-OFF.zip","f4b00920093cefc3209b8f9cdb5760d4f7199b3b368df13f695a1e6b206600b8"),
  Map.entry("ORIGINS-Canonical-Rift-Ring-OFF.zip","7c2e0c999ac147bf39033d5a4bbaab4db4a0e8c45793fc3a29b8bdc871ad440b"),
  Map.entry("ORIGINS-Canonical-Room-Authority-OFF.zip","6cf40329b99f921d0281f193812ab430c2332bddd990df5f898c8757a0c450ac"),
  Map.entry("ORIGINS-Canonical-Solo-Admission-OFF.zip","a43b08a441916f0a86a597d89ecad9d35167a73d8f1c15f01aac009aa15c4079"),
  Map.entry("ORIGINS-Canonical-Starter-Service-OFF.zip","2ad20a63f9260dd0392a03e91e9aae5b30f42a73c4d7f4bc279c6dfd540c1b0d"),
  Map.entry("ORIGINS-Canonical-Stormfern-OFF.zip","5b07253604e2e332c71e7e645871ef7c3cc390194a2d7eee44de1f521641ac10"),
  Map.entry("ORIGINS-Canonical-Talents-OFF.zip","df9e422c5ecd9ed0f5299d80e68bd53645f6d3d42a71e17d6c6cb7f9fc85f52f"),
  Map.entry("ORIGINS-Canonical-Tools-OFF.zip","795be15eb27267a04643477bc9e2ec7cc8a58947a6b1ab7de711dad9311d25d3"),
  Map.entry("ORIGINS-Canonical-Workshops-OFF.zip","b9c1df9182f192d02b43df32c75c3016b14e4ece3faea0adceb45bd0da442630"),
  Map.entry("ORIGINS-Ember-Scrape-Sootcap-Cook-OFF.zip","3d0ccf723ef4b0d0f450910ee369727bd4cbb214d535628154743491c8a01886"),
  Map.entry("ORIGINS-Field-Signs-OFF.zip","96f9e2c407d6f2f16304f0325079f60a2a12f98e568cc5836694b35e5be87c6f"),
  Map.entry("ORIGINS-Iceglass-Commercial-Input-OFF.zip","dbe9e82b5943699c7aa03bb911561440f581a3c9048b4898ec2fe69575a1aa7f"),
  Map.entry("ORIGINS-Iceglass-Observation-Private.zip","b07f62da3cf09fbaa5982db24a681472a9e6f89df0e8dad6250d2a80dfcb7072"),
  Map.entry("ORIGINS-Iceglass-Physical-Qualification-OFF.zip","bb77a903bd0e99d5305f2f0f3db0391953b7df93df1b69d6b628abf0c6e40942"),
  Map.entry("ORIGINS-Lockbank-Clay-Shared-OFF.zip","8ee0e71a4b02f4715d6872c22844693bea410a211b91a5e3e2da0c46c079603f"),
  Map.entry("ORIGINS-Meltwater-Lantern-Salve-Q2-OFF.zip","93fe1dea1abc0521e11fa0bf9dae1f680be112bfd6f6fa301a551b8d3b0e298c"),
  Map.entry("ORIGINS-Native-Gather-Markers-OFF.zip","d2cec94dc312a0750f695fa4d57343a0220aaa96b5895781ca37861bf81b77cc"),
  Map.entry("ORIGINS-Native-Workshop-Input-OFF.zip","8fc01123592689c75b4752fbd041155b57a2e9f5e3e337b84c367935d308bf85"),
  Map.entry("ORIGINS-Private-Priest-Aid-Talent-OFF.zip","1cff9d9429a4c2bdc22cbc14c0d329ade17676d88410a5cff2f0138b05df08a8"),
  Map.entry("ORIGINS-Private-Priest-Cleanse-OFF.zip","ea6f7140b2cf468d305639a5a1b14f707327e6b75a05472b017e2c16d794f556"),
  Map.entry("ORIGINS-Private-Rogue-Sidestep-Talent-OFF.zip","a7d9e634882b9a5e655f52fa568d1374c95bcff81d0a0b54c97f4e4178df5d2a"),
  Map.entry("ORIGINS-Regional-Cook-Expansion-OFF.zip","2e7bd29f55476ffb1be2e0dedb28e849033a505c1ba3107321ba51b4269447c1"),
  Map.entry("ORIGINS-Rushwater-Field-Poultice-OFF.zip","53fe5a6bdd2e7b255b6d1a94eba6df3e62c5b5103109a6f2b1fd95be556de583"),
  Map.entry("ORIGINS-Rushwater-Siltbud-Cook-LINKED-OFF.zip","0e5049291985ea536d7cba8b67f4085de88ec6fe50386f05b96764e1e425917c"),
  Map.entry("Shore-Field-Cook-Scoped-XP-OFF.zip","f5a9c5857db1089647a04881b5f137f1cd2e02ad3a4a885aa04692427b7404da")
 );
 static final List<String> FILES=PACKS.keySet().stream().sorted().map(x->"file/"+x).toList();
 static final List<Site> SITES=List.of(
  new Site("rushwater-flats/bed-01","F059","cobblemon:spearow","26a499aaae3b1ce6c57b94ba361e35f96a53b2db492700d47d53b04f07ef1e9f","1be418aee413e625d89a6d99b915c644ddd5164cd9c5cbb16e537460f98d26c0","Zapdos",2,933,70,569,925,70,571),
  new Site("frostpine-hollow/bed-01","F028","cobblemon:swinub","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","dcd02225da0dfc574cdfe58cb2594b5bae2cd6709c6f6bb0297a04889c9931b6","Articuno",3,-1295,105,-447,-1294,105,-455),
  new Site("ember-scrape/bed-01","F078","cobblemon:numel","031ffae522d2dbc94a3a02d9694b1989502b1a2f8663fae9ea4b4fb1eb8f442c","a8fa9f51ba50103885cbc1a45d5bddfa793791b3d9a47e5f2e316ed75da927f9","Moltres",2,-1009,87,630,-1012,86,623),
  new Site("split-ice-wash/bed-01","F008","cobblemon:bergmite","68d986b7ad9aaeab53ca68b0c399c2eb049e05d6e762f4def4264a434db93b29","2ce51ec736956fd445eb70b25d3e802ec47b2974c699eb812c9c5bf639258463","Articuno",6,-1870,116,-1826,-1864,116,-1828),
  new Site("reedlock-fen-floodgate/bed-01","F062","cobblemon:weedle","082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf","215f76102aa2ffc1522cfec8b7d7a1782356c26ee5d23ab597718d44665c551d","Zapdos",3,1247,63,478,1241,64,474),
  new Site("east-hollow-calcite/bed-01","F011","cobblemon:cleffa","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","3f23bb8e9fde21a1272e15862c14d19d6e860dec9c17c04eb62b49eb193d8571","Articuno",1,-1237,106,-448,-1243,105,-448),
  new Site("frostpine-echo-ledge/bed-01","F010","cobblemon:chingling","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","b438b0a3db22038618a1d201e8f2cde0b22e9c784bdfcf0e0e22e4712fecdfb1","Articuno",2,-1357,111,-384,-1352,110,-384),
  new Site("hangingwater-dry-receiver/bed-01","F013","cobblemon:hoothoot","68d986b7ad9aaeab53ca68b0c399c2eb049e05d6e762f4def4264a434db93b29","a6941931bd7c652e5e7a98af535f0b36dc07a0ff47970beed442a08808a74850","Articuno",4,-1675,102,-1635,-1669,100,-1624),
  new Site("leegrass-moss-seam/bed-01","F004","cobblemon:pidgey","51c157f2acbdddd7b8912e2623642bc2e04cab830ca33d7928d91a918dce1587","b4c874da92cc19f425796c30496c31dafc937dc31ea56e2be613480e3afb37c1","Zapdos",2,755,72,405,749,72,403),
  new Site("splitweir-silt-verge/bed-01","F006","cobblemon:rattata","031ffae522d2dbc94a3a02d9694b1989502b1a2f8663fae9ea4b4fb1eb8f442c","a452753f3b0314a001d0e747b1681a59ef2ee1b3e30f6029821845ffdffe3269","Moltres",1,-837,91,687,-843,93,685),
  new Site("quarry-warm-lee/bed-01","F065","cobblemon:charmander","e60bbc98f23cbe773f5aaf4ae149324401c6d6375cdac4901458b33796c1b35e","64e01c04c5120c0c0e805e05c4bd36ba4c741e13ebfdac8dabc0847cb1683dec","Moltres",4,-2004,77,1609,-2009,78,1605),
  new Site("kilnward-rise/bed-01","F064","cobblemon:bagon","c7c19317583c6d77171584e471c1ca915406d463343e954da241c34ecd6344a3","15ab326e68bad0e5b5448cb305c894a4d07f5d17a16d8afe0a2efa21fb34198b","Moltres",9,-263,172,2137,-269,170,2140),
  new Site("whiteout-frozen-seep/bed-01","F030","cobblemon:vanillite","c71395733b7eb09b26cfec77f5db79b6eefa5a7ad75f16bc2eb4f0871b13d482","cec844d66d2e0b1a828a545f2cde733e145b237edd6d69a64c3574c51f4d9cfd","Articuno",8,-1480,151,-2299,-1475,152,-2303),
  new Site("fulgar-training-terrace/bed-01","F046","cobblemon:machop","f540740d81265e2b5ae4ac5d819a653e6d5b2b8e9f8d11803c711d2c135b9927","76e8825461d95052434a1dbf05f165f6da9353737b2c25ce2bfe76474a8f157a","Zapdos",5,2005,81,966,2005,81,958),
  new Site("frostwillow-run-geodude/bed-01","F001","cobblemon:geodude","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","89b2aeb1551d59236d6a6964f1bee8bffb00569091a94b6062aceb6c5689261a","Articuno",1,-1195,110,-443,-1202,110,-443),
  new Site("frostwillow-run-igglybuff/bed-01","F002","cobblemon:igglybuff","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","bfa4b5db9101411f184dd682efa1001d8c980510f4c8913d5febd4cc6a35115f","Articuno",1,-1187,111,-420,-1194,111,-420),
  new Site("frostwillow-run-pidgey/bed-01","F004","cobblemon:pidgey","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","ccb69b96c56675a91e5187c144d2479124c98d539e133ef0491790ec618268cf","Articuno",2,-1163,110,-444,-1170,110,-444),
  new Site("frostwillow-run-rattata/bed-01","F006","cobblemon:rattata","8d36974de4e3aeed73ed6c33b29ff2f54349c1a8657ba0872314e9dd15ef7777","f4d8bb97c0a7b11f61fe16ef2ba57225f3d77063a4337b1a8e6589d34258597b","Articuno",2,-1167,108,-419,-1174,108,-419),
  new Site("emberthorn-wash-geodude/bed-01","F001","cobblemon:geodude","031ffae522d2dbc94a3a02d9694b1989502b1a2f8663fae9ea4b4fb1eb8f442c","d554a74b47938d8774c0159aee3cac6774d141404ed9de8a1c634c6443613052","Moltres",1,-813,91,676,-820,91,676),
  new Site("emberthorn-wash-igglybuff/bed-01","F002","cobblemon:igglybuff","031ffae522d2dbc94a3a02d9694b1989502b1a2f8663fae9ea4b4fb1eb8f442c","cd611d41a170847c35bb3e3105a4eea3550dd998fca58cf26ddc72ceed2d0338","Moltres",1,-805,90,698,-812,90,698),
  new Site("emberthorn-wash-pidgey/bed-01","F004","cobblemon:pidgey","031ffae522d2dbc94a3a02d9694b1989502b1a2f8663fae9ea4b4fb1eb8f442c","575425cd5bc1dc48e0347ecd946a8be09231d5c298ab35fdb08df37b0386934e","Moltres",2,-780,92,678,-787,92,678),
  new Site("emberthorn-wash-rattata/bed-01","F006","cobblemon:rattata","031ffae522d2dbc94a3a02d9694b1989502b1a2f8663fae9ea4b4fb1eb8f442c","e410da2d6712e387a2a9867cb7692409cb3d172f6d5b230a3d9b6a74eac3f26b","Moltres",2,-786,90,697,-793,90,697),
  new Site("reedwind-meadows-geodude/bed-01","F001","cobblemon:geodude","51c157f2acbdddd7b8912e2623642bc2e04cab830ca33d7928d91a918dce1587","51d02c87594a9a5c21593be0f8c66a649068797eaa38a0557a29401bbe6ca572","Zapdos",1,801,74,397,794,74,397),
  new Site("reedwind-meadows-igglybuff/bed-01","F002","cobblemon:igglybuff","51c157f2acbdddd7b8912e2623642bc2e04cab830ca33d7928d91a918dce1587","e0884b16aa2852589926758ae31b8c7b07b23c4fa8085cbc3e5283d4e4b5ac45","Zapdos",1,809,74,420,802,74,420),
  new Site("reedwind-meadows-pidgey/bed-01","F004","cobblemon:pidgey","51c157f2acbdddd7b8912e2623642bc2e04cab830ca33d7928d91a918dce1587","8acdc6742394b577d79fa651644018f5e7b39de29e1559a17248eac3c2f32350","Zapdos",2,832,75,404,825,75,404),
  new Site("reedwind-meadows-rattata/bed-01","F006","cobblemon:rattata","51c157f2acbdddd7b8912e2623642bc2e04cab830ca33d7928d91a918dce1587","e323a7bbc14899e20b8cb92e90966ec1dd0cd87b058e39ea298d279f6083f901","Zapdos",2,827,74,423,820,74,423),
  new Site("hangingwater-rimewood-abra/bed-01","F007","cobblemon:abra","68d986b7ad9aaeab53ca68b0c399c2eb049e05d6e762f4def4264a434db93b29","88bcd74888b5318bf7e5eec7d84024c7bdd1d6ad472ae071e9bfff5bf4f26ed3","Articuno",4,-1684,99,-1541,-1684,99,-1549),
  new Site("hangingwater-rimewood-togepi/bed-01","F029","cobblemon:togepi","04b6728310de84ceb90a4deacaf4ec47b7affc6270f14849b01e9b9220dca28d","af58d2aca0497225d6c37326318331eab0e40d35b35d27c006656abeb4ee4fc3","Articuno",4,-1655,101,-1525,-1655,101,-1533),
  new Site("hangingwater-rimewood-snom/bed-01","F023","cobblemon:snom","04b6728310de84ceb90a4deacaf4ec47b7affc6270f14849b01e9b9220dca28d","efd04df8852595f6b62c18444f8bd035f71c080c916e0ae19f1a48f049085791","Articuno",5,-1683,102,-1501,-1683,102,-1509),
  new Site("hangingwater-rimewood-rufflet/bed-01","F019","cobblemon:rufflet","04b6728310de84ceb90a4deacaf4ec47b7affc6270f14849b01e9b9220dca28d","8c53373645989ddc527aa39d03808d37e2f0355a26c09deb49ef3ed03e2435a6","Articuno",6,-1655,97,-1504,-1655,97,-1512),
  new Site("blackglass-cinderwood-ekans/bed-01","F070","cobblemon:ekans","e60bbc98f23cbe773f5aaf4ae149324401c6d6375cdac4901458b33796c1b35e","01f1c92991c68dabcaf1fbb31c7d659e0d33a5d4fbf06deac8b97da8dba2110f","Moltres",4,-2007,75,1662,-2015,75,1662),
  new Site("blackglass-cinderwood-cyndaquil/bed-01","F067","cobblemon:cyndaquil","e60bbc98f23cbe773f5aaf4ae149324401c6d6375cdac4901458b33796c1b35e","c028b7c5e8df2e64ba0c84c56b126c4290faa79806fbb1c000dec0d1381ff315","Moltres",5,-1995,76,1632,-2003,76,1632),
  new Site("blackglass-cinderwood-nacli/bed-01","F077","cobblemon:nacli","e60bbc98f23cbe773f5aaf4ae149324401c6d6375cdac4901458b33796c1b35e","ff2698f1f1c1b76173e749914d7bb72a6f7a92c8eca9885ba5377c060cb8781f","Moltres",5,-1971,81,1660,-1979,81,1660),
  new Site("blackglass-cinderwood-growlithe/bed-01","F073","cobblemon:growlithe","e60bbc98f23cbe773f5aaf4ae149324401c6d6375cdac4901458b33796c1b35e","b8760e068b8b825210a4b2357d32be07465dbb161285fe13a4815e058981d112","Moltres",6,-1973,75,1633,-1981,75,1633),
  new Site("gale-reed-commons-budew/bed-01","F035","cobblemon:budew","f540740d81265e2b5ae4ac5d819a653e6d5b2b8e9f8d11803c711d2c135b9927","f8384a7bbf3179a4a72ff0d1adf8fa16f1f8219f0bf013b9a5d0835ad38d8110","Zapdos",4,1947,92,947,1947,92,939),
  new Site("gale-reed-commons-oddish/bed-01","F049","cobblemon:oddish","f540740d81265e2b5ae4ac5d819a653e6d5b2b8e9f8d11803c711d2c135b9927","5953a8e77d01b229cda9e4f157200222c83fee8a5fe25a25e1ff631dd524a914","Zapdos",4,1975,92,964,1975,92,956),
  new Site("gale-reed-commons-mareep/bed-01","F048","cobblemon:mareep","f540740d81265e2b5ae4ac5d819a653e6d5b2b8e9f8d11803c711d2c135b9927","e864a6caacf835d044418b577ea6dab2ed9b8f23e19ece42cc0f4c00ceae75f2","Zapdos",5,1947,96,986,1947,96,978),
  new Site("gale-reed-commons-riolu/bed-01","F051","cobblemon:riolu","f540740d81265e2b5ae4ac5d819a653e6d5b2b8e9f8d11803c711d2c135b9927","5d3ee21c152171af4aa74314cd97f5c9f27f7ef1debbb70eeef3f085c9a930e9","Zapdos",6,1974,91,985,1974,91,977),
  new Site("ashen-crown-shoulders-rhyhorn/bed-01","F081","cobblemon:rhyhorn","eb61fe5914b6c1cb419f0e7bc0fcb322fafd680b7bc0f40c0cb85ab94f9a5320","99579310e63dd42f8c25de8ddff70085981fa5e52d0086c0b4fac2968aa18d2e","Moltres",9,48,158,2139,56,158,2139),
  new Site("calcite-breach-snorunt/bed-01","F024","cobblemon:snorunt","92ae5f621fcc043bf0395b52a446eefd3d28cad74c80599ed1000360d38900b8","2fd5d93a881510781512cd6ddd9933902a83e8c3c7a12597b74caef0df84c542","Articuno",9,-1006,159,-2480,-998,159,-2480),
  new Site("calcite-breach-ralts/bed-01","F018","cobblemon:ralts","92ae5f621fcc043bf0395b52a446eefd3d28cad74c80599ed1000360d38900b8","eae2ec5f7716515dfec17129adc25b899fb24e4935ea46671b01e67cfb176d8b","Articuno",8,-950,149,-2446,-950,151,-2454),
  new Site("embercrust-ravines-gible/bed-01","F072","cobblemon:gible","57ba4b38e4b4d5cb695c0141358cc3e299e5ebd9debbb02f8b1decfe2447af41","59beb8ac12099fcf320727ffa059955ec52c674233de0e5ec16c3705a6a8d491","Moltres",7,-633,127,2217,-625,127,2217),
  new Site("embercrust-ravines-houndour/bed-01","F075","cobblemon:houndour","57ba4b38e4b4d5cb695c0141358cc3e299e5ebd9debbb02f8b1decfe2447af41","6a8dc3566e3ed92718bf683aad34eb6a5127bfad1157d5b3b314720baa9b3775","Moltres",7,-567,130,2208,-559,131,2208),
  new Site("embercrust-ravines-larvitar/bed-01","F076","cobblemon:larvitar","57ba4b38e4b4d5cb695c0141358cc3e299e5ebd9debbb02f8b1decfe2447af41","70aa95493b3c65686ceab9f74989c1006366ce4b5cba68430e2d806ab5300086","Moltres",8,-582,130,2241,-582,130,2249),
  new Site("galespine-high-pasture-shinx/bed-01","F056","cobblemon:shinx","3ead71f8b516f923439252c06c415ce512dfb97d10829f65333af6ab5c823a45","be6e780dc8d6d42bc529abcc4d5b0e1250ff8a5e27f6eeb47bdb81b0beda654e","Zapdos",7,2262,148,-603,2270,148,-603),
  new Site("galespine-high-pasture-scyther/bed-01","F054","cobblemon:scyther","3ead71f8b516f923439252c06c415ce512dfb97d10829f65333af6ab5c823a45","aabbbff799c923c65e9fa412a6b16bebf026713e1914463f5f35b7ab3c226c78","Zapdos",8,2358,146,-579,2366,145,-579),
  new Site("galespine-high-pasture-croagunk/bed-01","F039","cobblemon:croagunk","3ead71f8b516f923439252c06c415ce512dfb97d10829f65333af6ab5c823a45","a315429de37ced27cf46164955b96af6a5f6e62c43940b38d054f1c04db5b95b","Zapdos",8,2145,72,-636,2153,74,-636),
  new Site("needlewind-tarns-sneasel/bed-01","F022","cobblemon:sneasel","f9d6789ef343b12c62f9b08dcd79ac405b5a19cd50d244a420936072ba1ba35d","dcd5c3f5a71e8fc88c82f975d9dc24f748fdad099c61b4b648e9a38ba92c0b63","Articuno",7,-1462,131,-1932,-1470,132,-1932),
  new Site("needlewind-tarns-zorua/bed-01","F031","cobblemon:zorua","f9d6789ef343b12c62f9b08dcd79ac405b5a19cd50d244a420936072ba1ba35d","dec909a02492b9ecc3b5c70cd06a813f8f0ecf193b23b25f68c841c346fb3cc6","Articuno",8,-1410,141,-1928,-1418,141,-1928),
  new Site("thunderhead-scree-rookidee/bed-01","F052","cobblemon:rookidee","3ead71f8b516f923439252c06c415ce512dfb97d10829f65333af6ab5c823a45","a134c644ed2e5df3bcc8075b81e589ab7140d5500bec77707a0b206ba4064213","Zapdos",9,2091,140,-1011,2083,140,-1011)
 );
 static Site exact(String slot){return SITES.stream().filter(s->s.slot().equals(slot)).findFirst().orElse(null);}
 private FiftyStage33Roster(){}
}
