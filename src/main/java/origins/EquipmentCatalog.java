package origins;
import java.nio.file.*;
import java.io.IOException;
import java.util.*;

public final class EquipmentCatalog {
    public record Piece(String id, String family, String species, int stage, String role, String kind,
                        String profession, String name, String previous, String material, String visual) {}
    private final Map<String,Piece> byId;
    private static final Map<String,String> CRAFT = Map.ofEntries(
        Map.entry("shield","Armorer"), Map.entry("chestplate","Armorer"), Map.entry("gauntlets","Armorer"),
        Map.entry("dagger","Blacksmithing"), Map.entry("short_spear","Blacksmithing"), Map.entry("focus_sword","Blacksmithing"),
        Map.entry("bow","Carpentry"), Map.entry("crossbow","Carpentry"), Map.entry("staff","Carpentry"), Map.entry("wand","Carpentry"),
        Map.entry("cloak","Tailoring"), Map.entry("robe","Tailoring"), Map.entry("boots","Leatherworking"), Map.entry("whip","Leatherworking"));
    public EquipmentCatalog(BondModel model, Collection<Piece> pieces) {
        var families=new HashMap<String,BondModel.Family>();
        for(var f:model.families()) families.put(f.id(),f);
        var entries=new HashMap<String,Piece>();
        var covered=new HashSet<String>();
        var names=new HashSet<String>();
        for(var p:pieces) {
            if(!names.add(p.name().toLowerCase(Locale.ROOT)) || covered.contains(p.family()+":"+p.species()))
                throw new IllegalArgumentException("Repeated species or equipment name: "+p.name());
            var f=families.get(p.family());
            if(f==null || p.stage()<1 || p.stage()>f.stages().size() || !f.stages().get(p.stage()-1).equals(p.species())
                || !BondModel.CLASSES.contains(p.role()) || (f.bindable()&&!f.role().equals(p.role()))
                || !p.profession().equals(CRAFT.get(p.kind())) || !p.id().matches("[a-z0-9_]+") || p.name().isBlank() || !p.material().equals(f.material()) || p.visual().isBlank()
                || entries.putIfAbsent(p.id(),p)!=null) throw new IllegalArgumentException("invalid equipment "+p.id());
            covered.add(p.family()+":"+p.species());
        }
        for(var f:families.values()) for(String species:f.stages())
            if(!covered.contains(f.id()+":"+species)) throw new IllegalArgumentException("missing species equipment: "+species);
        for(var p:entries.values()){
            if(p.stage()==1) {if(!p.previous().equals("-")) throw new IllegalArgumentException("base has previous");}
            else {
                var prev=entries.get(p.previous());
                if(prev==null || !prev.family().equals(p.family()) || prev.stage()!=p.stage()-1 || !prev.kind().equals(p.kind()) || !prev.role().equals(p.role()))
                    throw new IllegalArgumentException("invalid evolution chain: "+p.id());
            }
        }
        byId=Map.copyOf(entries);
    }
    public static EquipmentCatalog load(BondModel model,Path path)throws IOException {
        return parse(model, Files.readAllLines(path));
    }
    static EquipmentCatalog parse(BondModel model, List<String> lines) {
        var pieces=new ArrayList<Piece>();
        for (var c : Tables.rows(lines, "id family species stage role kind profession name previous family_material visual_direction")) {
            pieces.add(new Piece(c[0],c[1],c[2],Integer.parseInt(c[3]),c[4],c[5],c[6],c[7],c[8],c[9],c[10]));
        }
        return new EquipmentCatalog(model,pieces);
    }
    public Piece forSpecies(String species) {
        return byId.values().stream().filter(p->p.species().equalsIgnoreCase(species)).findFirst()
                .orElseThrow(()->new IllegalArgumentException("Especie desconocida"));
    }
    public Piece upgrade(Piece piece) {
        return byId.values().stream().filter(p->p.previous().equals(piece.id())).findFirst()
                .orElseThrow(()->new IllegalStateException("Última etapa del equipo"));
    }
    public Piece stage(String family, int stage) {
        return byId.values().stream().filter(p -> p.family().equals(family) && p.stage()==stage)
                .min(Comparator.comparing(Piece::id)).orElseThrow(() -> new IllegalArgumentException("Etapa no disponible"));
    }
    public boolean armor(Piece piece) {
        return switch (piece.kind()) {
            case "shield", "chestplate", "gauntlets", "cloak", "robe", "boots" -> true;
            default -> false;
        };
    }
    public Collection<Piece> pieces(){return byId.values();}
    public Piece require(String id){var p=byId.get(id);if(p==null)throw new IllegalArgumentException("unknown gear");return p;}
    /** Persistent item identity; actual inventory transactions belong to server adapter. */
    public record Item(UUID id,String design,int condition) {
        public Item { Objects.requireNonNull(id); Objects.requireNonNull(design); if(condition<0||condition>100)throw new IllegalArgumentException("condition"); }
        public boolean usable(){return condition>0;}
    }
    public Item wear(Item item,int amount){
        require(item.design()); if(amount<0)throw new IllegalArgumentException("negative wear");
        return new Item(item.id(),item.design(),Math.max(0,item.condition()-amount));
    }
    public Item repair(Item item,int amount){
        require(item.design()); if(amount<0||amount>100)throw new IllegalArgumentException("repair");
        return new Item(item.id(),item.design(),Math.min(100,item.condition()+amount));
    }
    /** Caller must authorize evolution, pay ingredients and atomically replace item. */
    public Item evolve(Item item,String next){
        var before=require(item.design());var after=require(next);
        if(!after.previous().equals(before.id()))throw new IllegalArgumentException("not a direct evolution");
        return new Item(item.id(),next,item.condition());
    }
}
