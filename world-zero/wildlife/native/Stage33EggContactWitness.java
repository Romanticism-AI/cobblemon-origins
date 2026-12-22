package origins.nativeproof;

import java.util.*;

/** Two exact independent architectural contacts after the original
 * guardian terminal. No actual egg model, native event or faction seal. */
final class Stage33EggContactWitness {
    static final String CATALOG="5b4a822b48dd8f31b391c350130a3d5c15c74f8d477bd36f22b74a3fd41aa425";
    static final String GEOMETRY="a2e97224d0861abff06e3484732defa088ed88f5e6dcb815185d1ec9fbc1522c";
    static final Set<String> FACES=Set.of("UP","DOWN","NORTH","SOUTH","WEST","EAST");
    record Cell(int x,int y,int z,String material){List<Object> wire(){return List.of(x,y,z,material);}}
    record Site(String name,Cell target,List<Cell> adjacent,List<Cell> pads){
        Site {adjacent=List.copyOf(adjacent);pads=List.copyOf(pads);}
    }
    static final Map<String,Site> SITES=Map.ofEntries(
        Map.entry("whiteout",new Site("whiteout",new Cell(-598,165,-2255,"packed_ice"),List.of(new Cell(-598,166,-2255,"calcite"), new Cell(-598,164,-2255,"air")),List.of(new Cell(-600,162,-2256,"polished_andesite"), new Cell(-600,162,-2254,"polished_andesite")))),
        Map.entry("thunderhead",new Site("thunderhead",new Cell(1917,141,-909,"copper_block"),List.of(new Cell(1917,140,-909,"basalt"), new Cell(1917,142,-909,"air")),List.of(new Cell(1915,140,-910,"polished_tuff"), new Cell(1915,140,-908,"polished_tuff")))),
        Map.entry("ashencrown",new Site("ashencrown",new Cell(204,162,2147,"calcite"),List.of(new Cell(204,161,2147,"polished_tuff"), new Cell(204,163,2147,"air")),List.of(new Cell(201,161,2146,"obsidian"), new Cell(201,161,2148,"blackstone")))));
    static byte[] catalogBytes(){
        var v=new TreeMap<String,Object>();
        SITES.forEach((k,s)->v.put(k,List.of(s.target().wire(),s.adjacent().stream().map(Cell::wire).toList(),s.pads().stream().map(Cell::wire).toList())));
        return Stage33PairGuardianEventExporter.canonical(v);
    }
    record Tick(int role,long saved,Stage33ReturnPathWitness.Session session,Cell exactPad,Cell firstHit,String face,boolean bothCurrent,boolean emptyMainHand,boolean grounded,boolean identicalNativeFace){}
    record Contact(int role,long tick,String face){}
    static final class Observation{
        private final List<Contact> contacts;
        private Observation(List<Contact> c){contacts=List.copyOf(c);}
        List<Contact> contacts(){return contacts;}
    }
    private final Site site;private final List<Stage33ReturnPathWitness.Session> seats;private final long guardian,expiry;
    private final Contact[] contacts=new Contact[2];private long latest=-1,checked=-1;private boolean done;
    Stage33EggContactWitness(Site site,List<Stage33ReturnPathWitness.Session> seats,long guardian,long expiry){
        if(site==null||!site.equals(SITES.get(site.name()))||seats==null||seats.size()!=2||seats.stream().anyMatch(s->s==null||!s.valid())||
            seats.getFirst().world()!=seats.getLast().world()||seats.getFirst().player()==seats.getLast().player()||
            seats.getFirst().listener()==seats.getLast().listener()||seats.getFirst().channel()==seats.getLast().channel()||
            guardian<0||expiry<=guardian||expiry-guardian>1200)throw new IllegalArgumentException("exact original pair");
        this.site=site;this.seats=List.copyOf(seats);this.guardian=guardian;this.expiry=expiry;
    }
    void absent(){Arrays.fill(contacts,null);checked=-1;}
    private boolean started(){return contacts[0]!=null||contacts[1]!=null;}
    void nativeTick(long saved,boolean bothCurrentOnPads){
        if(done||!started())return;
        if(!bothCurrentOnPads||saved<guardian||saved>=expiry||saved<checked||saved-checked>1){absent();return;}
        checked=saved;
    }
    Optional<Observation> observe(Tick v){
        if(done||v==null)return Optional.empty();
        if(v.saved()<latest){absent();return Optional.empty();}latest=v.saved();
        if(v.saved()<guardian||v.saved()>=expiry||!v.bothCurrent()){absent();return Optional.empty();}
        if(started()&&(v.saved()<checked||v.saved()-checked>1))absent();
        if(v.role()<1||v.role()>2||!seats.get(v.role()-1).same(v.session())||!v.emptyMainHand()||!v.grounded()||
           !v.identicalNativeFace()||!site.pads().get(v.role()-1).equals(v.exactPad())||!site.target().equals(v.firstHit())||v.face()==null||!FACES.contains(v.face()))
            return Optional.empty();
        for(var c:contacts)if(c!=null&&v.saved()-c.tick()>100){absent();break;}
        if(contacts[v.role()-1]!=null)return Optional.empty(); // no refresh by one actor
        contacts[v.role()-1]=new Contact(v.role(),v.saved(),v.face());checked=v.saved();
        if(contacts[0]==null||contacts[1]==null)return Optional.empty();
        done=true;return Optional.of(new Observation(List.of(contacts[0],contacts[1])));
    }
}
