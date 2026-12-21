package origins.population.signed;

/** Authored population registry, not approval. Every site has immutable map and registry pins. */
enum SignedPopulationSite {
    RUSHWATER_F059("rushwater-flats-f059","F059","cobblemon:spearow",2,2,
        new Feet(933,70,569),new Feet(925,70,571),"minecraft:tuff",
        "7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95",
        "e8b9614f9714a8f75a8277af67d76d8c9942c3bff6c72a2141bb69b24bd7c5fd",
        "cd0c4888871e18a009aab1ff5d69dfe1c29071313486411ff9bdefb98f52a1f8",
        "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2",
        "owhr_gate","owhr_spent"),
    FROSTPINE_F028("frostpine-hollow-f028","F028","cobblemon:swinub",3,1,
        new Feet(-1295,105,-447),new Feet(-1294,105,-455),"minecraft:andesite",
        "7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95",
        "38e6fa59c53dbeb7f860bb6b46997c17cf72fc5de69c6b4880d5725f33972b40",
        "823274f6aa44502162a47d7daa4042bad57d4af3309884aa998cbb36fd9c1155",
        "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2",
        "owhe_gate","owhe_spent","owhe_result","owhe_request","owzw_on","owzw_spawn","owzw_epoch"),
    EMBER_F078("ember-scrape-f078","F078","cobblemon:numel",2,3,
        new Feet(-1009,87,630),new Feet(-1012,86,623),"minecraft:blackstone",
        "7d97418dc9b03260279063aeb79fc2275567670792404ec4151fa73f9cfeca95",
        "6c407b80d2cf9254e23396fda3e9cd3fcd5bbe1cef010a155a3de27d0b878d20",
        "ee53d7f726ab8585664bbbf2daf9912f6958889a354bd6f93ebc2bf0f9d42a0d",
        "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2",
        "owhb_gate","owhb_spent","owhb_result","owhb_request"),
    ICEWASH_F008("split-ice-wash-f008","F008","cobblemon:bergmite",6,1,
        new Feet(-1870,116,-1826),new Feet(-1864,116,-1828),"minecraft:packed_ice",
        "46be6395d64a6132d34fdeccf84e1fa6e85f25588a4e445d212242f3a411874d",
        "c7aa905efe15afdbac1759921267d60f5ec989719633031c4cba8d4926ef720e",
        "df171bdfe06bf1e7ed304ec0d05d05382f0c39a8d24d1d10ba93709f0c6a89be",
        "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2",
        "owcb_gate","owcb_spent","owcb_result","owcb_request"),
    MORAINE_STARLY_F027("moraine-shelf-lee-woodland-v4-f027","F027","cobblemon:starly",3,1,
        new Feet(-1642,93,-573),new Feet(-1641,92,-583),"minecraft:andesite",
        "2403d0bb4c15849ab2471623727f72f699e5fcdad5780448aae5dd8fcc73ebbf",
        "a37a6ec0986988a6b987d00c01d9d5d904249c629750d5c0e3abc0e078f30f3f",
        "6c3a6aa98e5e943ec60849007df09a26222fe41c9ec66f3c0bfb62feb3c55e7e",
        "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2"),
    REEDLOCK_WEEDLE_F062("reedlock-fen-floodgate-v2-f062","F062","cobblemon:weedle",3,2,
        new Feet(1247,63,478),new Feet(1241,64,474),"minecraft:tuff",
        "24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9",
        "082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf",
        "9045c44eafb3ae9d513bf95d7ce5e89783c330f42b3996d38760f6c306cb5307",
        "4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2");

    record Feet(int x,int y,int z){}
    record Block(Feet cell,String material){}
    private static Block block(int x,int y,int z,String material){return new Block(new Feet(x,y,z),"minecraft:"+material);}
    private static final java.util.List<Block> ICEWASH_RETREAT=java.util.List.of(
        block(-1864,115,-1829,"cobblestone"),block(-1864,114,-1830,"cobblestone"),block(-1864,113,-1831,"cobblestone"),
        block(-1864,112,-1832,"cobblestone"),block(-1864,111,-1833,"cobblestone"),block(-1864,110,-1834,"cobblestone"),
        block(-1864,110,-1835,"andesite"),block(-1864,110,-1836,"andesite"),block(-1863,110,-1836,"andesite"));
    private static final java.util.List<Feet> ICEWASH_RAY=java.util.List.of(new Feet(-1864,117,-1828),
        new Feet(-1865,117,-1828),new Feet(-1866,117,-1827),new Feet(-1867,117,-1827),new Feet(-1867,116,-1827),
        new Feet(-1868,116,-1827),new Feet(-1869,116,-1826),new Feet(-1870,116,-1826));
    private static final Block ICEWASH_COVER=block(-1866,113,-1831,"cobblestone");
    private static final java.util.List<Block> STARLY_TERRAIN=java.util.List.of(
        block(-1642,93,-573,"andesite"),block(-1642,93,-574,"andesite"),block(-1642,93,-575,"andesite"),block(-1642,93,-576,"andesite"),
        block(-1642,92,-577,"tuff"),block(-1642,92,-578,"tuff"),block(-1642,92,-579,"tuff"),block(-1642,92,-580,"tuff"),
        block(-1642,92,-581,"tuff"),block(-1642,92,-582,"tuff"),block(-1642,92,-583,"polished_andesite"),block(-1641,92,-583,"polished_andesite"),
        block(-1640,92,-583,"tuff"),block(-1639,92,-583,"tuff"),block(-1638,92,-583,"tuff"),block(-1637,92,-583,"tuff"),
        block(-1636,92,-583,"tuff"),block(-1635,92,-583,"tuff"),block(-1634,92,-583,"andesite"),block(-1633,92,-583,"andesite"),
        block(-1632,92,-583,"andesite"),block(-1631,91,-583,"andesite"),block(-1630,91,-583,"andesite"),block(-1629,91,-583,"andesite"),
        block(-1629,91,-584,"andesite"),block(-1629,91,-585,"andesite"),block(-1629,91,-586,"andesite"),block(-1629,91,-587,"tuff"),
        block(-1629,92,-588,"tuff"),block(-1629,92,-589,"tuff"),block(-1629,92,-590,"tuff"),block(-1629,93,-591,"tuff"),
        block(-1629,93,-592,"tuff"),block(-1629,94,-593,"tuff"),block(-1629,94,-594,"tuff"),block(-1629,94,-595,"tuff"),
        block(-1629,95,-596,"tuff"),block(-1629,95,-597,"tuff"),block(-1629,96,-598,"tuff"),block(-1629,96,-599,"tuff"),
        block(-1629,97,-600,"tuff"),block(-1629,97,-601,"tuff"),block(-1629,97,-602,"tuff"),block(-1629,97,-603,"tuff"),
        block(-1629,97,-604,"tuff"),block(-1629,98,-605,"tuff"),block(-1629,98,-606,"tuff"),block(-1629,98,-607,"tuff"),
        block(-1629,97,-608,"tuff"),block(-1629,96,-609,"tuff"),block(-1629,95,-610,"tuff"),block(-1628,95,-610,"tuff"),
        block(-1628,94,-611,"tuff"),block(-1627,94,-611,"tuff"),block(-1627,93,-612,"tuff"),block(-1626,93,-612,"tuff"),
        block(-1626,92,-613,"tuff"),block(-1625,92,-613,"tuff"),block(-1625,91,-614,"tuff"),block(-1625,90,-615,"tuff"),
        block(-1625,89,-616,"tuff"),block(-1625,89,-617,"andesite"),block(-1625,89,-618,"andesite"),block(-1643,92,-583,"polished_andesite"),
        block(-1644,92,-583,"polished_andesite"),block(-1645,93,-583,"tuff"),block(-1646,93,-583,"tuff"),block(-1647,93,-583,"tuff"),
        block(-1648,93,-583,"tuff"),block(-1649,93,-583,"tuff"),block(-1650,93,-583,"tuff"),block(-1651,93,-583,"tuff"),
        block(-1652,92,-583,"tuff"),block(-1653,92,-583,"tuff"),block(-1654,92,-583,"tuff"),block(-1655,92,-583,"tuff"),
        block(-1656,92,-583,"tuff"),block(-1657,92,-583,"tuff"),block(-1657,92,-584,"tuff"),block(-1657,92,-585,"tuff"),
        block(-1657,92,-586,"tuff"),block(-1657,92,-587,"tuff"),block(-1657,92,-588,"tuff"),block(-1657,92,-589,"tuff"),
        block(-1657,92,-590,"tuff"),block(-1658,92,-590,"tuff"),block(-1658,92,-591,"tuff"),block(-1658,92,-592,"tuff"),
        block(-1658,93,-593,"tuff"),block(-1658,93,-594,"tuff"),block(-1658,93,-595,"tuff"),block(-1658,94,-596,"tuff"),
        block(-1658,94,-597,"tuff"),block(-1658,95,-598,"tuff"),block(-1658,95,-599,"tuff"),block(-1658,96,-600,"tuff"),
        block(-1658,96,-601,"tuff"),block(-1658,97,-602,"tuff"),block(-1658,97,-603,"tuff"),block(-1658,98,-604,"tuff"),
        block(-1658,98,-605,"tuff"),block(-1658,99,-606,"snow_block"),block(-1658,98,-607,"snow_block"),block(-1658,97,-608,"snow_block"),
        block(-1658,96,-609,"snow_block"),block(-1658,95,-610,"snow_block"),block(-1658,94,-611,"snow_block"),block(-1659,94,-611,"snow_block"),
        block(-1659,93,-612,"snow_block"),block(-1660,93,-612,"snow_block"),block(-1660,92,-613,"snow_block"),block(-1660,91,-614,"snow_block"),
        block(-1660,90,-615,"snow_block"),block(-1660,90,-616,"snow_block"),block(-1660,90,-617,"andesite"),block(-1660,90,-618,"andesite"),
        block(-1642,93,-572,"andesite"),block(-1642,93,-571,"andesite"));
    private static final java.util.List<Feet> STARLY_RAY=java.util.List.of(new Feet(-1641,93,-583),new Feet(-1641,93,-582),new Feet(-1641,93,-581),new Feet(-1641,93,-580),new Feet(-1641,93,-579),new Feet(-1641,93,-578),new Feet(-1642,93,-578),new Feet(-1642,93,-577),new Feet(-1642,93,-576),new Feet(-1642,93,-575),new Feet(-1642,93,-574),new Feet(-1642,93,-573));
    private static final java.util.List<Block> WEEDLE_TERRAIN=java.util.List.of(
        block(1241,64,474,"polished_tuff"),
        block(1242,64,474,"tuff"),
        block(1243,63,474,"tuff"),
        block(1244,63,474,"tuff"),
        block(1245,63,474,"moss_block"),
        block(1246,63,474,"moss_block"),
        block(1247,63,474,"moss_block"),
        block(1247,63,475,"moss_block"),
        block(1247,63,476,"moss_block"),
        block(1247,63,477,"tuff"),
        block(1247,63,478,"tuff"),
        block(1246,63,477,"tuff"),
        block(1246,63,478,"tuff"),
        block(1246,63,479,"tuff"),
        block(1247,63,479,"tuff"),
        block(1248,63,477,"tuff"),
        block(1248,63,478,"tuff"),
        block(1248,63,479,"tuff"));
    private static final java.util.List<Feet> WEEDLE_RAY=java.util.List.of(new Feet(1241,65,474),new Feet(1242,65,474),new Feet(1242,65,475),new Feet(1243,65,475),new Feet(1243,64,475),new Feet(1243,64,476),new Feet(1244,64,476),new Feet(1245,64,476),new Feet(1245,64,477),new Feet(1245,63,477),new Feet(1246,63,477),new Feet(1246,63,478),new Feet(1247,63,478),new Feet(1247,64,475),new Feet(1247,64,476),new Feet(1247,64,477),new Feet(1247,63,477),new Feet(1247,64,478));
    final String id,family,species,material,archive,region,sparse,catalog;
    private final java.util.List<String> legacyObjectives;
    final int level,realm;
    final Feet bed,stand;
    SignedPopulationSite(String id,String family,String species,int level,int realm,Feet bed,Feet stand,
                         String material,String archive,String region,String sparse,String catalog,String... legacyObjectives){
        this.id=id;this.family=family;this.species=species;this.level=level;this.realm=realm;this.bed=bed;
        this.stand=stand;this.material=material;this.archive=archive;this.region=region;this.sparse=sparse;
        this.catalog=catalog;this.legacyObjectives=java.util.List.of(legacyObjectives);
    }
    String footing(Feet cell){
        if(stand.equals(cell))return switch(this){
            case EMBER_F078 -> "minecraft:tuff";
            case ICEWASH_F008 -> "minecraft:cobblestone";
            case MORAINE_STARLY_F027 -> "minecraft:polished_andesite";
            case REEDLOCK_WEEDLE_F062 -> "minecraft:polished_tuff";
            default -> material;
        };
        if(cell.y()!=bed.y()||Math.abs((long)cell.x()-bed.x())>1||Math.abs((long)cell.z()-bed.z())>1)return null;
        return this==EMBER_F078&&cell.x()==bed.x()-1?"minecraft:basalt":material;
    }
    boolean proposalOnly(){return this==MORAINE_STARLY_F027||this==REEDLOCK_WEEDLE_F062;}
    boolean weedleProposal(){return this==REEDLOCK_WEEDLE_F062;}
    int minParticipantLevel(){return this==ICEWASH_F008?6:proposalOnly()?3:1;}
    java.util.List<Block> retreat(){return this==ICEWASH_F008?ICEWASH_RETREAT:this==MORAINE_STARLY_F027?STARLY_TERRAIN:weedleProposal()?WEEDLE_TERRAIN:java.util.List.of();}
    java.util.List<Feet> ray(){return this==ICEWASH_F008?ICEWASH_RAY:this==MORAINE_STARLY_F027?STARLY_RAY:weedleProposal()?WEEDLE_RAY:java.util.List.of();}
    Block cover(){return this==ICEWASH_F008?ICEWASH_COVER:null;}
    boolean legacyPresent(java.util.function.Predicate<String> exists){
        return legacyObjectives.stream().anyMatch(exists);
    }
    String headerPin(){return id+" "+archive+" "+region+" "+sparse+" "+catalog;}
}
