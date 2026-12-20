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
        "owhb_gate","owhb_spent","owhb_result","owhb_request");

    record Feet(int x,int y,int z){}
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
        if(stand.equals(cell))return this==EMBER_F078?"minecraft:tuff":material;
        if(cell.y()!=bed.y()||Math.abs((long)cell.x()-bed.x())>1||Math.abs((long)cell.z()-bed.z())>1)return null;
        return this==EMBER_F078&&cell.x()==bed.x()-1?"minecraft:basalt":material;
    }
    boolean legacyPresent(java.util.function.Predicate<String> exists){
        return legacyObjectives.stream().anyMatch(exists);
    }
    String headerPin(){return id+" "+archive+" "+region+" "+sparse+" "+catalog;}
}
