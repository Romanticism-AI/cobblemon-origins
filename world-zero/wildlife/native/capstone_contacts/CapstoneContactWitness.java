package origins.nativeproof.capstonecontacts;
import java.util.*;

/** New geometry proposal only; no item, altar authority, or callback installation. */
final class CapstoneContactWitness {
    record Cell(int x,int y,int z) {}
    enum Site {
        WHITEOUT("whiteout",1,7,new Cell(-611,162,-2254),"minecraft:polished_tuff","minecraft:blue_ice",
            List.of(new Cell(-611,162,-2252),new Cell(-611,162,-2256)),
            List.of("minecraft:chiseled_quartz_block","minecraft:quartz_bricks")),
        THUNDERHEAD("thunderhead",2,8,new Cell(1912,140,-909),"minecraft:chiseled_tuff","minecraft:waxed_cut_copper",
            List.of(new Cell(1912,140,-907),new Cell(1912,140,-911)),
            List.of("minecraft:waxed_copper_block","minecraft:waxed_exposed_copper"));
        final String name,baseMaterial,contactMaterial;
        final int realm,code;
        final Cell base,contact;
        final List<Cell> pads;
        final List<String> floors;
        Site(String name,int realm,int code,Cell base,String baseMaterial,String contactMaterial,List<Cell> pads,List<String> floors){
            this.name=name;this.realm=realm;this.code=code;this.base=base;this.baseMaterial=baseMaterial;
            this.contactMaterial=contactMaterial;contact=new Cell(base.x,base.y+1,base.z);
            this.pads=pads;this.floors=floors;
        }
    }
    /** Must originate from a separately reviewed same-faction native victory host. */
    record Victory(Site site,UUID deployment,String run,UUID guardian,UUID battle,UUID faction,List<UUID> owners,
                   int ticket,int group,long start,long expires) {
        Victory{
            owners=List.copyOf(owners);
            if(site==null||!valid(deployment)||!valid(guardian)||!valid(battle)||guardian.equals(battle)||!valid(faction)
                ||run==null||!run.matches("[a-f0-9]{32}")||owners.size()!=2
                ||owners.stream().anyMatch(o->!valid(o))||owners.getFirst().equals(owners.getLast())
                ||ticket<1||group<1||start<0||expires<=start||expires-start>1200)
                throw new IllegalArgumentException("exact two-seat proposal required");
        }
        static boolean valid(UUID p){return p!=null&&(p.getLeastSignificantBits()!=0||p.getMostSignificantBits()!=0);}
        boolean current(long t){return start<=t&&t<expires;}
        int role(UUID p){return owners.indexOf(p);}
    }
    record Seen(Victory authority,UUID owner,long tick,Cell feet,Cell packetHit,Cell nativeRay,
                boolean authenticated,boolean exactWorld,boolean grounded,boolean canonicalSeat,
                boolean exactGeometry,boolean emptyMainHand,boolean identicalFace) {}
    record Sample(Victory victory,UUID owner,int role,long tick,Cell feet,Cell contact) {}
    private final Victory bound;
    private final Sample[] seats=new Sample[2];
    private long newest=-1;
    private boolean retired;
    CapstoneContactWitness(Victory v){bound=Objects.requireNonNull(v);}
    Optional<Sample> observe(Seen e){
        if(retired||e==null||!bound.equals(e.authority)||!bound.current(e.tick)||e.tick<newest
            ||!e.authenticated||!e.exactWorld||!e.grounded||!e.canonicalSeat||!e.exactGeometry
            ||!e.emptyMainHand||!e.identicalFace||!bound.site.contact.equals(e.packetHit)||!bound.site.contact.equals(e.nativeRay))
            return Optional.empty();
        int role=bound.role(e.owner);
        if(role<0||seats[role]!=null||!bound.site.pads.get(role).equals(e.feet))return Optional.empty();
        newest=e.tick;
        var note=new Sample(bound,e.owner,role+1,e.tick,e.feet,bound.site.contact);
        seats[role]=note;
        return Optional.of(note);
    }
    List<Sample> observations(){return retired?List.of():Arrays.stream(seats).filter(Objects::nonNull).toList();}
    void retire(){retired=true;Arrays.fill(seats,null);}
}
